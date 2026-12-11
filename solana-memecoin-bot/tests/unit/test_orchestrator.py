from __future__ import annotations

import asyncio
from datetime import timedelta

import pytest
from bot_fakes import make_bot, seed_token
from scanner_fakes import Clock
from sqlalchemy import select

from memebot.app import AppContext
from memebot.config import hard_limits as hl
from memebot.database import state
from memebot.database.models import ApprovalRequest, Incident, MarketSnapshot, Position
from memebot.runtime.control import Control


async def test_start_runs_recovery_and_enables_trading(ctx: AppContext) -> None:
    bot = make_bot(ctx, Clock())
    async with ctx.sessions() as s, s.begin():
        await state.set_buys_blocked(s, True, actor="user", reason="App wird beendet")
    await bot.start()
    async with ctx.sessions() as s:
        st = await state.get_state(s)
    assert st.trading_enabled and not st.buys_blocked
    assert bot.bus.recent[-1].kind == "status"


async def test_start_keeps_kill_switch(ctx: AppContext) -> None:
    async with ctx.sessions() as s, s.begin():
        await state.trigger_kill_switch(s, "test", actor="system")
    bot = make_bot(ctx, Clock())
    await bot.start()
    async with ctx.sessions() as s:
        st = await state.get_state(s)
    assert st.kill_switch and not st.trading_enabled
    assert "Notfall-Stopp aktiv" in bot.bus.recent[-1].text
    assert await bot.signal_tick() == []          # keine Signale/Käufe


async def test_safe_signal_buys_through_risk_engine(ctx: AppContext) -> None:
    clock = Clock()
    bot = make_bot(ctx, clock)
    await bot.start()
    await seed_token(ctx, clock)
    sigs = await bot.signal_tick()
    assert len(sigs) == 1
    async with ctx.sessions() as s:
        p = (await s.execute(select(Position))).scalar_one()
    assert p.status == "open" and p.entry_context["manual_approval"] is False
    assert any(e.kind == "buy" for e in bot.bus.recent)
    assert await bot.signal_tick() == []          # kein Nachkauf im selben Token


async def test_warning_goes_to_approval_queue_and_expires(ctx: AppContext) -> None:
    clock = Clock()
    bot = make_bot(ctx, clock)
    await bot.start()
    await seed_token(ctx, clock, cls="WARNING", risk=20)
    await seed_token(ctx, clock, mint="M2", cls="WARNING", risk=hl.MANUAL_APPROVAL_MAX_RISK_SCORE + 1)
    await bot.signal_tick()
    await bot.signal_tick()                        # keine doppelte Anfrage
    async with ctx.sessions() as s:
        reqs = (await s.execute(select(ApprovalRequest))).scalars().all()
        assert (await s.execute(select(Position))).first() is None
    assert [r.mint for r in reqs] == ["M1"]
    clock.advance(minutes=hl.MANUAL_APPROVAL_TTL_MIN + 1)
    await bot.approval_tick()
    with pytest.raises(ValueError):
        await Control(bot).decide_approval(reqs[0].id, True, "user")
    async with ctx.sessions() as s:
        assert (await s.get(ApprovalRequest, reqs[0].id)).status == "expired"  # type: ignore[union-attr]


async def test_approved_warning_is_bought_with_manual_flag(ctx: AppContext) -> None:
    clock = Clock()
    bot = make_bot(ctx, clock)
    await bot.start()
    await seed_token(ctx, clock, cls="WARNING", risk=20)
    await bot.signal_tick()
    req = (await bot.approvals.pending())[0]
    await Control(bot).decide_approval(req.id, True, "telegram")
    with pytest.raises(ValueError):                # nur einmal entscheidbar
        await Control(bot).decide_approval(req.id, False, "user")
    await bot.approval_tick()
    async with ctx.sessions() as s:
        r = await s.get(ApprovalRequest, req.id)
        p = (await s.execute(select(Position))).scalar_one()
    assert r is not None and r.status == "executed" and r.position_id == p.id and r.decided_by == "telegram"
    assert p.entry_context["manual_approval"] is True


async def test_approval_fails_if_token_became_dangerous(ctx: AppContext) -> None:
    clock = Clock()
    bot = make_bot(ctx, clock)
    await bot.start()
    await seed_token(ctx, clock, cls="WARNING", risk=20)
    await bot.signal_tick()
    req = (await bot.approvals.pending())[0]
    await Control(bot).decide_approval(req.id, True, "user")
    from memebot.database.models import Token
    async with ctx.sessions() as s, s.begin():
        tok = await s.get(Token, "M1")
        assert tok is not None
        tok.security_class, tok.risk_score = "DANGEROUS", 100
    await bot.approval_tick()
    async with ctx.sessions() as s:
        r = await s.get(ApprovalRequest, req.id)
        assert (await s.execute(select(Position).where(Position.status == "open"))).first() is None
    assert r is not None and r.status == "failed" and "DANGEROUS" in (r.note or "")


async def test_in_progress_bar_is_not_used(ctx: AppContext) -> None:
    clock = Clock()
    bot = make_bot(ctx, clock)
    await seed_token(ctx, clock, bars=3)
    clock.advance(minutes=2)                       # laufende Kerze 12:00–12:05
    async with ctx.sessions() as s, s.begin():
        s.add(MarketSnapshot(mint="M1", ts=clock.t - timedelta(seconds=10), source="dexscreener", pair_address="P",
                             price_usd=0.5, windows_distinct=True, quality_flags=[]))
    bars = await bot.bars_for("M1", clock.t)
    assert bars and all(b.close == 0.001 for b in bars)


async def test_loop_errors_are_recorded_and_loop_continues(ctx: AppContext) -> None:
    bot = make_bot(ctx, Clock())
    calls = 0

    async def boom() -> None:
        nonlocal calls
        calls += 1
        raise RuntimeError("kaputt")

    task = asyncio.create_task(bot._loop("test", 0.01, boom))
    await asyncio.sleep(0.1)
    bot.stop()
    await task
    assert calls >= 2 and bot.health["test"].errors == calls
    async with ctx.sessions() as s:
        inc = (await s.execute(select(Incident).where(Incident.kind == "loop_test_failed"))).scalars().all()
    assert len(inc) == 1                            # gedrosselt: höchstens ein Vorfall je 10 min
    assert any(e.kind == "incident" for e in bot.bus.recent)


async def test_shutdown_choices(ctx: AppContext) -> None:
    clock = Clock()
    bot = make_bot(ctx, clock)
    await bot.start()
    await seed_token(ctx, clock)
    await bot.signal_tick()
    with pytest.raises(ValueError):
        await bot.shutdown("none")
    with pytest.raises(PermissionError):
        await bot.shutdown("leave", "falsch")
    res = await bot.shutdown("sell_all")
    assert res["open_before"] == 1 and res["not_sold"] == []
    async with ctx.sessions() as s:
        p = (await s.execute(select(Position))).scalar_one()
        st = await state.get_state(s)
    assert p.status == "closed" and p.exit_reason == "sitzungsende" and st.buys_blocked


async def test_telegram_cannot_ack_kill_switch(ctx: AppContext) -> None:
    bot = make_bot(ctx, Clock())
    c = Control(bot)
    await c.act("kill_switch", "telegram")
    with pytest.raises(PermissionError):
        await c.act("resume", "telegram")
    with pytest.raises(PermissionError):
        await c.acknowledge_kill_switch("falsch")
    await c.acknowledge_kill_switch("NOTFALL QUITTIEREN")
    with pytest.raises(PermissionError):
        await c.act("pause", "fremd")


async def test_analysis_tick_analyses_and_flags_degradation(ctx: AppContext) -> None:
    from memebot.database.models import TradeAnalysis

    clock = Clock()
    bot = make_bot(ctx, clock, full=True)
    async with ctx.sessions() as s, s.begin():
        for i in range(20):
            s.add(Position(mint=f"X{i}", symbol="X", mode="paper", status="closed", strategy="breakout",
                           strategy_version="vB", opened_at=clock.t - timedelta(hours=5), closed_at=clock.t - timedelta(hours=3),
                           decimals=6, planned_size_eur=10, risk_eur=2, stop_pct=18, atr_pct=5, roundtrip_cost_pct=3,
                           regime_at_entry="NEUTRAL", entry_context={"score": 80}, cost_eur=10,
                           realized_pnl_eur=0.3 if i % 2 else -1.0, exit_reason="stop_loss", entry_price_usd=1.0))
    await bot.analysis_tick()
    async with ctx.sessions() as s:
        assert len((await s.execute(select(TradeAnalysis))).scalars().all()) == 20
    alerts = [e for e in bot.bus.recent if e.kind == "incident" and "degradiert" in e.text]
    assert len(alerts) == 1
    await bot.analysis_tick()                                    # nicht erneut melden
    assert len([e for e in bot.bus.recent if e.kind == "incident" and "degradiert" in e.text]) == 1
    assert await bot.wallet_tick() == 0


async def test_unclear_live_order_keeps_buys_blocked_across_restarts(ctx: AppContext) -> None:
    from typing import Any

    from memebot.execution.orders import create_order, transition

    clock = Clock()
    async with ctx.sessions() as s, s.begin():
        o = await create_order(s, key="L1", position_id=1, mint="M1", side="buy", stage="entry", mode="live",
                               amount_in_raw=1, now=clock.t)
        assert o is not None
        for st in ("RISK_APPROVED", "QUOTED", "VALIDATED", "SIGNED", "SUBMITTED"):
            await transition(s, o, st, clock.t)
        o.signature = "SIGL"

    class Chain:
        async def get_signature_statuses(self, sigs: list[str]) -> list[dict[str, Any] | None]:
            return [None for _ in sigs]

    bot = make_bot(ctx, clock)
    bot.live_chain = Chain()
    rec = await bot.start()
    assert rec["live_stuck"] == 1
    async with ctx.sessions() as s:
        assert (await state.get_state(s)).buys_blocked
    bot2 = make_bot(ctx, clock)                             # Neustart: Sperre bleibt
    await bot2.start()
    async with ctx.sessions() as s, s.begin():
        assert (await state.get_state(s)).buys_blocked
        await state.set_buys_blocked(s, False, actor="user", reason="Wallet geprüft")
        await state.set_buys_blocked(s, True, actor="system", reason="App wird beendet")
    await make_bot(ctx, clock).start()                      # nach deiner Freigabe: normal
    async with ctx.sessions() as s:
        assert not (await state.get_state(s)).buys_blocked
