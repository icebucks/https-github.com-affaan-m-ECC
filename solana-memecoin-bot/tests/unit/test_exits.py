from __future__ import annotations

from dataclasses import replace
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from pathlib import Path

import pytest

from memebot.config import load_config
from memebot.config.models import Exits, StopLoss
from memebot.exits.engine import MarketView, PositionState, decide, initial_stop_pct

T = datetime(2026, 12, 11, 12, tzinfo=UTC)
CFG = load_config(Path(__file__).resolve().parents[2] / "config")
EX: Exits = CFG.risk.exits
SL: StopLoss = CFG.risk.stop_loss


def st(**kw: object) -> PositionState:
    base = PositionState(entry_price=Decimal(1), stop_price=Decimal("0.82"), high_water=Decimal(1), tp_stage=0,
                         trailing_active=False, qty_initial=1000, qty_remaining=1000, atr_pct=Decimal(5),
                         roundtrip_cost_pct=Decimal(3), opened_at=T)
    return replace(base, **kw)  # type: ignore[arg-type]


def mv(price: str | None, **kw: object) -> MarketView:
    return MarketView(now=kw.pop("now", T + timedelta(minutes=10)), price=Decimal(price) if price else None, **kw)  # type: ignore[arg-type]


def test_initial_stop_from_atr_clamped() -> None:
    assert initial_stop_pct(Decimal(2), SL, EX) == 15          # 3×2 = 6 -> min 15
    assert initial_stop_pct(Decimal("5.5"), SL, EX) == Decimal("16.50")
    assert initial_stop_pct(Decimal(10), SL, EX) == 20         # 30 -> max 20
    assert initial_stop_pct(None, SL, EX) == 20


def test_hold() -> None:
    a = decide(st(), mv("1.05"), EX)
    assert a.sell_qty == 0 and a.state.high_water == Decimal("1.05")


def test_stop_loss() -> None:
    a = decide(st(), mv("0.80"), EX)
    assert a.sells_all and a.reason == "stop_loss"


def test_tp1_sells_quarter_and_moves_stop_to_breakeven() -> None:
    a = decide(st(), mv("1.21"), EX)
    assert (a.sell_qty, a.reason, a.state.tp_stage) == (250, "tp1", 1)
    assert a.state.stop_price == Decimal("1.03")


def test_tp2_starts_trailing() -> None:
    a = decide(st(tp_stage=1, qty_remaining=750, stop_price=Decimal("1.03")), mv("1.41"), EX)
    assert (a.sell_qty, a.reason, a.state.tp_stage, a.state.trailing_active) == (250, "tp2", 2, True)
    # Trailing: max(8 %, 2×5 %) = 10 % unter 1,41
    assert a.state.stop_price == Decimal("1.41") * Decimal("0.90")


def test_gap_through_both_targets() -> None:
    a = decide(st(), mv("1.50"), EX)
    assert (a.sell_qty, a.reason, a.state.tp_stage) == (500, "tp1+tp2", 2)


def test_trailing_follows_high_and_triggers() -> None:
    s = st(tp_stage=2, trailing_active=True, qty_remaining=500, high_water=Decimal("1.5"), stop_price=Decimal("1.35"))
    a = decide(s, mv("2.0"), EX)
    assert a.state.stop_price == Decimal("1.80") and a.sell_qty == 0
    b = decide(a.state, mv("1.79"), EX)
    assert b.sells_all and b.reason == "trailing_stop"


def test_stop_never_moves_down() -> None:
    s = st(tp_stage=2, trailing_active=True, qty_remaining=500, high_water=Decimal(2), stop_price=Decimal("1.8"))
    assert decide(s, mv("1.85"), EX).state.stop_price == Decimal("1.8")


def test_breakeven_stop_after_tp1() -> None:
    a = decide(st(tp_stage=1, qty_remaining=750, stop_price=Decimal("1.03")), mv("1.02"), EX)
    assert a.sells_all and a.reason == "breakeven_stop"


@pytest.mark.parametrize(("kw", "reason"), [
    ({"security_alarm": "DANGEROUS"}, "sicherheitsalarm:DANGEROUS"),
    ({"collapsed": True}, "liquiditaet_oder_preis_eingebrochen"),
    ({"now": T + timedelta(hours=24)}, "max_haltedauer"),
    ({"score": 30.0, "buy_share_h1": 0.3}, "momentum_verfall"),
])
def test_forced_exits(kw: dict[str, object], reason: str) -> None:
    a = decide(st(), mv("1.05", **kw), EX)
    assert a.sells_all and a.reason == reason


def test_momentum_needs_both_signals() -> None:
    assert decide(st(), mv("1.05", score=30.0, buy_share_h1=0.6), EX).sell_qty == 0
    assert decide(st(), mv("1.05", score=30.0), EX).sell_qty == 0


def test_unknown_price_does_nothing_but_alarm_still_exits() -> None:
    assert decide(st(), mv(None), EX).sell_qty == 0
    assert decide(st(), mv(None, security_alarm="DANGEROUS"), EX).sells_all
