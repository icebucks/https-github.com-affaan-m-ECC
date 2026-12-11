"""Marktregime-Detektor mit Hysterese (Plan 7.4, reine Logik)."""

from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal
from typing import Literal

from memebot.config.models import Regime as RegimeCfg

RegimeName = Literal["CRASH", "RISK_OFF", "NEUTRAL", "RISK_ON"]
ORDER: dict[RegimeName, int] = {"CRASH": 0, "RISK_OFF": 1, "NEUTRAL": 2, "RISK_ON": 3}
BY_LEVEL: dict[int, RegimeName] = {v: k for k, v in ORDER.items()}


@dataclass(frozen=True)
class RegimeInputs:
    sol_h1_pct: float | None
    sol_h24_pct: float | None
    breadth: float | None          # Anteil beobachteter Memecoins mit positiver 1-h-Rendite
    breadth_n: int
    rug_rate: float | None         # Anteil eingebrochener/DANGEROUS-Tokens (24 h)
    rug_n: int


@dataclass(frozen=True)
class RegimeReading:
    regime: RegimeName
    reasons: list[str] = field(default_factory=list)


def classify(i: RegimeInputs, c: RegimeCfg) -> RegimeReading:
    """Rohklassifizierung einer Messung (ohne Hysterese). Fehlende Daten machen vorsichtiger."""
    breadth = i.breadth if i.breadth_n >= c.min_sample else None
    rug = i.rug_rate if i.rug_n >= c.min_sample else None
    if i.sol_h1_pct is None and i.sol_h24_pct is None and breadth is None:
        return RegimeReading("RISK_OFF", ["keine Marktdaten – keine Käufe"])

    crash: list[str] = []
    if i.sol_h1_pct is not None and i.sol_h1_pct <= c.crash_sol_h1_pct:
        crash.append(f"SOL 1 h {i.sol_h1_pct:+.1f} %")
    if i.sol_h24_pct is not None and i.sol_h24_pct <= c.crash_sol_h24_pct:
        crash.append(f"SOL 24 h {i.sol_h24_pct:+.1f} %")
    if rug is not None and rug >= c.crash_rug_rate:
        crash.append(f"Rug-Rate {rug:.0%} (Scam-Welle)")
    if breadth is not None and breadth <= c.crash_breadth_max:
        crash.append(f"Breite {breadth:.0%}")
    if crash:
        return RegimeReading("CRASH", crash)

    off: list[str] = []
    if i.sol_h24_pct is not None and i.sol_h24_pct <= c.risk_off_sol_h24_pct:
        off.append(f"SOL 24 h {i.sol_h24_pct:+.1f} %")
    if breadth is not None and breadth < c.risk_off_breadth_max:
        off.append(f"Breite {breadth:.0%}")
    if rug is not None and rug >= c.risk_off_rug_rate:
        off.append(f"Rug-Rate {rug:.0%}")
    if off:
        return RegimeReading("RISK_OFF", off)

    if (i.sol_h24_pct is not None and i.sol_h24_pct >= c.risk_on_sol_h24_min_pct
            and breadth is not None and breadth >= c.risk_on_breadth_min
            and rug is not None and rug <= c.risk_on_rug_rate_max):
        why = f"SOL 24 h {i.sol_h24_pct:+.1f} %, Breite {breadth:.0%}, Rug-Rate {rug:.0%}"
        return RegimeReading("RISK_ON", [why])
    reasons = ["gemischte Lage"]
    if breadth is None or rug is None:
        reasons.append("zu wenige Tokens für Breite/Rug-Rate – höchstens NEUTRAL")
    return RegimeReading("NEUTRAL", reasons)


class RegimeTracker:
    """Wechsel nach unten sofort, nach oben erst nach ``confirmations_up`` Messungen in Folge."""

    def __init__(self, cfg: RegimeCfg, start: RegimeName = "NEUTRAL") -> None:
        self.cfg = cfg
        self.current: RegimeName = start
        self._up: list[int] = []

    def update(self, reading: RegimeReading) -> RegimeName:
        lvl, cur = ORDER[reading.regime], ORDER[self.current]
        if lvl < cur:
            self.current, self._up = reading.regime, []
        elif lvl > cur:
            self._up.append(lvl)
            if len(self._up) >= self.cfg.confirmations_up:
                self.current, self._up = BY_LEVEL[min(self._up)], []
        else:
            self._up = []
        return self.current


def size_factor(regime: RegimeName, cfg: RegimeCfg) -> Decimal:
    return {"RISK_ON": Decimal(1), "NEUTRAL": cfg.neutral_size_factor}.get(regime, Decimal(0))


def max_positions(regime: RegimeName, cfg: RegimeCfg, configured: int) -> int:
    if regime == "RISK_ON":
        return configured
    if regime == "NEUTRAL":
        return min(configured, cfg.neutral_max_positions)
    return 0
