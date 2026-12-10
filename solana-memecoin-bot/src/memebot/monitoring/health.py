"""Health- und Readiness-Prüfungen."""

from __future__ import annotations

from dataclasses import dataclass, field

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine


@dataclass
class HealthReport:
    checks: dict[str, str] = field(default_factory=dict)

    @property
    def ok(self) -> bool:
        return all(v == "ok" for v in self.checks.values())


async def check_database(engine: AsyncEngine) -> str:
    try:
        async with engine.connect() as conn:
            mode = (await conn.execute(text("PRAGMA journal_mode"))).scalar_one()
            integrity = (await conn.execute(text("PRAGMA quick_check"))).scalar_one()
            state_rows = (await conn.execute(text("SELECT COUNT(*) FROM system_state"))).scalar_one()
    except Exception as e:  # noqa: BLE001 – Health-Check meldet jeden Fehler als Status
        return f"error: {type(e).__name__}: {e}"
    if str(mode).lower() != "wal":
        return f"error: journal_mode={mode} (erwartet wal)"
    if integrity != "ok":
        return f"error: integrity {integrity}"
    if state_rows != 1:
        return f"error: system_state hat {state_rows} Zeilen"
    return "ok"
