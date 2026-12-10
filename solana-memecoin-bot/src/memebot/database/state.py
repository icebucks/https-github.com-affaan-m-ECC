"""Zugriff auf den globalen Betriebszustand, Audit-Log und Incidents.

Regeln (durch Tests abgesichert):
- Der Notfall-Stopp setzt den Modus auf Paper, blockiert Käufe und deaktiviert den Handel.
- Nach einem Notfall bleibt ``live_unlock_required`` gesetzt. Das Quittieren des Notfalls hebt
  diese Sperre NICHT auf – Live erfordert immer eine separate, ausdrückliche Freigabe.
- Jede Zustandsänderung wird im (unveränderlichen) Audit-Log festgehalten.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from memebot.config import hard_limits as hl
from memebot.database.models import AuditLog, Incident, SystemState, utcnow


@dataclass(frozen=True)
class StateView:
    mode: str
    trading_enabled: bool
    buys_blocked: bool
    kill_switch: bool
    kill_reason: str | None
    live_unlock_required: bool
    session_end_at: datetime | None

    @property
    def can_open_positions(self) -> bool:
        return self.trading_enabled and not self.buys_blocked and not self.kill_switch


async def _row(session: AsyncSession, *, lock: bool = False) -> SystemState:
    stmt = select(SystemState).where(SystemState.id == 1)
    if lock:
        stmt = stmt.with_for_update()  # wirkt auf PostgreSQL; SQLite serialisiert Schreiber ohnehin
    row = (await session.execute(stmt)).scalar_one()
    return row


def _view(row: SystemState) -> StateView:
    return StateView(
        mode=row.mode,
        trading_enabled=row.trading_enabled,
        buys_blocked=row.buys_blocked,
        kill_switch=row.kill_switch,
        kill_reason=row.kill_reason,
        live_unlock_required=row.live_unlock_required,
        session_end_at=row.session_end_at,
    )


async def get_state(session: AsyncSession) -> StateView:
    return _view(await _row(session))


async def audit(session: AsyncSession, actor: str, action: str, **details: Any) -> None:
    session.add(AuditLog(ts=utcnow(), actor=actor, action=action, details=details))


async def record_incident(
    session: AsyncSession, severity: str, kind: str, message: str, **data: Any
) -> None:
    session.add(Incident(ts=utcnow(), severity=severity, kind=kind, message=message, data=data))


async def set_trading_enabled(session: AsyncSession, enabled: bool, actor: str) -> StateView:
    row = await _row(session, lock=True)
    if enabled and row.kill_switch:
        raise PermissionError("Notfall-Stopp aktiv: Handel kann erst nach Quittierung aktiviert werden")
    row.trading_enabled = enabled
    await audit(session, actor, "trading_enabled" if enabled else "trading_disabled")
    return _view(row)


async def set_buys_blocked(session: AsyncSession, blocked: bool, actor: str, reason: str = "") -> StateView:
    row = await _row(session, lock=True)
    if not blocked and row.kill_switch:
        raise PermissionError("Notfall-Stopp aktiv: Käufe bleiben blockiert")
    row.buys_blocked = blocked
    await audit(session, actor, "buys_blocked" if blocked else "buys_unblocked", reason=reason)
    return _view(row)


async def trigger_kill_switch(session: AsyncSession, reason: str, actor: str) -> StateView:
    """Notfall-Stopp: keine neuen Orders, Paper-Modus, Live gesperrt. Verkauft NICHTS automatisch."""
    row = await _row(session, lock=True)
    row.kill_switch = True
    row.kill_reason = reason
    row.trading_enabled = False
    row.buys_blocked = True
    if hl.KILL_SWITCH_FORCES_PAPER:
        row.mode = "paper"
    row.live_unlock_required = True
    await audit(session, actor, "kill_switch_triggered", reason=reason)
    await record_incident(session, "critical", "kill_switch", reason)
    return _view(row)


async def acknowledge_kill_switch(session: AsyncSession, actor: str, confirmation: str) -> StateView:
    """Quittiert den Notfall (nur durch den Nutzer). Live bleibt weiterhin gesperrt."""
    if actor != "user":
        raise PermissionError("Nur der Nutzer kann einen Notfall-Stopp quittieren")
    if confirmation != "NOTFALL QUITTIEREN":
        raise PermissionError("Bestätigungstext stimmt nicht")
    row = await _row(session, lock=True)
    row.kill_switch = False
    row.live_unlock_required = True  # bewusst: Live erfordert separate Freigabe
    await audit(session, actor, "kill_switch_acknowledged", previous_reason=row.kill_reason)
    row.kill_reason = None
    return _view(row)


async def prepare_session_start(session: AsyncSession) -> StateView:
    """Beim App-Start: Handel bleibt aus, bis die Recovery abgeschlossen ist.

    Ein vorheriger Live-Modus wird nie automatisch fortgesetzt, solange eine Freigabe nötig ist.
    """
    row = await _row(session, lock=True)
    row.trading_enabled = False
    if row.mode == "live" and (row.live_unlock_required or row.kill_switch):
        row.mode = "paper"
    await audit(session, "system", "session_start", mode=row.mode, kill_switch=row.kill_switch)
    return _view(row)
