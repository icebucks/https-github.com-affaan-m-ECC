"""Risk Engine: jede Ablehnungsregel und Property-Tests für Größen-Invarianten."""

from __future__ import annotations

from dataclasses import replace
from datetime import UTC, datetime, timedelta
from decimal import Decimal

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from memebot.config import hard_limits as hl
from memebot.config import load_config
from memebot.config.models import RiskConfig
from memebot.risk.engine import OpenPosition, OrderIntent, PortfolioSnapshot, evaluate, loss_limit_breach

NOW = datetime(2026, 12, 11, 12, tzinfo=UTC)


@pytest.fixture(scope="module")
def cfg() -> RiskConfig:
    from pathlib import Path

    return load_config(Path(__file__).resolve().parents[2] / "config").risk


def intent(**kw: object) -> OrderIntent:
    base = OrderIntent(mint="M", strategy="early_momentum", security_class="SAFE", risk_score=5,
                       data_quality=Decimal("0.9"), stop_pct=Decimal(18), roundtrip_cost_pct=Decimal(3),
                       expected_reward_pct=Decimal(60), liquidity_cap_eur=Decimal(500))
    return replace(base, **kw)  # type: ignore[arg-type]


def snap(**kw: object) -> PortfolioSnapshot:
    base = PortfolioSnapshot(now=NOW, start_eur=Decimal(500), trading_eur=Decimal(400), cash_free_eur=Decimal(400),
                             realized_total_eur=Decimal(0), positions=(), day_start_equity=Decimal(500),
                             week_start_equity=Decimal(500), consecutive_losses=0, last_loss_at=None,
                             losses_today=0, can_open_positions=True)
    return replace(base, **kw)  # type: ignore[arg-type]


def run(cfg: RiskConfig, i: OrderIntent | None = None, s: PortfolioSnapshot | None = None,
        factor: Decimal = Decimal(1), maxpos: int = 3):  # type: ignore[no-untyped-def]
    return evaluate(i or intent(), s or snap(), cfg, regime_factor=factor, regime_max_positions=maxpos,
                    buy_stop_before_end=timedelta(minutes=30))


def test_approved_size_from_stop(cfg: RiskConfig) -> None:
    d = run(cfg)
    assert d.approved
    # Risiko 2,50 € / (18 % Stop + 3 % Kosten + 1 % Puffer) = 11,36 €
    assert d.size_eur == Decimal("11.36") and d.limits["bindend"] == "risiko"
    assert d.risk_eur <= hl.MAX_RISK_PER_TRADE_EUR


@pytest.mark.parametrize(("i_kw", "s_kw", "text"), [
    ({"security_class": "WARNING"}, {}, "Sicherheitsklasse WARNING"),
    ({"security_class": "UNKNOWN"}, {}, "Sicherheitsklasse UNKNOWN"),
    ({"security_class": "DANGEROUS"}, {}, "Sicherheitsklasse DANGEROUS"),
    ({"risk_score": 11}, {}, "Rug-Risk-Score 11"),
    ({"data_quality": Decimal("0.7")}, {}, "Datenqualität"),
    ({"stop_pct": Decimal(25)}, {}, "Stop 25"),
    ({"roundtrip_cost_pct": Decimal(9)}, {}, "Roundtrip-Kosten"),
    ({"expected_reward_pct": Decimal(30)}, {}, "Chance/Risiko"),
    ({"liquidity_cap_eur": None}, {}, "Liquiditätsgrenze unbekannt"),
    ({"liquidity_cap_eur": Decimal(3)}, {}, "Positionsgröße"),
    ({}, {"can_open_positions": False}, "Notfall"),
    ({}, {"positions": (OpenPosition("M", Decimal(10), Decimal(-2)),)}, "kein Nachkauf"),
    ({}, {"positions": tuple(OpenPosition(f"X{i}", Decimal(10), Decimal(0)) for i in range(3))}, "offene Positionen"),
    ({}, {"losses_today": 3}, "Pause bis morgen"),
    ({}, {"consecutive_losses": 2, "last_loss_at": NOW - timedelta(minutes=10)}, "Verluste in Folge"),
    ({}, {"session_end_at": NOW + timedelta(minutes=20)}, "Sitzungsende"),
    ({}, {"cash_free_eur": Decimal(4)}, "Positionsgröße"),
])
def test_rejections(cfg: RiskConfig, i_kw: dict[str, object], s_kw: dict[str, object], text: str) -> None:
    d = run(cfg, intent(**i_kw), snap(**s_kw))
    assert not d.approved
    assert any(text in r for r in d.reasons), d.reasons


def test_cooldown_expires(cfg: RiskConfig) -> None:
    assert run(cfg, s=snap(consecutive_losses=2, last_loss_at=NOW - timedelta(minutes=61))).approved


def test_regime(cfg: RiskConfig) -> None:
    assert not run(cfg, factor=Decimal(0), maxpos=0).approved
    d = run(cfg, factor=Decimal("0.6"), maxpos=2)
    assert d.approved and d.size_eur == Decimal("6.81")
    two = snap(positions=tuple(OpenPosition(f"X{i}", Decimal(10), Decimal(0)) for i in range(2)))
    assert not run(cfg, s=two, factor=Decimal("0.6"), maxpos=2).approved


def test_daily_and_weekly_limit_trigger_kill_switch(cfg: RiskConfig) -> None:
    s = snap(realized_total_eur=Decimal(-10))           # −10 € von 500 € = −2 %
    d = run(cfg, s=s)
    assert not d.approved and d.kill_switch and "Tagesverlust" in d.kill_switch
    w = snap(realized_total_eur=Decimal(-5), day_start_equity=Decimal(495), week_start_equity=Decimal(530))
    assert loss_limit_breach(w, cfg) is not None and "Wochenverlust" in str(loss_limit_breach(w, cfg))


def test_unrealized_losses_count(cfg: RiskConfig) -> None:
    s = snap(positions=(OpenPosition("X", Decimal(30), Decimal(-10)),))
    assert loss_limit_breach(s, cfg) is not None


def test_sells_never_go_through_risk_engine(cfg: RiskConfig) -> None:
    assert not run(cfg, intent(is_buy=False)).approved


@settings(max_examples=300, deadline=None)
@given(
    stop=st.decimals(15, 20, places=2), rt=st.decimals(0, 8, places=2), reward=st.decimals(0, 300, places=1),
    cash=st.decimals(0, 400, places=2), liq=st.decimals(0, 1000, places=2), factor=st.sampled_from([Decimal("0.6"), Decimal(1)]),
    invested=st.decimals(0, 240, places=2), realized=st.decimals(-9, 200, places=2),
)
def test_size_invariants(cfg: RiskConfig, stop: Decimal, rt: Decimal, reward: Decimal, cash: Decimal, liq: Decimal,
                         factor: Decimal, invested: Decimal, realized: Decimal) -> None:
    pos = (OpenPosition("X", invested, Decimal(0)),) if invested else ()
    s = snap(cash_free_eur=cash, positions=pos, realized_total_eur=realized)
    d = run(cfg, intent(stop_pct=stop, roundtrip_cost_pct=rt, expected_reward_pct=reward, liquidity_cap_eur=liq), s,
            factor=factor)
    if d.approved:
        assert cfg.min_position_eur <= d.size_eur <= hl.MAX_POSITION_EUR
        assert d.size_eur <= cash and d.size_eur <= liq
        assert d.risk_eur <= hl.MAX_RISK_PER_TRADE_EUR + Decimal("0.01")
        assert invested + d.size_eur <= s.trading_equity * Decimal("0.6") + Decimal("0.01")


def test_manual_approval_only_for_warning_and_capped(cfg: RiskConfig) -> None:
    ok = run(cfg, intent(security_class="WARNING", risk_score=25, manual_approval=True))
    assert ok.approved
    assert not run(cfg, intent(security_class="WARNING", risk_score=25)).approved      # ohne Freigabe nie
    too_risky = run(cfg, intent(security_class="WARNING", risk_score=31, manual_approval=True))
    assert not too_risky.approved and any("manuelle Freigabe" in r for r in too_risky.reasons)
    for cls in ("DANGEROUS", "UNKNOWN"):
        assert not run(cfg, intent(security_class=cls, risk_score=5, manual_approval=True)).approved
    # Freigabe hebt keine anderen Grenzen auf
    assert not run(cfg, intent(security_class="WARNING", risk_score=20, manual_approval=True,
                               data_quality=Decimal("0.5"))).approved
