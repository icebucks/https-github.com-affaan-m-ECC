"""Holt Pool-Trades der beobachteten Tokens, speichert sie und bewertet Wallets."""

from __future__ import annotations

from collections import defaultdict
from datetime import datetime, timedelta
from typing import Protocol

import structlog
from sqlalchemy import delete, select
from sqlalchemy.dialects.sqlite import insert
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from memebot.config.models import AppConfig
from memebot.database.models import MarketSnapshot, Position, Token, WalletStat, WalletTrade
from memebot.market_data.http import ApiError
from memebot.market_data.models import PoolTrade
from memebot.scanner.filters import as_utc
from memebot.scanner.service import Clock, utc_now
from memebot.smartmoney.scoring import Stat, WTrade, token_signal, wallet_stats

log = structlog.get_logger(__name__)


class TradeSource(Protocol):
    async def trades(self, pool: str, network: str = ...) -> list[PoolTrade]: ...


class SmartMoneyService:
    def __init__(self, config: AppConfig, sessions: async_sessionmaker[AsyncSession], *, source: TradeSource,
                 clock: Clock = utc_now) -> None:
        self.cfg = config.strategies.smart_money
        self.rt = config.trading.runtime
        self.sessions, self.source, self.clock = sessions, source, clock
        self._cursor = 0
        self._stats: dict[str, Stat] = {}

    async def _targets(self, s: AsyncSession) -> list[tuple[str, str]]:
        """(Mint, Pool) für offene Positionen (zuerst) und Kandidaten – reihum, damit alle drankommen."""
        open_mints = [m for (m,) in (await s.execute(select(Position.mint).where(Position.status == "open")))]
        cands = [m for (m,) in (await s.execute(select(Token.mint).where(Token.status == "candidate")
                                                 .order_by(Token.last_score.desc().nulls_last())))]
        mints = open_mints + [m for m in cands if m not in open_mints]
        out = []
        for m in mints:
            pool = (await s.execute(select(MarketSnapshot.pair_address).where(MarketSnapshot.mint == m)
                                    .order_by(MarketSnapshot.ts.desc()).limit(1))).scalar_one_or_none()
            if pool:
                out.append((m, pool))
        return out

    async def poll(self) -> int:
        """Offene Positionen jedes Mal, Kandidaten reihum bis ``wallet_pools_per_loop``."""
        async with self.sessions() as s:
            targets = await self._targets(s)
            n_open = len((await s.execute(select(Position.id).where(Position.status == "open"))).all())
        fixed, rotating = targets[:n_open], targets[n_open:]
        room = max(0, self.rt.wallet_pools_per_loop - len(fixed))
        batch = list(fixed)
        if rotating and room:
            start = self._cursor % len(rotating)
            batch += (rotating[start:] + rotating[:start])[:room]
            self._cursor += room
        added, failures = 0, 0
        last_error: ApiError | None = None
        for mint, pool in batch:
            try:
                fetched = await self.source.trades(pool)
            except ApiError as e:
                # Ein Pool-Fehler (z. B. HTTP 429) soll die übrigen nicht verhindern – protokolliert wird er.
                failures, last_error = failures + 1, e
                log.warning("wallet_trades_failed", mint=mint, pool=pool, error=str(e))
                continue
            trades = [t for t in fetched if t.mint == mint]
            if not trades:
                continue
            async with self.sessions() as s, s.begin():
                res = await s.execute(insert(WalletTrade).on_conflict_do_nothing(
                    index_elements=["tx", "wallet", "mint"]).values([
                        {"ts": t.ts, "tx": t.tx, "wallet": t.wallet, "mint": t.mint, "kind": t.kind,
                         "token_amount": t.token_amount, "usd": t.usd, "price_usd": t.price_usd} for t in trades]))
                added += int(getattr(res, "rowcount", 0) or 0)
        if batch and failures == len(batch) and last_error is not None:
            raise last_error                        # alles fehlgeschlagen → Schleife meldet einen Vorfall
        return added

    async def recompute(self) -> int:
        now = self.clock()
        since = now - timedelta(days=self.cfg.lookback_days)
        async with self.sessions() as s:
            rows = (await s.execute(select(WalletTrade).where(WalletTrade.ts >= since))).scalars().all()
            trades = [WTrade(as_utc(r.ts), r.wallet, r.mint, r.kind, r.usd, r.price_usd) for r in rows]
            snaps = (await s.execute(select(MarketSnapshot.mint, MarketSnapshot.ts, MarketSnapshot.price_usd).where(
                MarketSnapshot.ts >= since, MarketSnapshot.mint.in_({t.mint for t in trades})))).all()
        paths: dict[str, list[tuple[datetime, float]]] = defaultdict(list)
        for t in trades:
            paths[t.mint].append((t.ts, t.price))
        for mint, ts, price in snaps:
            if price:
                paths[mint].append((as_utc(ts), price))
        for p in paths.values():
            p.sort()
        stats = wallet_stats(trades, paths, now, self.cfg)
        async with self.sessions() as s, s.begin():
            await s.execute(delete(WalletStat))
            s.add_all(WalletStat(wallet=st.wallet, updated_at=now, tokens=st.tokens, hits=st.hits, misses=st.misses,
                                 median_fwd_pct=st.median_fwd_pct, trades_per_day=st.trades_per_day,
                                 is_bot=st.is_bot, score=st.score, detail=st.detail) for st in stats.values())
        self._stats = stats
        return len(stats)

    async def token_value(self, mint: str) -> float | None:
        """Für das Scoring (``wallet_analysis``). None = keine Trade-Daten zum Token (fehlt, zählt nicht als gut)."""
        now = self.clock()
        async with self.sessions() as s:
            last = (await s.execute(select(WalletTrade.ts).where(WalletTrade.mint == mint)
                                    .order_by(WalletTrade.ts.desc()).limit(1))).scalar_one_or_none()
            if last is None or now - as_utc(last) > timedelta(hours=2):
                return None
            rows = (await s.execute(select(WalletTrade).where(
                WalletTrade.mint == mint, WalletTrade.ts >= now - timedelta(minutes=self.cfg.window_min)))).scalars()
            recent = [WTrade(as_utc(r.ts), r.wallet, r.mint, r.kind, r.usd, r.price_usd) for r in rows]
        return token_signal(recent, self._stats, self.cfg)
