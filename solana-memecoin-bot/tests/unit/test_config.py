from __future__ import annotations

from pathlib import Path

import pytest
import yaml

from memebot.config import ConfigError, load_config


def _patch(config_dir: Path, file: str, dotted: str, value: object) -> None:
    p = config_dir / file
    data = yaml.safe_load(p.read_text(encoding="utf-8"))
    node = data
    keys = dotted.split(".")
    for k in keys[:-1]:
        node = node[k]
    node[keys[-1]] = value
    p.write_text(yaml.safe_dump(data), encoding="utf-8")


def test_real_config_is_valid(config_dir: Path) -> None:
    cfg = load_config(config_dir)
    assert cfg.trading.mode == "paper"
    assert cfg.risk.max_open_positions == 3
    assert sum(cfg.strategies.scoring.weights.values()) == 100
    assert len(cfg.config_hash) == 64


def test_hash_changes_with_content(config_dir: Path) -> None:
    h1 = load_config(config_dir).config_hash
    _patch(config_dir, "risk.yaml", "max_position_eur", 30)
    assert load_config(config_dir).config_hash != h1


@pytest.mark.parametrize(
    ("file", "key", "value"),
    [
        ("risk.yaml", "risk_per_trade_pct", 1.0),          # > 0,5 %
        ("risk.yaml", "max_risk_per_trade_eur", 3),        # > 2,50 €
        ("risk.yaml", "daily_loss_limit_pct", 3),          # > 2 %
        ("risk.yaml", "weekly_loss_limit_pct", 6),         # > 5 %
        ("risk.yaml", "max_open_positions", 5),            # > 3
        ("risk.yaml", "max_position_eur", 50),             # > 40 €
        ("risk.yaml", "max_total_invested_pct", 80),       # > 60 %
        ("risk.yaml", "max_per_coin_pct", 20),             # > 10 %
        ("risk.yaml", "min_reward_risk_ratio", 1.0),       # < 1,5
        ("risk.yaml", "security.max_risk_score", 25),      # > 10
        ("risk.yaml", "security.min_data_quality", 0.5),   # < 0,7
        ("risk.yaml", "security.min_independent_security_sources", 1),
        ("risk.yaml", "execution.max_slippage_bps", 1000),
    ],
)
def test_looser_than_hard_limits_is_rejected(config_dir: Path, file: str, key: str, value: object) -> None:
    _patch(config_dir, file, key, value)
    with pytest.raises(ConfigError):
        load_config(config_dir)


def test_stricter_values_are_accepted(config_dir: Path) -> None:
    _patch(config_dir, "risk.yaml", "max_open_positions", 2)
    _patch(config_dir, "risk.yaml", "max_position_eur", 20)
    assert load_config(config_dir).risk.max_position_eur == 20


def test_weights_must_sum_to_100(config_dir: Path) -> None:
    _patch(config_dir, "strategies.yaml", "scoring.weights.momentum", 30)
    with pytest.raises(ConfigError, match="Summe"):
        load_config(config_dir)


def test_unknown_key_is_rejected(config_dir: Path) -> None:
    _patch(config_dir, "risk.yaml", "allow_averaging_down", True)
    with pytest.raises(ConfigError):
        load_config(config_dir)


def test_capital_split_must_match(config_dir: Path) -> None:
    _patch(config_dir, "trading.yaml", "capital.trading_eur", 450)
    with pytest.raises(ConfigError, match="Kapitalaufteilung"):
        load_config(config_dir)


def test_missing_file(config_dir: Path) -> None:
    (config_dir / "risk.yaml").unlink()
    with pytest.raises(ConfigError, match="fehlt"):
        load_config(config_dir)


def test_profitability_gate_cannot_drop_oos_requirement(config_dir: Path) -> None:
    _patch(config_dir, "strategies.yaml", "profitability_gate.require_positive_oos_expectancy", False)
    with pytest.raises(ConfigError):
        load_config(config_dir)


def test_stop_loss_range(config_dir: Path) -> None:
    sl = load_config(config_dir).risk.stop_loss
    assert (sl.min_pct, sl.max_pct, sl.method) == (15, 20, "atr")


@pytest.mark.parametrize(
    ("key", "value"),
    [
        ("stop_loss.min_pct", 25),   # min > max
        ("stop_loss.max_pct", 40),   # > feste Grenze 30 %
        ("stop_loss.min_pct", 1),    # < feste Grenze 3 %
        ("stop_loss.method", "keiner"),
    ],
)
def test_invalid_stop_loss_is_rejected(config_dir: Path, key: str, value: object) -> None:
    _patch(config_dir, "risk.yaml", key, value)
    with pytest.raises(ConfigError):
        load_config(config_dir)
