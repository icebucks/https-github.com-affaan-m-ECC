"""Lädt aufgezeichnete Snapshots, Scores und Regime aus der Datenbank (nur lesend)."""

from __future__ import annotations

from collections import defaultdict
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from memebot.backtest.engine import Series
from memebot.database.models import MarketSnapshot, RegimeHistory, TokenScore
from memebot.scanner.filters import as_utc
from memebot.strategies.bars import Tick, to_bars


async def load(sessions: async_sessionmaker[AsyncSession], start: datetime | None = None,
               end: datetime | None = None, min_bars: int = 6) -> tuple[list[Series], list[tuple[datetime, str]]]:
    async with sessions() as s:
        q = select(MarketSnapshot).order_by(MarketSnapshot.mint, MarketSnapshot.ts)
        if start is not None:
            q = q.where(MarketSnapshot.ts >= start)
        if end is not None:
            q = q.where(MarketSnapshot.ts < end)
        ticks: dict[str, list[Tick]] = defaultdict(list)
        for r in (await s.execute(q)).scalars():
            ticks[r.mint].append(Tick(as_utc(r.ts), r.price_usd, r.vol_m5, r.buys_m5, r.sells_m5, r.liquidity_usd,
                                      tuple(r.quality_flags or ())))
        scores: dict[str, list[tuple[datetime, float]]] = defaultdict(list)
        for sc in (await s.execute(select(TokenScore).order_by(TokenScore.ts))).scalars():
            scores[sc.mint].append((as_utc(sc.ts), sc.score))
        regimes = [(as_utc(r.ts), r.effective)
                   for r in (await s.execute(select(RegimeHistory).order_by(RegimeHistory.ts))).scalars()]
    series = []
    for mint, tk in ticks.items():
        bars = to_bars(tk)
        if len(bars) >= min_bars:
            series.append(Series(mint, tuple(bars), tuple(scores.get(mint, ()))))
    return series, regimes
