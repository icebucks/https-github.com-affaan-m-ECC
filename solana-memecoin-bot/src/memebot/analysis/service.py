"""Analysiert geschlossene Positionen, sobald genug Nachlauf-Daten vorliegen."""

from __future__ import annotations

from datetime import timedelta

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from memebot.analysis.trades import TradeFacts, analyse
from memebot.config.models import AppConfig
from memebot.database.models import MarketSnapshot, Position, RegimeHistory, TradeAnalysis
from memebot.scanner.filters import as_utc
from memebot.scanner.service import Clock, utc_now

AFTER = timedelta(hours=2)


class TradeAnalyzer:
    def __init__(self, config: AppConfig, sessions: async_sessionmaker[AsyncSession], clock: Clock = utc_now) -> None:
        self.cfg, self.sessions, self.clock = config, sessions, clock

    async def run(self, limit: int = 50) -> int:
        now = self.clock()
        async with self.sessions() as s:
            done = {pid for (pid,) in await s.execute(select(TradeAnalysis.position_id))}
            todo = [p for p in (await s.execute(select(Position).where(
                Position.status.in_(("closed", "unsellable")), Position.closed_at <= now - AFTER)
                .order_by(Position.closed_at))).scalars() if p.id not in done][:limit]
            n = 0
            for p in todo:
                opened, closed = as_utc(p.opened_at), as_utc(p.closed_at or p.opened_at)
                rows = (await s.execute(select(MarketSnapshot.ts, MarketSnapshot.price_usd).where(
                    MarketSnapshot.mint == p.mint, MarketSnapshot.ts >= opened - timedelta(hours=1),
                    MarketSnapshot.ts <= closed + AFTER).order_by(MarketSnapshot.ts))).all()
                regimes = (await s.execute(select(RegimeHistory.ts, RegimeHistory.effective).where(
                    RegimeHistory.ts >= opened, RegimeHistory.ts <= closed))).all()
                a = analyse(TradeFacts(
                    entry_ts=opened, exit_ts=closed, entry_price=p.entry_price_usd or 0.0, pnl_eur=p.realized_pnl_eur,
                    cost_eur=p.cost_eur, exit_reason=p.exit_reason or "", mfe_pct=p.mfe_pct, mae_pct=p.mae_pct,
                    roundtrip_cost_pct=p.roundtrip_cost_pct, score_at_entry=(p.entry_context or {}).get("score"),
                    tp1_pct=float(self.cfg.risk.exits.tp1_pct),
                    path=[(as_utc(t), px) for t, px in rows if px], regimes=[(as_utc(t), r) for t, r in regimes]))
                s.add(TradeAnalysis(position_id=p.id, created_at=now, strategy=p.strategy,
                                    strategy_version=p.strategy_version, pnl_eur=p.realized_pnl_eur,
                                    categories=list(a.categories), metrics=a.metrics, explanation=a.explanation))
                n += 1
            await s.commit()
        return n
