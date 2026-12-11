from __future__ import annotations

from decimal import Decimal

import pytest

from memebot.config import AppConfig
from memebot.config.models import Regime
from memebot.scoring.regime import (
    RegimeInputs,
    RegimeReading,
    RegimeTracker,
    classify,
    max_positions,
    size_factor,
)


@pytest.fixture
def cfg(ctx_config: AppConfig) -> Regime:
    return ctx_config.strategies.regime


@pytest.fixture
def ctx_config(config_dir):  # type: ignore[no-untyped-def]
    from memebot.config import load_config

    return load_config(config_dir)


def inp(**kw: object) -> RegimeInputs:
    base = dict(sol_h1_pct=0.5, sol_h24_pct=3.0, breadth=0.6, breadth_n=40, rug_rate=0.1, rug_n=40)
    base.update(kw)
    return RegimeInputs(**base)  # type: ignore[arg-type]


@pytest.mark.parametrize(("change", "regime"), [
    ({}, "RISK_ON"),
    ({"sol_h1_pct": -6.0}, "CRASH"),
    ({"sol_h24_pct": -16.0}, "CRASH"),
    ({"rug_rate": 0.6}, "CRASH"),
    ({"breadth": 0.1}, "CRASH"),
    ({"sol_h24_pct": -8.0}, "RISK_OFF"),
    ({"breadth": 0.25}, "RISK_OFF"),
    ({"rug_rate": 0.4}, "RISK_OFF"),
    ({"breadth": 0.45}, "NEUTRAL"),
    ({"breadth_n": 3}, "NEUTRAL"),            # zu wenige Daten -> nie RISK_ON
    ({"sol_h24_pct": None}, "NEUTRAL"),
    ({"sol_h1_pct": None, "sol_h24_pct": None, "breadth_n": 0, "breadth": None}, "RISK_OFF"),
])
def test_classify(cfg: Regime, change: dict[str, object], regime: str) -> None:
    assert classify(inp(**change), cfg).regime == regime


def test_hysteresis_down_immediate_up_confirmed(cfg: Regime) -> None:
    t = RegimeTracker(cfg, start="RISK_ON")
    assert t.update(RegimeReading("CRASH")) == "CRASH"
    assert t.update(RegimeReading("RISK_ON")) == "CRASH"          # erste Bestätigung
    assert t.update(RegimeReading("NEUTRAL")) == "NEUTRAL"        # zweite: niedrigste der beiden
    assert t.update(RegimeReading("RISK_ON")) == "NEUTRAL"
    assert t.update(RegimeReading("NEUTRAL")) == "NEUTRAL"        # Unterbrechung setzt zurück
    assert t.update(RegimeReading("RISK_ON")) == "NEUTRAL"
    assert t.update(RegimeReading("RISK_ON")) == "RISK_ON"


def test_effects(cfg: Regime) -> None:
    assert size_factor("RISK_ON", cfg) == 1
    assert size_factor("NEUTRAL", cfg) == Decimal("0.6")
    assert size_factor("RISK_OFF", cfg) == 0 and size_factor("CRASH", cfg) == 0
    assert [max_positions(r, cfg, 3) for r in ("RISK_ON", "NEUTRAL", "RISK_OFF", "CRASH")] == [3, 2, 0, 0]


def test_regime_config_order_validated(config_dir) -> None:  # type: ignore[no-untyped-def]
    from memebot.config import ConfigError, load_config

    p = config_dir / "strategies.yaml"
    p.write_text(p.read_text().replace("risk_on_breadth_min: 0.55", "risk_on_breadth_min: 0.2"))
    with pytest.raises(ConfigError):
        load_config(config_dir)
