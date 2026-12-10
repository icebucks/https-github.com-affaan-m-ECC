"""Property-Tests: Keine Konfiguration oberhalb der festen Grenzen wird akzeptiert."""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import yaml
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

from memebot.config import ConfigError, load_config
from memebot.config import hard_limits as hl

LIMITS = {
    "risk_per_trade_pct": hl.MAX_RISK_PER_TRADE_PCT,
    "max_risk_per_trade_eur": hl.MAX_RISK_PER_TRADE_EUR,
    "daily_loss_limit_pct": hl.MAX_DAILY_LOSS_PCT,
    "max_position_eur": hl.MAX_POSITION_EUR,
    "max_total_invested_pct": hl.MAX_TOTAL_INVESTED_PCT,
    "max_per_coin_pct": hl.MAX_PER_COIN_PCT,
}


@settings(max_examples=60, suppress_health_check=[HealthCheck.function_scoped_fixture], deadline=None)
@given(key=st.sampled_from(sorted(LIMITS)), excess=st.decimals(min_value="0.01", max_value="1000", places=2))
def test_any_value_above_limit_is_rejected(config_dir: Path, key: str, excess: Decimal) -> None:
    p = config_dir / "risk.yaml"
    original = p.read_text(encoding="utf-8")
    try:
        data = yaml.safe_load(original)
        data[key] = float(LIMITS[key] + excess)
        p.write_text(yaml.safe_dump(data), encoding="utf-8")
        try:
            load_config(config_dir)
        except ConfigError:
            return
        raise AssertionError(f"{key}={data[key]} hätte abgelehnt werden müssen")
    finally:
        p.write_text(original, encoding="utf-8")


def test_fixed_rules() -> None:
    assert hl.AVERAGING_DOWN_ALLOWED is False
    assert hl.LIVE_REQUIRES_MANUAL_UNLOCK is True
    assert hl.KILL_SWITCH_FORCES_PAPER is True
    assert {"DANGEROUS", "UNKNOWN", "WARNING"} <= hl.NEVER_AUTO_BUY
    assert hl.MAX_SECURITY_RISK_SCORE == 10


def test_hard_limits_are_read_only() -> None:
    import pytest

    with pytest.raises(TypeError):
        hl.ALL["MAX_POSITION_EUR"] = Decimal("1000")  # type: ignore[index]
