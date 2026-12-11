"""Wallet-Bewertung (reine Funktionen).

Für jede Wallet und jedes Token zählt der *erste* Kauf. Danach wird im Fenster ``horizon`` geprüft,
was zuerst eintrat: ``+hit_pct`` (Treffer) oder ``miss_pct`` (Fehlgriff); sonst neutral.
Der Score ist eine vorsichtige Schätzung der Trefferquote: ``(Treffer + 1) / (Tokens + 4) × 100``.
Neue Wallets starten damit bei 25, und ein „smart“ ist erst nach mehreren Treffern erreichbar.
Hochfrequente Wallets (Bots, Sniper, Arbitrage) werden markiert und auf 0 gesetzt.
"""

from __future__ import annotations

import bisect
import statistics
from collections import defaultdict
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from datetime import datetime, timedelta

from memebot.config.models import SmartMoney


@dataclass(frozen=True)
class WTrade:
    ts: datetime
    wallet: str
    mint: str
    kind: str
    usd: float
    price: float


@dataclass(frozen=True)
class Stat:
    wallet: str
    tokens: int
    hits: int
    misses: int
    median_fwd_pct: float | None
    trades_per_day: float
    is_bot: bool
    score: float
    detail: dict[str, object] = field(default_factory=dict)


def outcome(buy_ts: datetime, buy_price: float, path: Sequence[tuple[datetime, float]], horizon: timedelta,
            hit_pct: float, miss_pct: float) -> tuple[str, float] | None:
    """('hit'|'miss'|'neutral', Rendite in %) – None, wenn im Fenster keine Preise vorliegen."""
    times = [t for t, _ in path]
    i = bisect.bisect_right(times, buy_ts)
    end = buy_ts + horizon
    last: float | None = None
    for t, p in path[i:]:
        if t > end:
            break
        r = (p / buy_price - 1) * 100
        if r >= hit_pct:
            return "hit", r
        if r <= miss_pct:
            return "miss", r
        last = r
    return None if last is None else ("neutral", last)


def wallet_stats(trades: Iterable[WTrade], paths: Mapping[str, Sequence[tuple[datetime, float]]], now: datetime,
                 cfg: SmartMoney) -> dict[str, Stat]:
    horizon = timedelta(minutes=cfg.horizon_min)
    by_wallet: dict[str, list[WTrade]] = defaultdict(list)
    for t in trades:
        by_wallet[t.wallet].append(t)
    out: dict[str, Stat] = {}
    for w, ts in by_wallet.items():
        ts.sort(key=lambda x: x.ts)
        span_days = max((ts[-1].ts - ts[0].ts).total_seconds() / 86400, 1 / 24)
        per_day = len(ts) / span_days if len(ts) > 5 else 0.0
        is_bot = per_day > cfg.bot_trades_per_day
        first_buy: dict[str, WTrade] = {}
        for t in ts:
            if t.kind == "buy" and t.mint not in first_buy:
                first_buy[t.mint] = t
        hits = misses = 0
        fwd: list[float] = []
        for mint, b in first_buy.items():
            if now - b.ts < horizon:
                continue                                    # Fenster noch nicht abgeschlossen
            res = outcome(b.ts, b.price, paths.get(mint, ()), horizon, cfg.hit_pct, cfg.miss_pct)
            if res is None:
                continue
            kind, r = res
            fwd.append(r)
            hits += kind == "hit"
            misses += kind == "miss"
        n = len(fwd)
        score = 0.0 if is_bot else 100 * (hits + 1) / (n + 4)
        out[w] = Stat(w, n, hits, misses, statistics.median(fwd) if fwd else None, round(per_day, 1), is_bot,
                      round(score, 1), {"trades": len(ts), "tokens_bought": len(first_buy)})
    return out


def is_smart(st: Stat, cfg: SmartMoney) -> bool:
    return not st.is_bot and st.tokens >= cfg.min_tokens and st.score >= cfg.smart_score


def token_signal(recent: Iterable[WTrade], stats: Mapping[str, Stat], cfg: SmartMoney) -> float:
    """Σ Score/100 der smarten Wallets mit Netto-Käufen in den übergebenen (jüngsten) Trades eines Tokens."""
    net: dict[str, float] = defaultdict(float)
    for t in recent:
        net[t.wallet] += t.usd if t.kind == "buy" else -t.usd
    return round(sum(stats[w].score / 100 for w, v in net.items()
                     if v > 0 and w in stats and is_smart(stats[w], cfg)), 3)
