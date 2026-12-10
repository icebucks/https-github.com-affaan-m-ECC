from __future__ import annotations

from pathlib import Path

from sqlalchemy import func, select

from memebot.app import AppContext, bootstrap, health
from memebot.database.models import ConfigVersion


async def test_health_ok(ctx: AppContext) -> None:
    report = await health(ctx)
    assert report.ok, report.checks


async def test_config_version_recorded_once(ctx: AppContext, tmp_path: Path, config_dir: Path) -> None:
    await ctx.engine.dispose()
    ctx2 = await bootstrap(config_dir=config_dir, data_dir=tmp_path / "data")
    try:
        async with ctx2.sessions() as s:
            n = (await s.execute(select(func.count(ConfigVersion.id)))).scalar_one()
        assert n == 1
    finally:
        await ctx2.engine.dispose()
