"""Ende-zu-Ende im Paper-Modus: Freigabe → Fill → Position → Teilgewinne/Stop → Buchhaltung → Beenden."""

from __future__ import annotations

import asyncio
import random
from datetime import timedelta
from decimal import Decimal
from typing import Any

import pytest
from scanner_fakes import Clock, FakePairs, snap
from sqlalchemy import func, select
from trading_fakes import Market, Prices, no_sleep

from memebot.app import AppContext
from memebot.database import state
from memebot.database.models import LedgerEntry, MarketSnapshot, Order, Position, RiskDecisionRow, Token
from memebot.execution.paper import EurRates, PaperExecutor
from memebot.trading.engine import EntrySignal, TradingEngine


def engine(ctx: AppContext, market: Market, clock: Clock, pairs: FakePairs, failure: float = 0.0,
           sleep: Any = no_sleep) -> TradingEngine:
    cfg = ctx.config
    paper = cfg.trading.paper.model_copy(update={"simulated_tx_failure_rate": failure})
    cfg = cfg.model_copy(update={"trading": cfg.trading.model_copy(update={"paper": paper})})
    rates = EurRates(Prices(), clock)
    ex = PaperExecutor(cfg, market, rates, sleep=sleep, rng=random.Random(7))
    te = TradingEngine(cfg, ctx.sessions, executor=ex, rates=rates, pairs=pairs, clock=clock)
    te.regime = "RISK_ON"
    return te


async def seed(ctx: AppContext, clock: Clock, mint: str = "M1", price: float = 0.001, **tok: Any) -> None:
    async with ctx.sessions() as s, s.begin():
        st = await state.get_state(s)
        if not st.trading_enabled:
            await state.set_trading_enabled(s, True, actor="user")
        base = dict(mint=mint, symbol=mint, first_source="test", status="candidate", first_seen_at=clock.t,
                    status_changed_at=clock.t, security_class="SAFE", risk_score=4, decimals=6,
                    roundtrip_loss_pct=3.0, last_score=85.0, last_data_quality=0.9)
        base.update(tok)
        s.add(Token(**base))
        s.add(MarketSnapshot(mint=mint, ts=clock.t, source="dexscreener", pair_address=f"P{mint}", price_usd=price,
                             liquidity_usd=200_000.0, windows_distinct=True, quality_flags=[]))


def sig(mint: str = "M1") -> EntrySignal:
    return EntrySignal(mint=mint, strategy="early_momentum", strategy_version="v1", expected_reward_pct=Decimal(60),
                       atr_pct=Decimal(6), reason={"test": True})


async def pos(ctx: AppContext, pid: int) -> Position:
    async with ctx.sessions() as s:
        p = await s.get(Position, pid)
        assert p is not None
        return p


async def cash(ctx: AppContext) -> float:
    async with ctx.sessions() as s:
        return float((await s.execute(select(func.sum(LedgerEntry.amount_eur)))).scalar_one())


async def test_entry_books_actual_fill(ctx: AppContext) -> None:
    clock, pairs, m = Clock(), FakePairs(), Market(price=0.001)
    await seed(ctx, clock)
    r = await engine(ctx, m, clock, pairs).try_entry(sig())
    assert r.ok and r.position_id is not None
    p = await pos(ctx, r.position_id)
    assert p.status == "open" and p.qty_initial == p.qty_remaining > 0
    # Stop 18 % (3×6 % ATR), Risiko 2,50 € / (18+3+1) % = 11,36 €
    assert p.planned_size_eur == pytest.approx(11.36) and p.stop_pct == pytest.approx(18.0)
    assert p.stop_price_usd == pytest.approx(p.entry_price_usd * 0.82)
    assert p.entry_price_usd == pytest.approx(0.001 / 0.995, rel=1e-3)   # Fill inkl. 0,5 % Zuschlag
    assert await cash(ctx) == pytest.approx(400 - p.cost_eur, abs=1e-6)
    async with ctx.sessions() as s:
        states = (await s.execute(select(Order.state))).scalars().all()
    assert states == ["RECONCILED"]


async def test_rejected_entry_is_logged_and_reserves_nothing(ctx: AppContext) -> None:
    clock, pairs, m = Clock(), FakePairs(), Market()
    await seed(ctx, clock, security_class="WARNING")
    r = await engine(ctx, m, clock, pairs).try_entry(sig())
    assert not r.ok and r.position_id is None and m.calls == 0
    async with ctx.sessions() as s:
        d = (await s.execute(select(RiskDecisionRow))).scalar_one()
        assert (await s.execute(select(func.count()).select_from(Position))).scalar_one() == 0
    assert not d.approved and any("WARNING" in x for x in d.reasons)


async def test_no_trading_without_explicit_enable(ctx: AppContext) -> None:
    clock, pairs, m = Clock(), FakePairs(), Market()
    await seed(ctx, clock)
    async with ctx.sessions() as s, s.begin():
        await state.set_trading_enabled(s, False, actor="user")
    assert not (await engine(ctx, m, clock, pairs).try_entry(sig())).ok


async def test_partial_profits_trailing_and_pnl(ctx: AppContext) -> None:
    clock, pairs, m = Clock(), FakePairs(), Market(price=0.001, sell_loss_pct=0.0)
    await seed(ctx, clock)
    te = engine(ctx, m, clock, pairs)
    pid = (await te.try_entry(sig())).position_id
    assert pid is not None
    for price, expect in ((0.00125, "tp1"), (0.00145, "tp2")):
        m.price = price
        pairs.data["M1"] = [snap("M1", price_usd=price)]
        clock.advance(minutes=5)
        assert await te.manage() == [(pid, expect)]
    p = await pos(ctx, pid)
    assert p.tp_stage == 2 and p.trailing_active and p.qty_remaining == p.qty_initial - 2 * (p.qty_initial // 4)
    m.price = 0.0012
    pairs.data["M1"] = [snap("M1", price_usd=0.0012)]
    clock.advance(minutes=5)
    assert await te.manage() == [(pid, "trailing_stop")]
    p = await pos(ctx, pid)
    assert p.status == "closed" and p.realized_pnl_eur > 0 and p.qty_remaining == 0
    # Kassenbuch und realisierter Gewinn stimmen überein
    assert await cash(ctx) == pytest.approx(400 + p.realized_pnl_eur, abs=1e-6)


async def test_stop_loss_realizes_loss_and_cooldown_counts(ctx: AppContext) -> None:
    clock, pairs, m = Clock(), FakePairs(), Market(price=0.001)
    await seed(ctx, clock)
    te = engine(ctx, m, clock, pairs)
    pid = (await te.try_entry(sig())).position_id
    assert pid is not None
    m.price = 0.0008
    pairs.data["M1"] = [snap("M1", price_usd=0.0008)]
    assert await te.manage() == [(pid, "stop_loss")]
    p = await pos(ctx, pid)
    assert p.status == "closed" and p.realized_pnl_eur < 0
    # Verlust bleibt beim geplanten Risiko (Gap-Risiko ausgenommen)
    assert -p.realized_pnl_eur <= p.risk_eur + 0.5


async def test_unsellable_is_marked_as_full_loss(ctx: AppContext) -> None:
    clock, pairs, m = Clock(), FakePairs(), Market(price=0.001)
    await seed(ctx, clock)
    te = engine(ctx, m, clock, pairs)
    pid = (await te.try_entry(sig())).position_id
    assert pid is not None
    m.routes = False
    pairs.data["M1"] = [snap("M1", price_usd=0.0005)]
    await te.manage()
    p = await pos(ctx, pid)
    assert p.status == "unsellable" and p.realized_pnl_eur == pytest.approx(-p.cost_eur, abs=1e-6)


async def test_security_alarm_exits(ctx: AppContext) -> None:
    clock, pairs, m = Clock(), FakePairs(), Market(price=0.001)
    await seed(ctx, clock)
    te = engine(ctx, m, clock, pairs)
    pid = (await te.try_entry(sig())).position_id
    async with ctx.sessions() as s, s.begin():
        tok = await s.get(Token, "M1")
        assert tok is not None
        tok.security_class = "DANGEROUS"
    pairs.data["M1"] = [snap("M1", price_usd=0.001)]
    assert await te.manage() == [(pid, "sicherheitsalarm:DANGEROUS")]


async def test_failed_buy_costs_fee_and_releases_reservation(ctx: AppContext) -> None:
    clock, pairs, m = Clock(), FakePairs(), Market()
    await seed(ctx, clock)
    r = await engine(ctx, m, clock, pairs, failure=1.0).try_entry(sig())
    assert not r.ok and r.error == "tx_fehlgeschlagen_simuliert"
    p = await pos(ctx, r.position_id or 0)
    assert p.status == "failed" and p.realized_pnl_eur < 0
    assert await cash(ctx) == pytest.approx(400 + p.realized_pnl_eur)


async def test_price_deviation_rejects_fill(ctx: AppContext) -> None:
    clock, pairs, m = Clock(), FakePairs(), Market(price=0.0012)   # Quote 20 % über Marktpreis
    await seed(ctx, clock, price=0.001)
    r = await engine(ctx, m, clock, pairs).try_entry(sig())
    p = await pos(ctx, r.position_id or 0)
    assert p.status == "failed" and p.exit_reason == "preisabweichung"
    assert await cash(ctx) == 400


async def test_hundred_parallel_intents_never_overbook(ctx: AppContext) -> None:
    """Kapital nie überbucht, auch bei 100 gleichzeitigen Kaufversuchen (BEGIN IMMEDIATE)."""
    clock, pairs, m = Clock(), FakePairs(), Market()
    for i in range(100):
        await seed(ctx, clock, mint=f"T{i}")

    async def slow(_: float) -> None:
        await asyncio.sleep(0.01)

    te = engine(ctx, m, clock, pairs, sleep=slow)
    results = await asyncio.gather(*(te.try_entry(sig(f"T{i}")) for i in range(100)))
    assert sum(r.ok for r in results) == 3                     # max. 3 Positionen
    async with ctx.sessions() as s:
        positions = (await s.execute(select(Position).where(Position.status == "open"))).scalars().all()
        approved = (await s.execute(select(func.count()).select_from(RiskDecisionRow)
                                    .where(RiskDecisionRow.approved))).scalar_one()
    assert len(positions) == 3 and approved == 3
    assert sum(p.cost_eur for p in positions) <= 400 * 0.6


async def test_daily_loss_limit_triggers_kill_switch(ctx: AppContext) -> None:
    clock, pairs, m = Clock(), FakePairs(), Market(price=0.001)
    await seed(ctx, clock)
    te = engine(ctx, m, clock, pairs)
    await te.manage()                       # Tagesanfangswert festhalten
    async with ctx.sessions() as s, s.begin():
        s.add(LedgerEntry(ts=clock.t, mode="paper", kind="fee", amount_eur=-0.01))
        s.add(Position(mint="X", mode="paper", status="closed", strategy="s", strategy_version="v", decimals=6,
                       qty_initial=1, qty_remaining=0, planned_size_eur=10, risk_eur=2, stop_pct=18, atr_pct=1,
                       roundtrip_cost_pct=1, regime_at_entry="RISK_ON", entry_context={}, cost_eur=0,
                       cost_remaining_eur=0, proceeds_eur=0, fees_eur=0, realized_pnl_eur=-11.0, tp_stage=0,
                       trailing_active=False, mae_pct=0, mfe_pct=0, opened_at=clock.t, closed_at=clock.t))
    clock.advance(minutes=1)
    await te.manage()
    async with ctx.sessions() as s:
        st = await state.get_state(s)
    assert st.kill_switch and st.mode == "paper" and st.buys_blocked


async def test_shutdown_option_a(ctx: AppContext) -> None:
    clock, pairs, m = Clock(), FakePairs(), Market(price=0.001)
    await seed(ctx, clock)
    te = engine(ctx, m, clock, pairs)
    pid = (await te.try_entry(sig())).position_id
    open_ = await te.begin_shutdown()
    assert [p.id for p in open_] == [pid]
    async with ctx.sessions() as s:
        assert (await state.get_state(s)).buys_blocked
    await seed(ctx, clock, mint="M2")
    assert not (await te.try_entry(sig("M2"))).ok              # Käufe sofort blockiert
    with pytest.raises(PermissionError):
        await te.leave_unprotected("ja")
    assert await te.sell_all() == []
    assert (await pos(ctx, pid or 0)).exit_reason == "sitzungsende"


async def test_leave_unprotected_is_audited(ctx: AppContext) -> None:
    from memebot.database.models import AuditLog

    clock, pairs, m = Clock(), FakePairs(), Market()
    await seed(ctx, clock)
    te = engine(ctx, m, clock, pairs)
    await te.try_entry(sig())
    await te.begin_shutdown()
    await te.leave_unprotected("UNGESCHUETZT OFFEN LASSEN")
    async with ctx.sessions() as s:
        acts = (await s.execute(select(AuditLog.action))).scalars().all()
    assert "positions_left_unprotected" in acts


def test_unused() -> None:
    assert timedelta(0) == timedelta(0)


async def test_recovery_after_crash_releases_reservation(ctx: AppContext) -> None:
    from memebot.execution.orders import create_order, transition

    clock, pairs, m = Clock(), FakePairs(), Market()
    await seed(ctx, clock)
    async with ctx.sessions() as s, s.begin():
        p = Position(mint="M1", mode="paper", status="pending", strategy="s", strategy_version="v", decimals=6,
                     qty_initial=0, qty_remaining=0, planned_size_eur=11, risk_eur=2.5, stop_pct=18, atr_pct=6,
                     roundtrip_cost_pct=3, regime_at_entry="RISK_ON", entry_context={}, cost_eur=0,
                     cost_remaining_eur=0, proceeds_eur=0, fees_eur=0, realized_pnl_eur=0, tp_stage=0,
                     trailing_active=False, mae_pct=0, mfe_pct=0, opened_at=clock.t)
        s.add(p)
        await s.flush()
        o = await create_order(s, key="crash", position_id=p.id, mint="M1", side="buy", stage="entry", mode="paper",
                               amount_in_raw=1, now=clock.t)
        assert o is not None
        await transition(s, o, "RISK_APPROVED", clock.t)
    te = engine(ctx, m, clock, pairs)
    assert await te.recover() == {"orders": 1, "positions": 1}
    assert await te.recover() == {"orders": 0, "positions": 0}       # idempotent
    assert (await te.try_entry(sig())).ok                              # Reservierung freigegeben
