from __future__ import annotations

import random
from decimal import Decimal

import pytest
from scanner_fakes import T0
from sqlalchemy import select
from trading_fakes import Market, Prices, no_sleep

from memebot.app import AppContext
from memebot.database.models import OrderEvent
from memebot.execution.orders import InvalidTransition, can_transition, create_order, transition
from memebot.execution.paper import USDC_MINT, EurRates, PaperExecutor


@pytest.mark.parametrize(("src", "dst", "mode", "ok"), [
    ("CREATED", "RISK_APPROVED", "paper", True),
    ("CREATED", "SUBMITTED", "paper", False),          # ohne Risk-Freigabe nie zur Ausführung
    ("RISK_APPROVED", "SIGNED", "live", False),        # ohne Quote/Validierung keine Signatur
    ("VALIDATED", "CONFIRMED", "paper", True),
    ("VALIDATED", "CONFIRMED", "live", False),         # live muss signiert + gesendet werden
    ("SUBMITTED", "CONFIRMED", "live", True),
    ("CONFIRMED", "RECONCILED", "live", True),
    ("FAILED", "CONFIRMED", "live", False),
    ("RECONCILED", "SUBMITTED", "live", False),
    ("EXPIRED", "STUCK", "live", True),
])
def test_transitions(src: str, dst: str, mode: str, ok: bool) -> None:
    assert can_transition(src, dst, mode) is ok


async def test_idempotency_and_event_log(ctx: AppContext) -> None:
    async with ctx.sessions() as s, s.begin():
        o = await create_order(s, key="pos1:entry", position_id=1, mint="M", side="buy", stage="entry",
                               mode="paper", amount_in_raw=10, now=T0)
        assert o is not None
        assert await create_order(s, key="pos1:entry", position_id=1, mint="M", side="buy", stage="entry",
                                  mode="paper", amount_in_raw=10, now=T0) is None
        await transition(s, o, "RISK_APPROVED", T0)
        with pytest.raises(InvalidTransition):
            await transition(s, o, "CONFIRMED", T0)
    async with ctx.sessions() as s:
        ev = (await s.execute(select(OrderEvent.to_state).order_by(OrderEvent.id))).scalars().all()
    assert ev == ["CREATED", "RISK_APPROVED"]


def ex(ctx: AppContext, m: Market, failure: float = 0.0, seed: int = 1) -> PaperExecutor:
    cfg = ctx.config
    paper = cfg.trading.paper.model_copy(update={"simulated_tx_failure_rate": failure})
    cfg = cfg.model_copy(update={"trading": cfg.trading.model_copy(update={"paper": paper})})
    return PaperExecutor(cfg, m, EurRates(Prices()), sleep=no_sleep, rng=random.Random(seed))


async def test_fill_uses_second_quote_minus_surcharge(ctx: AppContext) -> None:
    m = Market(price=0.001)
    m.drift_after_first = 0.01      # Preis steigt zwischen den Quotes um 1 %
    f = await ex(ctx, m).swap(USDC_MINT, "M", 10_000_000)
    assert f.ok and m.calls == 2
    second = int(10 / (0.001 * 1.01) * 1e6)
    assert f.out_raw == second * (10_000 - 50) // 10_000
    assert f.fee_eur == Decimal(105_000) / Decimal(1e9) * 50


async def test_slippage_exceeded_fails_with_fee(ctx: AppContext) -> None:
    m = Market()
    m.drift_after_first = 0.05      # 5 % schlechter > 3 % erlaubte Slippage
    f = await ex(ctx, m).swap(USDC_MINT, "M", 10_000_000)
    assert not f.ok and f.error == "slippage_ueberschritten" and f.fee_eur > 0


async def test_simulated_failure_rate(ctx: AppContext) -> None:
    fails = 0
    e = ex(ctx, Market(), failure=0.3, seed=42)
    for _ in range(200):
        f = await e.swap(USDC_MINT, "M", 1_000_000)
        fails += (not f.ok)
    assert 40 <= fails <= 80
    assert (await ex(ctx, Market(), failure=0.0).swap(USDC_MINT, "M", 1_000_000)).ok


async def test_no_route(ctx: AppContext) -> None:
    m = Market()
    m.routes = False
    f = await ex(ctx, m).swap("M", USDC_MINT, 1_000)
    assert not f.ok and f.error == "keine_route" and f.fee_eur == 0
