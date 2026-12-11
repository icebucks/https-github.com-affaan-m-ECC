"""``python -m memebot backtest``: Backtest + Walk-Forward + Gate über die eigene Aufzeichnung."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import replace
from datetime import datetime
from pathlib import Path
from typing import Any

from memebot.app import AppContext
from memebot.backtest import metrics as mt
from memebot.backtest import report
from memebot.backtest.data import load
from memebot.backtest.engine import Result, run
from memebot.database.models import BacktestRun
from memebot.strategies.base import Strategy
from memebot.strategies.registry import register
from memebot.strategies.rules import Breakout, EarlyMomentum, TrendFollowing


def variants(enabled: Mapping[str, bool]) -> dict[str, list[Strategy]]:
    """Kleines, festes Parameterraster (keine Optimierung über hunderte Varianten -> weniger Overfitting)."""
    base = [s for s in (EarlyMomentum(), Breakout(), TrendFollowing()) if enabled.get(s.name, False)]
    out: dict[str, list[Strategy]] = {"standard": list(base)}
    for label, delta in (("streng", 10.0), ("locker", -10.0)):
        out[label] = [replace(s, params={**s.params, "min_score": s.params["min_score"] + delta}) for s in base]
    return out


async def run_backtest(ctx: AppContext, out_dir: Path, seed: int = 7, folds: int = 3) -> dict[str, Any]:
    cfg = ctx.config
    series, regimes = await load(ctx.sessions)
    enabled: dict[str, bool] = {k: v.enabled for k, v in cfg.strategies.strategies.items()}
    vs = variants(enabled)
    for strats in vs.values():
        await register(ctx.sessions, strats)
    size = min(float(cfg.risk.max_position_eur), 20.0)

    def go(v: str, start: datetime | None = None, end: datetime | None = None) -> Result:
        return run(series, vs[v], exits=cfg.risk.exits, stop=cfg.risk.stop_loss, size_eur=size,
                   max_positions=cfg.risk.max_open_positions, regimes=regimes, seed=seed, start=start, end=end)

    full = go("standard")
    full_m = mt.metrics(full.trades)
    info: dict[str, object] = {"tokens": len(series), "kerzen": sum(len(s.bars) for s in series),
                               "von": full.start, "bis": full.end, "seed": seed,
                               "positionsgroesse_eur": size, "fehlgeschlagene_kaeufe": full.failed_buys}
    fold_list: list[mt.Fold] = []
    oos = mt.metrics([])
    if full.start and full.end:
        fold_list, oos = mt.walk_forward(go, list(vs), full.start, full.end, n_folds=folds)
    g = mt.gate(oos, cfg.strategies.profitability_gate)
    versions = {s.name: s.version for s in vs["standard"]}
    text = report.render("Backtest", info, full_m, fold_list, oos, g, versions)
    path = report.write(out_dir, text)
    async with ctx.sessions() as s, s.begin():
        s.add(BacktestRun(versions=versions, data_from=full.start, data_to=full.end, params=dict(full.params),
                          metrics={"full": report.metrics_json(full_m), "oos": report.metrics_json(oos)},
                          gate_passed=g.passed, gate_reasons=list(g.reasons), report_path=str(path)))
    return {"report": str(path), "tokens": len(series), "trades": full_m.trades, "oos_trades": oos.trades,
            "gate_passed": g.passed, "gate_reasons": list(g.reasons)}
