"""Lädt und validiert die YAML-Konfiguration. Ungültige Konfiguration verhindert den Start."""

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any

import yaml
from pydantic import ValidationError

from memebot.config.models import AppConfig, RiskConfig, StrategiesConfig, TradingConfig

FILES = ("trading.yaml", "risk.yaml", "strategies.yaml")


class ConfigError(Exception):
    """Konfiguration fehlt oder ist ungültig."""


def _read(path: Path) -> tuple[dict[str, Any], bytes]:
    if not path.is_file():
        raise ConfigError(f"Konfigurationsdatei fehlt: {path}")
    raw = path.read_bytes()
    try:
        data = yaml.safe_load(raw) or {}
    except yaml.YAMLError as e:
        raise ConfigError(f"{path.name}: ungültiges YAML: {e}") from e
    if not isinstance(data, dict):
        raise ConfigError(f"{path.name}: oberste Ebene muss ein Objekt sein")
    return data, raw


def load_config(config_dir: Path) -> AppConfig:
    parts: dict[str, dict[str, Any]] = {}
    digest = hashlib.sha256()
    for name in FILES:
        data, raw = _read(config_dir / name)
        parts[name] = data
        digest.update(name.encode() + b"\0" + raw + b"\0")
    try:
        return AppConfig(
            trading=TradingConfig.model_validate(parts["trading.yaml"]),
            risk=RiskConfig.model_validate(parts["risk.yaml"]),
            strategies=StrategiesConfig.model_validate(parts["strategies.yaml"]),
            config_hash=digest.hexdigest(),
        )
    except ValidationError as e:
        lines = [f"  - {'.'.join(str(x) for x in err['loc'])}: {err['msg']}" for err in e.errors()]
        raise ConfigError("Ungültige Konfiguration:\n" + "\n".join(lines)) from e
