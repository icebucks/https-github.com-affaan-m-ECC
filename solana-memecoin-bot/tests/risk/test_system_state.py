from __future__ import annotations

import pytest
from sqlalchemy import select, text
from sqlalchemy.exc import DBAPIError

from memebot.app import AppContext, bootstrap
from memebot.database import state
from memebot.database.models import AuditLog, Incident


async def test_fresh_start_is_paper_and_not_trading(ctx: AppContext) -> None:
    assert ctx.state.mode == "paper"
    assert ctx.state.trading_enabled is False
    assert ctx.state.live_unlock_required is True
    assert ctx.state.can_open_positions is False


async def test_kill_switch_blocks_everything_and_is_audited(ctx: AppContext) -> None:
    async with ctx.sessions() as s, s.begin():
        await state.set_trading_enabled(s, True, "user")
        v = await state.trigger_kill_switch(s, "Tagesverlustlimit erreicht", "risk_engine")
    assert v.kill_switch and v.buys_blocked and not v.trading_enabled
    assert v.mode == "paper" and v.live_unlock_required
    assert not v.can_open_positions

    async with ctx.sessions() as s:
        actions = (await s.execute(select(AuditLog.action))).scalars().all()
        incidents = (await s.execute(select(Incident.kind))).scalars().all()
    assert "kill_switch_triggered" in actions
    assert "kill_switch" in incidents


async def test_kill_switch_prevents_reenabling(ctx: AppContext) -> None:
    async with ctx.sessions() as s, s.begin():
        await state.trigger_kill_switch(s, "Wallet-Abweichung", "reconciler")
    async with ctx.sessions() as s, s.begin():
        with pytest.raises(PermissionError):
            await state.set_trading_enabled(s, True, "user")
    async with ctx.sessions() as s, s.begin():
        with pytest.raises(PermissionError):
            await state.set_buys_blocked(s, False, "user")


async def test_only_user_can_acknowledge_and_live_stays_locked(ctx: AppContext) -> None:
    async with ctx.sessions() as s, s.begin():
        await state.trigger_kill_switch(s, "Datenfeed ausgefallen", "watchdog")
    async with ctx.sessions() as s, s.begin():
        with pytest.raises(PermissionError):
            await state.acknowledge_kill_switch(s, "system", "NOTFALL QUITTIEREN")
        with pytest.raises(PermissionError):
            await state.acknowledge_kill_switch(s, "user", "ok")
    async with ctx.sessions() as s, s.begin():
        v = await state.acknowledge_kill_switch(s, "user", "NOTFALL QUITTIEREN")
    assert v.kill_switch is False
    assert v.live_unlock_required is True
    assert v.mode == "paper"


async def test_restart_never_resumes_live_automatically(ctx: AppContext, tmp_path, config_dir) -> None:
    # Live-Modus simulieren (direkt in der DB, wie nach einer früheren Freigabe) + Sperre aktiv
    async with ctx.engine.begin() as conn:
        await conn.execute(
            text("UPDATE system_state SET mode='live', live_unlock_required=1, trading_enabled=1")
        )
    await ctx.engine.dispose()
    ctx2 = await bootstrap(config_dir=config_dir, data_dir=tmp_path / "data")
    try:
        assert ctx2.state.mode == "paper"
        assert ctx2.state.trading_enabled is False
    finally:
        await ctx2.engine.dispose()


async def test_audit_log_is_immutable(ctx: AppContext) -> None:
    async with ctx.sessions() as s, s.begin():
        await state.audit(s, "user", "test_action")
    async with ctx.engine.begin() as conn:
        with pytest.raises(DBAPIError, match="unveränderlich"):
            await conn.execute(text("UPDATE audit_log SET action='manipuliert'"))
    async with ctx.engine.begin() as conn:
        with pytest.raises(DBAPIError, match="unveränderlich"):
            await conn.execute(text("DELETE FROM audit_log"))


async def test_system_state_single_row(ctx: AppContext) -> None:
    async with ctx.engine.begin() as conn:
        with pytest.raises(DBAPIError):
            await conn.execute(text("INSERT INTO system_state (id) VALUES (2)"))
        with pytest.raises(DBAPIError):
            await conn.execute(text("UPDATE system_state SET mode='yolo'"))
