"""Strategie-Versionen in der Datenbank (Versionierung, Plan 7.6) und aktive Parameter."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import replace
from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from memebot.database.models import StrategyVersion
from memebot.strategies.base import Strategy
from memebot.strategies.rules import Breakout, EarlyMomentum, TrendFollowing

DEFAULTS: dict[str, EarlyMomentum | Breakout | TrendFollowing] = {
    s.name: s for s in (EarlyMomentum(), Breakout(), TrendFollowing())}


async def register(sessions: async_sessionmaker[AsyncSession], strategies: Sequence[Strategy],
                   created_by: str = "default", status: str = "draft", parent: str | None = None,
                   notes: str | None = None, shadow_since: datetime | None = None) -> list[str]:
    """Legt fehlende Versionen an (idempotent). Bestehende Versionen werden nie verändert."""
    new = []
    async with sessions() as s, s.begin():
        for st in strategies:
            exists = (await s.execute(select(StrategyVersion.id).where(StrategyVersion.version == st.version))
                      ).scalar_one_or_none()
            if exists is None:
                s.add(StrategyVersion(name=st.name, version=st.version, params=dict(st.params), status=status,
                                      created_by=created_by, parent_version=parent, notes=notes,
                                      shadow_since=shadow_since, status_changed_at=datetime.now(UTC)))
                new.append(st.version)
    return new


async def set_status(sessions: async_sessionmaker[AsyncSession], version: str, status: str) -> None:
    async with sessions() as s, s.begin():
        row = (await s.execute(select(StrategyVersion).where(StrategyVersion.version == version))).scalar_one()
        row.status, row.status_changed_at = status, datetime.now(UTC)


async def active_strategies(sessions: async_sessionmaker[AsyncSession],
                            enabled: Mapping[str, bool]) -> list[Strategy]:
    """Aktive Version je eingeschalteter Strategie; ohne aktive Version gilt die Standardversion (und wird aktiv)."""
    out: list[Strategy] = []
    for name, default in DEFAULTS.items():
        if not enabled.get(name, False):
            continue
        async with sessions() as s:
            row = (await s.execute(select(StrategyVersion).where(
                StrategyVersion.name == name, StrategyVersion.status == "active"))).scalars().first()
        if row is None:
            await register(sessions, [default])
            await set_status(sessions, default.version, "active")
            out.append(default)
        else:
            out.append(replace(default, params=dict(row.params)))
    return out
