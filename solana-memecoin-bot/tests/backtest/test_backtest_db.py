from __future__ import annotations

from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
from sqlalchemy import select, text
from sqlalchemy.exc import DBAPIError

from memebot.app import AppContext
from memebot.backtest.cli import run_backtest
from memebot.database.models import BacktestRun, MarketSnapshot, StrategyVersion
from memebot.strategies.registry import register, set_status
from memebot.strategies.rules import EarlyMomentum


async def test_register_idempotent_and_params_immutable(ctx: AppContext) -> None:
    s = EarlyMomentum()
    assert await register(ctx.sessions, [s]) == [s.version]
    assert await register(ctx.sessions, [s]) == []
    await set_status(ctx.sessions, s.version, "backtested")
    with pytest.raises(DBAPIError):
        async with ctx.sessions() as db, db.begin():
            await db.execute(text("UPDATE strategy_versions SET params='{}'"))
    async with ctx.sessions() as db:
        row = (await db.execute(select(StrategyVersion))).scalar_one()
    assert row.status == "backtested" and row.params == dict(s.params)


async def test_backtest_cli_on_recorded_snapshots(ctx: AppContext, tmp_path: Path) -> None:
    t0 = datetime(2026, 1, 5, 12, 0, tzinfo=UTC)
    async with ctx.sessions() as db, db.begin():
        for k in range(3):
            for i in range(60):
                db.add(MarketSnapshot(mint=f"M{k}", ts=t0 + timedelta(minutes=5 * i), source="dexscreener",
                                      pair_address="P", price_usd=1 + 0.01 * i, liquidity_usd=5e4, vol_m5=1e3,
                                      buys_m5=5, sells_m5=5, windows_distinct=True, quality_flags=[]))
    out = await run_backtest(ctx, tmp_path / "reports")
    assert out["tokens"] == 3 and not out["gate_passed"]
    assert Path(out["report"]).read_text(encoding="utf-8").startswith("# Backtest")  # noqa: ASYNC240
    async with ctx.sessions() as db:
        assert (await db.execute(select(BacktestRun))).scalar_one().gate_passed is False
        assert len((await db.execute(select(StrategyVersion))).scalars().all()) == 9
