"""Gemeinsame Typen und Versionierung der Strategien."""

from __future__ import annotations

import hashlib
import json
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from typing import Protocol

from memebot.strategies.bars import Bar


@dataclass(frozen=True)
class Context:
    """Zusatzdaten zum Zeitpunkt der Bewertung (nur Vergangenheit)."""

    score: float | None = None
    data_quality: float | None = None
    flags: tuple[str, ...] = ()


@dataclass(frozen=True)
class Signal:
    strategy: str
    version: str
    expected_reward_pct: float
    atr_pct: float | None
    reason: dict[str, float | str | bool] = field(default_factory=dict)


class Strategy(Protocol):
    @property
    def name(self) -> str: ...

    @property
    def params(self) -> Mapping[str, float]: ...

    @property
    def version(self) -> str: ...

    def evaluate(self, bars: Sequence[Bar], ctx: Context) -> Signal | None: ...


def version_of(name: str, params: Mapping[str, float]) -> str:
    blob = json.dumps({"name": name, "params": dict(sorted(params.items()))}, sort_keys=True)
    return "v" + hashlib.sha256(blob.encode()).hexdigest()[:8]
