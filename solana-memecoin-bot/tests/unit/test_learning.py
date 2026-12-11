from __future__ import annotations

from dataclasses import replace
from pathlib import Path

import pytest
from sqlalchemy import select

from memebot.app import AppContext
from memebot.backtest.metrics import GateResult, Metrics
from memebot.database.models import StrategyVersion
from memebot.learning import candidates as cd
from memebot.learning.degradation import check
from memebot.learning.service import CONFIRM, LearningService
from memebot.strategies.registry import active_strategies, register
from memebot.strategies.rules import Breakout, EarlyMomentum


def test_degradation_states() -> None:
    assert check([1.0] * 5).status == "zu_wenig_daten"
    assert check([1.0, -0.5] * 10).status == "ok"
    bad = check([0.2, -1.0] * 10)
    assert bad.status == "degradiert" and bad.recent_profit_factor is not None and bad.recent_profit_factor < 0.8
    assert check([0.5, -0.6] * 10).status == "warnung"
    drop = check([1.0] * 30 + [1.0, -0.2, -0.2] * 6 + [1.0, 1.0])
    assert drop.status == "warnung" and any("Trefferquote" in r for r in drop.reasons)


def test_variants_stay_within_bounds() -> None:
    base = EarlyMomentum()
    vs = cd.variants(base)
    assert vs and all(cd.within_bounds(v.params) for v in vs)
    assert all(sum(1 for k in base.params if v.params[k] != base.params[k]) == 1 for v in vs)
    edge = replace(base, params={**base.params, "min_score": 90})
    assert all(v.params["min_score"] <= 90 for v in cd.variants(edge))
    assert not cd.within_bounds({"min_score": 30})


def _m(exp: float) -> Metrics:
    return Metrics(60, 30, 0.5, 1.5, exp, exp * 5, exp * 60, 5.0, 10, -5, ("A", "B"), -5, 10)


def test_pick_requires_gate_and_improvement() -> None:
    s = EarlyMomentum()
    cur = cd.Evaluation(s, _m(0.10), GateResult(True, ()), 3)
    better = cd.Evaluation(s, _m(0.30), GateResult(True, ()), 3)
    better_fails_gate = cd.Evaluation(s, _m(0.50), GateResult(False, ("x",)), 3)
    marginal = cd.Evaluation(s, _m(0.12), GateResult(True, ()), 3)
    assert cd.pick(cur, [better_fails_gate, marginal, better]) is better
    assert cd.pick(cur, [marginal, better_fails_gate]) is None


async def test_active_defaults_and_approval_flow(ctx: AppContext, monkeypatch: pytest.MonkeyPatch) -> None:
    enabled = {"early_momentum": True, "breakout": True, "trend_following": False}
    act = await active_strategies(ctx.sessions, enabled)
    assert [s.name for s in act] == ["early_momentum", "breakout"]
    base = act[0]
    cand = replace(EarlyMomentum(), params={**base.params, "min_score": base.params["min_score"] + 10})
    await register(ctx.sessions, [cand], created_by="learning", status="shadow", parent=base.version)
    svc = LearningService(ctx.config, ctx.sessions)

    async def not_ready() -> list[dict[str, object]]:
        return [{"version": cand.version, "ready": False, "reasons": ["erst 3 von 20 Shadow-Trades"]}]

    async def ready() -> list[dict[str, object]]:
        return [{"version": cand.version, "ready": True, "reasons": []}]

    monkeypatch.setattr(svc, "shadow_status", not_ready)
    with pytest.raises(PermissionError, match="Bestätigungstext"):
        await svc.approve(cand.version, "ja")
    with pytest.raises(PermissionError, match="Shadow-Prüfung"):
        await svc.approve(cand.version, CONFIRM)
    monkeypatch.setattr(svc, "shadow_status", ready)
    res = await svc.approve(cand.version, CONFIRM)
    assert res["retired"] == [base.version]
    act2 = await active_strategies(ctx.sessions, enabled)
    assert act2[0].version == cand.version
    with pytest.raises(PermissionError):
        await svc.reject(cand.version)                     # aktive Version nicht verwerfbar
    # Rollback auf die frühere Version
    await svc.rollback(base.version, CONFIRM)
    assert (await active_strategies(ctx.sessions, enabled))[0].version == base.version
    async with ctx.sessions() as s:
        rows = {r.version: r.status for r in (await s.execute(select(StrategyVersion))).scalars()}
    assert rows[cand.version] == "retired" and rows[base.version] == "active"
    assert rows[Breakout().version] == "active"


async def test_out_of_bounds_version_cannot_be_activated(ctx: AppContext) -> None:
    bad = replace(EarlyMomentum(), params={**EarlyMomentum().params, "min_score": 10})
    await register(ctx.sessions, [bad], status="retired")
    with pytest.raises(PermissionError, match="Bandbreite"):
        await LearningService(ctx.config, ctx.sessions).rollback(bad.version, CONFIRM)


async def test_propose_without_data_is_honest(ctx: AppContext) -> None:
    out = await LearningService(ctx.config, ctx.sessions).propose()
    assert out["tokens"] == 0 and all(v == "keine Daten" for v in out["ergebnisse"].values())


def test_learning_never_writes_config() -> None:
    """AST-Prüfung: keine Zuweisung an Konfigurationsobjekte, kein model_copy/setattr im Lernsystem."""
    import ast

    src = Path(__file__).resolve().parents[2] / "src" / "memebot" / "learning"
    bad = []
    for f in src.glob("*.py"):
        for node in ast.walk(ast.parse(f.read_text(encoding="utf-8"))):
            if isinstance(node, (ast.Assign, ast.AugAssign, ast.AnnAssign)):
                targets = node.targets if isinstance(node, ast.Assign) else [node.target]
                for t in targets:
                    if not isinstance(t, (ast.Attribute, ast.Subscript)):
                        continue
                    # Zuweisung *in* ein Objekt: der Teil links vom letzten Punkt/Index darf keine Konfiguration sein
                    inner = t.value
                    names = {n.attr for n in ast.walk(inner) if isinstance(n, ast.Attribute)} | \
                            {n.id for n in ast.walk(inner) if isinstance(n, ast.Name)}
                    if names & {"cfg", "config", "risk", "trading", "strategies_config"}:
                        bad.append(f"{f.name}:{node.lineno}")
            if isinstance(node, ast.Call) and isinstance(node.func, (ast.Attribute, ast.Name)):
                fn = node.func.attr if isinstance(node.func, ast.Attribute) else node.func.id
                if fn in ("model_copy", "setattr", "object.__setattr__"):
                    bad.append(f"{f.name}:{node.lineno} {fn}")
    assert not bad, bad


async def test_health_lists_active_versions_without_trades(ctx: AppContext) -> None:
    from memebot.strategies.registry import active_strategies

    await active_strategies(ctx.sessions, {"early_momentum": True, "breakout": True, "trend_following": True})
    rows = await LearningService(ctx.config, ctx.sessions).health()
    assert {r["strategy"] for r in rows} == {"early_momentum", "breakout", "trend_following"}
    assert all(r["status"] == "zu_wenig_daten" for r in rows)
