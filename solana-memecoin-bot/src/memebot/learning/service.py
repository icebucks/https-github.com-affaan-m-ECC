"""Lernsystem-Dienst: Gesundheit je Version, Kandidaten vorschlagen, Shadow prüfen, Freigabe/Rollback."""

from __future__ import annotations

import asyncio
import json
from collections import defaultdict
from collections.abc import Mapping
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from memebot.backtest.data import load
from memebot.backtest.report import metrics_json
from memebot.config.models import AppConfig
from memebot.database import state
from memebot.database.models import BacktestRun, Position, StrategyVersion, TradeAnalysis
from memebot.learning import candidates as cd
from memebot.learning.degradation import check
from memebot.scanner.filters import as_utc
from memebot.scanner.service import Clock, utc_now
from memebot.strategies.base import Strategy
from memebot.strategies.registry import DEFAULTS, active_strategies, register, set_status

CONFIRM = "VERSION AKTIVIEREN"


class LearningService:
    def __init__(self, config: AppConfig, sessions: async_sessionmaker[AsyncSession], clock: Clock = utc_now) -> None:
        self.cfg, self.sessions, self.clock = config, sessions, clock
        self.enabled: dict[str, bool] = {k: v.enabled for k, v in config.strategies.strategies.items()}
        self._lock = asyncio.Lock()

    # ------------------------------------------------------------------ Gesundheit
    async def health(self) -> list[dict[str, Any]]:
        async with self.sessions() as s:
            rows = (await s.execute(select(Position).where(Position.status.in_(("closed", "unsellable")))
                                    .order_by(Position.closed_at))).scalars().all()
            active = (await s.execute(select(StrategyVersion.name, StrategyVersion.version)
                                      .where(StrategyVersion.status == "active"))).all()
        by: dict[tuple[str, str], list[float]] = defaultdict(list)
        for name, version in active:                 # aktive Versionen auch ohne Trades zeigen
            by.setdefault((name, version), [])
        for p in rows:
            by[(p.strategy, p.strategy_version)].append(p.realized_pnl_eur)
        return [{"strategy": k[0], "version": k[1], **check(v).__dict__} for k, v in sorted(by.items())]

    async def error_summary(self) -> dict[str, Any]:
        async with self.sessions() as s:
            rows = (await s.execute(select(TradeAnalysis))).scalars().all()
        counts: dict[str, dict[str, Any]] = {}
        for r in rows:
            for c in r.categories:
                d = counts.setdefault(c, {"anzahl": 0, "summe_eur": 0.0})
                d["anzahl"] += 1
                d["summe_eur"] = round(d["summe_eur"] + r.pnl_eur, 2)
        return {"analysiert": len(rows), "kategorien": dict(sorted(counts.items(), key=lambda kv: kv[1]["summe_eur"]))}

    # ------------------------------------------------------------------ Kandidaten
    async def propose(self) -> dict[str, Any]:
        """Erzeugt höchstens einen Kandidaten je Strategie. Rechnet im Hintergrund-Thread."""
        if self._lock.locked():
            return {"status": "läuft bereits"}
        async with self._lock:
            series, regimes = await load(self.sessions)
            current = await active_strategies(self.sessions, self.enabled)
            out: dict[str, Any] = {"tokens": len(series), "ergebnisse": {}}
            for base in current:
                evals = await asyncio.to_thread(cd.evaluate, [base, *cd.variants(base)], series, regimes, self.cfg)
                if not evals:
                    out["ergebnisse"][base.name] = "keine Daten"
                    continue
                cur, others = evals[0], evals[1:]
                best = cd.pick(cur, others)
                info: dict[str, Any] = {"aktuell": metrics_json(cur.oos), "varianten": len(others),
                                        "gate_aktuell": list(cur.gate.reasons)}
                if best is None:
                    info["vorschlag"] = None
                    info["grund"] = "keine Variante besteht das Gate und schlägt die aktive Version OOS"
                else:
                    now = self.clock()
                    changed = {k: v for k, v in best.strategy.params.items() if base.params.get(k) != v}
                    notes = json.dumps({"oos": metrics_json(best.oos), "aenderung": changed}, ensure_ascii=False)
                    await register(self.sessions, [best.strategy], created_by="learning", status="shadow",
                                   parent=base.version, notes=notes, shadow_since=now)
                    info["vorschlag"] = {"version": best.strategy.version, "aenderung": changed,
                                         "oos": metrics_json(best.oos)}
                out["ergebnisse"][base.name] = info
                async with self.sessions() as s, s.begin():
                    s.add(BacktestRun(versions={"kind": "learning", base.name: base.version},
                                      params={"variants": len(others)},
                                      metrics={"current_oos": metrics_json(cur.oos),
                                               "best_oos": metrics_json(best.oos) if best else None},
                                      gate_passed=bool(best), gate_reasons=list(cur.gate.reasons)))
            return out

    async def shadow_status(self) -> list[dict[str, Any]]:
        async with self.sessions() as s:
            rows = (await s.execute(select(StrategyVersion).where(StrategyVersion.status == "shadow"))).scalars().all()
        if not rows:
            return []
        series, regimes = await load(self.sessions)
        current = {st.name: st for st in await active_strategies(self.sessions, self.enabled)}
        out = []
        for r in rows:
            cand = _from_row(r.name, r.params)
            base = current.get(r.name)
            if cand is None or base is None or r.shadow_since is None:
                continue
            res = await asyncio.to_thread(cd.shadow_compare, cand, base, series, regimes, self.cfg,
                                          as_utc(r.shadow_since))
            out.append({"version": r.version, "strategy": r.name, "parent": r.parent_version,
                        "since": as_utc(r.shadow_since).isoformat(), "notes": r.notes, **res})
        return out

    # ------------------------------------------------------------------ Freigabe / Rollback (nur Nutzer)
    async def approve(self, version: str, confirmation: str) -> dict[str, Any]:
        if confirmation != CONFIRM:
            raise PermissionError("Bestätigungstext stimmt nicht")
        ready = {x["version"]: x for x in await self.shadow_status()}
        if version not in ready or not ready[version]["ready"]:
            reasons = ready.get(version, {}).get("reasons", ["keine Shadow-Version"])
            raise PermissionError("Shadow-Prüfung nicht bestanden: " + "; ".join(reasons))
        return await self._activate(version, "learning_version_approved")

    async def rollback(self, version: str, confirmation: str) -> dict[str, Any]:
        if confirmation != CONFIRM:
            raise PermissionError("Bestätigungstext stimmt nicht")
        async with self.sessions() as s:
            q = select(StrategyVersion).where(StrategyVersion.version == version)
            row = (await s.execute(q)).scalar_one_or_none()
        if row is None or row.status not in ("retired", "draft", "backtested"):
            raise PermissionError("nur frühere (zurückgezogene) Versionen können reaktiviert werden")
        return await self._activate(version, "strategy_version_rollback")

    async def reject(self, version: str) -> None:
        async with self.sessions() as s:
            q = select(StrategyVersion).where(StrategyVersion.version == version)
            row = (await s.execute(q)).scalar_one_or_none()
        if row is None or row.status not in ("shadow", "candidate", "draft"):
            raise PermissionError("nur Shadow-/Kandidaten-Versionen können verworfen werden")
        await set_status(self.sessions, version, "rejected")
        async with self.sessions() as s, s.begin():
            await state.audit(s, "user", "learning_version_rejected", version=version)

    async def _activate(self, version: str, action: str) -> dict[str, Any]:
        async with self.sessions() as s, s.begin():
            row = (await s.execute(select(StrategyVersion).where(StrategyVersion.version == version))).scalar_one()
            if not cd.within_bounds(row.params):
                raise PermissionError("Parameter außerhalb der erlaubten Bandbreite")
            old = (await s.execute(select(StrategyVersion).where(
                StrategyVersion.name == row.name, StrategyVersion.status == "active"))).scalars().all()
            now = self.clock()
            for o in old:
                o.status, o.status_changed_at = "retired", now
            row.status, row.status_changed_at = "active", now
            await state.audit(s, "user", action, version=version, previous=[o.version for o in old])
            return {"activated": version, "retired": [o.version for o in old], "strategy": row.name}


def _from_row(name: str, params: Mapping[str, Any]) -> Strategy | None:
    from dataclasses import replace
    d = DEFAULTS.get(name)
    return None if d is None else replace(d, params=dict(params))
