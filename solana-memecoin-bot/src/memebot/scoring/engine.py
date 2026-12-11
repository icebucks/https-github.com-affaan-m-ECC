"""Gewichtetes Scoring 0–100 mit Datenqualität und Erklärung (reine Funktionen).

Normalisierung: Perzentil im rollierenden Universum der zuletzt beobachteten Tokens, sobald für
eine Kennzahl mindestens ``MIN_UNIVERSE`` Werte vorliegen. Davor gelten feste Referenzbänder
(linear zwischen „schwach“ und „stark“). Die Erklärung nennt immer, welche Methode benutzt wurde.

Fehlende Kriterien: Teilscore 0, das Gewicht zählt als fehlend. Datenqualität = Summe der
vorhandenen Gewichte / 100.
"""

from __future__ import annotations

from bisect import bisect_left, bisect_right
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field

from memebot.scoring.features import Features

MIN_UNIVERSE = 20

# Kennzahl -> (Richtung, schwach, stark). Richtung +1: höher ist besser, -1: niedriger ist besser.
METRICS: dict[str, dict[str, tuple[int, float, float]]] = {
    "momentum": {"chg_m5": (1, -5, 15), "chg_h1": (1, -10, 50), "konsistenz": (1, 0.3, 0.9)},
    "volume": {"beschleunigung": (1, 0.5, 3.0), "umschlag_h1": (1, 0.1, 3.0)},
    "liquidity": {
        "liquiditaet_usd": (1, 20_000, 300_000), "trend_1h_pct": (1, -20, 30),
        "roundtrip_verlust_pct": (-1, 1, 8),
    },
    "buy_sell_ratio": {"kaufanteil_h1": (1, 0.45, 0.70), "kaufanteil_m5": (1, 0.45, 0.75)},
    "holder_growth": {"wachstum_pct_pro_h": (1, 0, 30), "holder": (1, 100, 3000)},
    "wallet_analysis": {"smart_money": (1, 0, 3)},   # Σ Score/100 smarter Netto-Käufer (60 min)
    "market_structure": {
        "hoehere_hochs_tiefs": (1, 0, 2), "abstand_zum_hoch_pct": (-1, 0, 30),
        "volatilitaet_pct": (-1, 1, 15),
    },
    "social": {},
}

UNITS = {"chg_m5": " %", "chg_h1": " %", "trend_1h_pct": " %", "roundtrip_verlust_pct": " %",
         "abstand_zum_hoch_pct": " %", "volatilitaet_pct": " %", "wachstum_pct_pro_h": " %/h",
         "liquiditaet_usd": " $"}


def category(score: float) -> str:
    if score >= 90:
        return "sehr stark"
    if score >= 80:
        return "stark"
    if score >= 70:
        return "beobachten"
    if score >= 50:
        return "schwach"
    return "ignorieren"


@dataclass(frozen=True)
class ScoreResult:
    score: float
    data_quality: float
    category: str
    subscores: dict[str, float | None]
    explanation: dict[str, list[str]]
    flags: list[str] = field(default_factory=list)
    missing: list[str] = field(default_factory=list)

    def to_json(self) -> dict[str, object]:
        return {
            "score": round(self.score, 1), "data_quality": round(self.data_quality, 2),
            "category": self.category, "subscores": self.subscores, "explanation": self.explanation,
            "flags": self.flags, "missing": self.missing,
        }


def _band(value: float, direction: int, lo: float, hi: float) -> float:
    x = (value - lo) / (hi - lo)
    x = max(0.0, min(1.0, x))
    return 100 * (x if direction > 0 else 1 - x)


def _percentile(value: float, sorted_universe: Sequence[float], direction: int) -> float:
    n = len(sorted_universe)
    # Mittelrang bei Gleichständen
    rank = (bisect_left(sorted_universe, value) + bisect_right(sorted_universe, value)) / 2
    p = 100 * rank / n
    return p if direction > 0 else 100 - p


class Universe:
    """Sortierte Rohwerte je (Kriterium, Kennzahl) aller beobachteten Tokens."""

    def __init__(self, features: Sequence[Features]) -> None:
        self.values: dict[tuple[str, str], list[float]] = {}
        for f in features:
            for crit, metrics in f.values.items():
                for k, v in metrics.items():
                    self.values.setdefault((crit, k), []).append(v)
        for lst in self.values.values():
            lst.sort()

    def get(self, crit: str, metric: str) -> list[float]:
        return self.values.get((crit, metric), [])


def score(features: Features, weights: Mapping[str, int], universe: Universe | None = None) -> ScoreResult:
    subs: dict[str, float | None] = {}
    expl: dict[str, list[str]] = {}
    missing: list[str] = []
    flags = list(features.flags)
    total = 0.0
    present_weight = 0
    for crit, w in weights.items():
        raw = features.values.get(crit)
        specs = METRICS.get(crit, {})
        if not raw or not specs:
            subs[crit] = None
            missing.append(crit)
            expl[crit] = ["keine Daten – zählt als fehlend (0 Punkte)"]
            continue
        parts: list[float] = []
        lines: list[str] = []
        for metric, value in raw.items():
            if metric not in specs:
                continue
            direction, lo, hi = specs[metric]
            uni = universe.get(crit, metric) if universe else []
            unit = UNITS.get(metric, "")
            if len(uni) >= MIN_UNIVERSE:
                s = _percentile(value, uni, direction)
                lines.append(f"{metric} = {value:,.2f}{unit} (Perzentil {s:.0f} von {len(uni)} Tokens)")
            else:
                s = _band(value, direction, lo, hi)
                lines.append(f"{metric} = {value:,.2f}{unit} (Referenzband {lo:g}–{hi:g}: {s:.0f}/100)")
            parts.append(s)
        if not parts:
            subs[crit] = None
            missing.append(crit)
            continue
        sub = sum(parts) / len(parts)
        if crit == "volume" and "grosse_einzeltrades" in flags:
            sub /= 2
            lines.append("halbiert: Volumen stammt aus wenigen großen Trades (Manipulationsverdacht)")
        subs[crit] = round(sub, 1)
        expl[crit] = lines
        total += w * sub / 100
        present_weight += w
    return ScoreResult(
        score=round(total, 2), data_quality=present_weight / 100, category=category(total),
        subscores=subs, explanation=expl, flags=flags, missing=missing,
    )
