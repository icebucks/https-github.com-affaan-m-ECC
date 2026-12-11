"""Registriert Strategie-Versionen in der Datenbank (Versionierung, Plan 7.6)."""

from __future__ import annotations

from collections.abc import Sequence

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from memebot.database.models import StrategyVersion
from memebot.strategies.base import Strategy


async def register(sessions: async_sessionmaker[AsyncSession], strategies: Sequence[Strategy],
                   created_by: str = "default") -> list[str]:
    """Legt fehlende Versionen an (idempotent). Bestehende Versionen werden nie verändert."""
    new = []
    async with sessions() as s, s.begin():
        for st in strategies:
            exists = (await s.execute(select(StrategyVersion.id).where(StrategyVersion.version == st.version))
                      ).scalar_one_or_none()
            if exists is None:
                s.add(StrategyVersion(name=st.name, version=st.version, params=dict(st.params), status="draft",
                                      created_by=created_by))
                new.append(st.version)
    return new


async def set_status(sessions: async_sessionmaker[AsyncSession], version: str, status: str) -> None:
    async with sessions() as s, s.begin():
        row = (await s.execute(select(StrategyVersion).where(StrategyVersion.version == version))).scalar_one()
        row.status = status
