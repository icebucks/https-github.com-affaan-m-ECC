"""Kandidatenversionen: kleines Raster um die aktive Version, Auswahl per Walk-Forward, Shadow-Prüfung."""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import datetime
from typing import Any

from memebot.backtest import metrics as mt
from memebot.backtest.engine import Result, Series, run
from memebot.config.models import AppConfig
from memebot.strategies.base import Strategy

# Bandbreiten, die das Lernsystem nie verlässt (nur Strategie-Parameter, keine Risiko-Limits).
BOUNDS: dict[str, tuple[float, float]] = {
    "min_score": (40, 90), "target_atr_mult": (1.0, 4.0), "min_buy_share": (0.5, 0.8), "vol_mult": (1.5, 4.0),
    "vol_growth": (1.1, 2.0), "max_extension_pct": (15, 50), "pullback_max_pct": (2, 8), "buffer_pct": (0.5, 3),
}
STEPS: dict[str, float] = {"min_score": 10, "target_atr_mult": 0.5, "min_buy_share": 0.05, "vol_mult": 0.5,
                           "vol_growth": 0.2, "max_extension_pct": 10, "pullback_max_pct": 1, "buffer_pct": 0.5}


def within_bounds(params: Mapping[str, float]) -> bool:
    return all(lo <= params[k] <= hi for k, (lo, hi) in BOUNDS.items() if k in params)


def variants(base: Strategy) -> list[Strategy]:
    """Je Parameter mit Schrittweite eine Stufe nach oben und unten – höchstens 2 × Parameterzahl Varianten."""
    out: list[Strategy] = []
    for k, step in STEPS.items():
        if k not in base.params:
            continue
        for d in (-step, step):
            p = {**base.params, k: round(base.params[k] + d, 4)}
            if within_bounds(p):
                out.append(replace(base, params=p))  # type: ignore[type-var]
    return out


@dataclass(frozen=True)
class Evaluation:
    strategy: Strategy
    oos: mt.Metrics
    gate: mt.GateResult
    folds: int


Runner = Callable[[list[Strategy], datetime | None, datetime | None], Result]


def _runner(series: Sequence[Series], regimes: Sequence[tuple[datetime, str]], cfg: AppConfig, seed: int) -> Runner:
    size = min(float(cfg.risk.max_position_eur), 20.0)

    def go(strats: list[Strategy], start: datetime | None, end: datetime | None) -> Result:
        return run(series, strats, exits=cfg.risk.exits, stop=cfg.risk.stop_loss, size_eur=size,
                   max_positions=cfg.risk.max_open_positions, regimes=regimes, seed=seed, start=start, end=end)
    return go


def evaluate(cands: Sequence[Strategy], series: Sequence[Series], regimes: Sequence[tuple[datetime, str]],
             cfg: AppConfig, *, seed: int = 7, n_folds: int = 3) -> list[Evaluation]:
    """Walk-Forward je Kandidat (einzeln, damit Strategien sich nicht gegenseitig Positionen wegnehmen)."""
    go = _runner(series, regimes, cfg, seed)
    times = sorted({b.ts for s in series for b in s.bars})
    if len(times) < 2:
        return []
    out = []
    for c in cands:
        def one(_v: str, a: datetime, b: datetime, c: Strategy = c) -> Result:
            return go([c], a, b)
        folds, oos = mt.walk_forward(one, ["x"], times[0], times[-1], n_folds=n_folds, min_is_trades=0)
        out.append(Evaluation(c, oos, mt.gate(oos, cfg.strategies.profitability_gate), len(folds)))
    return out


def pick(current: Evaluation, others: Sequence[Evaluation], min_gain_eur: float = 0.05) -> Evaluation | None:
    """Bester Kandidat, der das Gate besteht und die aktuelle Version OOS deutlich schlägt."""
    ok = [e for e in others if e.gate.passed and e.oos.expectancy_eur > current.oos.expectancy_eur + min_gain_eur]
    return max(ok, key=lambda e: e.oos.expectancy_eur, default=None)


def shadow_compare(candidate: Strategy, current: Strategy, series: Sequence[Series],
                   regimes: Sequence[tuple[datetime, str]], cfg: AppConfig, since: datetime, *,
                   min_trades: int = 20, seed: int = 7) -> dict[str, Any]:
    """Vergleich nur auf Daten ab ``since`` (bei der Auswahl unbekannt = echtes Out-of-Sample)."""
    go = _runner(series, regimes, cfg, seed)
    mc = mt.metrics(go([candidate], since, None).trades)
    mb = mt.metrics(go([current], since, None).trades)
    ready = mc.trades >= min_trades and mc.expectancy_eur > 0 and mc.expectancy_eur >= mb.expectancy_eur
    reasons = []
    if mc.trades < min_trades:
        reasons.append(f"erst {mc.trades} von {min_trades} Shadow-Trades")
    if mc.expectancy_eur <= 0:
        reasons.append(f"Shadow-Erwartung {mc.expectancy_eur:.3f} € ≤ 0")
    if mc.expectancy_eur < mb.expectancy_eur:
        reasons.append("schlechter als die aktive Version")
    return {"ready": ready, "reasons": reasons, "candidate": {"trades": mc.trades, "expectancy_eur": mc.expectancy_eur,
            "profit_factor": mc.profit_factor}, "current": {"trades": mb.trades, "expectancy_eur": mb.expectancy_eur,
            "profit_factor": mb.profit_factor}}
