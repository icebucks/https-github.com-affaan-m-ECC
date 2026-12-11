"""Ereignisgetriebener Backtest.

Regeln gegen Vorausschau (Look-ahead):
- Eine Strategie sieht zum Zeitpunkt t nur Kerzen, die *vor* t abgeschlossen sind.
- Einstieg zum Eröffnungskurs der *nächsten* Kerze, zuzüglich Kostenmodell.
- Exits werden je Kerze mit deren Schlusskurs entschieden (konservativ: Stop wird am Tief geprüft,
  Ausführung zum Stopkurs abzüglich Slippage; bei Lücke zum Eröffnungskurs, falls dieser tiefer liegt).
- Score und Regime stammen aus der zuletzt *vor* t gespeicherten Messung.

Determinismus: gleiche Daten + gleiche Parameter + gleicher Seed ⇒ identisches Ergebnis.
"""

from __future__ import annotations

import bisect
import random
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field, replace
from datetime import datetime
from decimal import Decimal

from memebot.config.models import Exits, StopLoss
from memebot.exits.engine import MarketView, PositionState, decide, initial_stop_pct
from memebot.strategies.bars import BAR, Bar
from memebot.strategies.base import Context, Strategy


@dataclass(frozen=True)
class CostModel:
    """Kosten je Seite in Prozent des Handelswerts plus fixe Gebühren je Swap in EUR."""

    slippage_pct: float = 1.5          # Preiswirkung + Slippage je Seite
    stop_slippage_pct: float = 3.0     # zusätzlich bei Stop-Verkäufen in fallende Märkte
    fee_eur: float = 0.02              # Basis- + Priority-Fee je Swap (≈ 100 000 Lamports)
    fail_rate: float = 0.05            # gescheiterter Kauf: Gebühr verloren, kein Trade

    def roundtrip_pct(self) -> float:
        return 2 * self.slippage_pct


@dataclass(frozen=True)
class Series:
    mint: str
    bars: tuple[Bar, ...]
    scores: tuple[tuple[datetime, float], ...] = ()   # (ts, score) aufsteigend


@dataclass(frozen=True)
class Trade:
    mint: str
    strategy: str
    version: str
    entry_ts: datetime
    exit_ts: datetime
    entry_price: float
    size_eur: float
    pnl_eur: float
    pnl_pct: float
    exit_reasons: tuple[str, ...]
    regime: str
    mae_pct: float
    mfe_pct: float


@dataclass(frozen=True)
class Result:
    trades: tuple[Trade, ...]
    failed_buys: int
    start: datetime | None
    end: datetime | None
    params: Mapping[str, object] = field(default_factory=dict)


@dataclass
class _Open:
    series: Series
    st: PositionState
    strategy: str
    version: str
    entry_ts: datetime
    size_eur: float
    regime: str
    proceeds: float = 0.0
    fees: float = 0.0
    reasons: list[str] = field(default_factory=list)
    low: float = float("inf")
    high: float = 0.0


def _at(seq: Sequence[tuple[datetime, str]], ts: datetime, default: str) -> str:
    i = bisect.bisect_left([t for t, _ in seq], ts) - 1
    return seq[i][1] if i >= 0 else default


def _score_at(s: Series, ts: datetime) -> float | None:
    i = bisect.bisect_left([t for t, _ in s.scores], ts) - 1
    return s.scores[i][1] if i >= 0 else None


def run(series: Sequence[Series], strategies: Sequence[Strategy], *, exits: Exits, stop: StopLoss,
        costs: CostModel | None = None, size_eur: float = 20.0, max_positions: int = 3,
        regimes: Sequence[tuple[datetime, str]] = (), blocked_regimes: tuple[str, ...] = ("CRASH", "RISK_OFF"),
        seed: int = 7, start: datetime | None = None, end: datetime | None = None) -> Result:
    costs = costs or CostModel()
    rng = random.Random(seed)  # noqa: S311 – Simulation, keine Kryptografie
    # Zeitachse: alle Kerzenstarts aller Tokens
    index: dict[str, dict[datetime, int]] = {s.mint: {b.ts: i for i, b in enumerate(s.bars)} for s in series}
    times = sorted({b.ts for s in series for b in s.bars if (start is None or b.ts >= start)
                    and (end is None or b.ts < end)})
    open_: dict[str, _Open] = {}
    trades: list[Trade] = []
    failed = 0
    rt = Decimal(str(costs.roundtrip_pct()))

    for t in times:
        # 1) Exits für offene Positionen auf der Kerze t (wurde nach dem Einstieg eröffnet)
        for mint in list(open_):
            o = open_[mint]
            i = index[mint].get(t)
            if i is None:
                continue
            b = o.series.bars[i]
            o.low, o.high = min(o.low, b.low), max(o.high, b.high)
            score = _score_at(o.series, t + BAR)
            st = o.st
            stop_hit = Decimal(str(b.low)) <= st.stop_price
            if stop_hit:
                px = min(float(st.stop_price), b.open) * (1 - costs.stop_slippage_pct / 100)
                qty = st.qty_remaining
                o.proceeds += qty / st.qty_initial * o.size_eur * px / float(st.entry_price)
                o.fees += costs.fee_eur
                kind = "trailing_stop" if st.trailing_active else ("breakeven_stop" if st.tp_stage else "stop_loss")
                o.reasons.append(kind)
                st = replace(st, qty_remaining=0)
            else:
                act = decide(st, MarketView(now=t + BAR, price=Decimal(str(b.close)), score=score), exits)
                st = act.state
                if act.sell_qty > 0:
                    px = b.close * (1 - costs.slippage_pct / 100)
                    o.proceeds += act.sell_qty / st.qty_initial * o.size_eur * px / float(st.entry_price)
                    o.fees += costs.fee_eur
                    o.reasons.append(act.reason or "?")
                    st = replace(st, qty_remaining=st.qty_remaining - act.sell_qty)
            o.st = st
            if st.qty_remaining <= 0:
                pnl = o.proceeds - o.size_eur - o.fees
                ep = float(st.entry_price)
                trades.append(Trade(mint, o.strategy, o.version, o.entry_ts, t + BAR, ep, o.size_eur, pnl,
                                    pnl / o.size_eur * 100, tuple(o.reasons), o.regime,
                                    (o.low / ep - 1) * 100, (o.high / ep - 1) * 100))
                del open_[mint]

        # 2) Signale auf abgeschlossenen Kerzen bis t (Kerze t schließt bei t+BAR) -> Einstieg an t+BAR
        regime = _at(regimes, t + BAR, "NEUTRAL")
        if regime in blocked_regimes:
            continue
        for s in series:
            if len(open_) >= max_positions:
                break
            if s.mint in open_:
                continue
            i = index[s.mint].get(t)
            if i is None or i + 1 >= len(s.bars) or s.bars[i + 1].ts != t + BAR:
                continue
            hist = s.bars[: i + 1]
            ctx = Context(score=_score_at(s, t + BAR), flags=hist[-1].flags)
            for strat in strategies:
                sig = strat.evaluate(hist, ctx)
                if sig is None:
                    continue
                if rng.random() < costs.fail_rate:
                    failed += 1
                    break
                nxt = s.bars[i + 1]
                epd = Decimal(str(nxt.open * (1 + costs.slippage_pct / 100)))
                atr = Decimal(str(round(sig.atr_pct, 4))) if sig.atr_pct is not None else None
                stop_pct = initial_stop_pct(atr, stop, exits)
                net_risk = float(stop_pct) + costs.roundtrip_pct() + 1
                if (sig.expected_reward_pct - costs.roundtrip_pct()) / net_risk < 2.0:
                    continue      # gleiche Chance/Risiko-Regel wie die Risk Engine
                q = 1_000_000
                st0 = PositionState(epd, epd * (1 - stop_pct / 100), epd, 0, False, q, q, atr or Decimal(0), rt,
                                    nxt.ts)
                open_[s.mint] = _Open(s, st0, sig.strategy, sig.version, nxt.ts, size_eur, regime,
                                      fees=costs.fee_eur)
                break
    # 3) Am Ende offene Positionen zum letzten Schlusskurs bewerten (markiert, nicht beschönigt)
    for mint, o in open_.items():
        last = o.series.bars[-1]
        ep = float(o.st.entry_price)
        px = last.close * (1 - costs.slippage_pct / 100)
        o.proceeds += o.st.qty_remaining / o.st.qty_initial * o.size_eur * px / ep
        pnl = o.proceeds - o.size_eur - o.fees - costs.fee_eur
        trades.append(Trade(mint, o.strategy, o.version, o.entry_ts, last.ts + BAR, ep, o.size_eur, pnl,
                            pnl / o.size_eur * 100, (*o.reasons, "backtest_ende"), o.regime,
                            (min(o.low, last.low) / ep - 1) * 100, (max(o.high, last.high) / ep - 1) * 100))
    trades.sort(key=lambda tr: (tr.exit_ts, tr.mint))
    return Result(tuple(trades), failed, times[0] if times else None, times[-1] if times else None,
                  {"seed": seed, "size_eur": size_eur, "max_positions": max_positions,
                   "costs": costs.__dict__, "strategies": {s.name: s.version for s in strategies}})
