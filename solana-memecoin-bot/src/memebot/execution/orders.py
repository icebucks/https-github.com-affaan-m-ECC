"""Order-Zustandsmaschine (Plan 7.6) mit erlaubten Übergängen und Ereignisprotokoll.

    CREATED → RISK_APPROVED → QUOTED → VALIDATED → SIGNED → SUBMITTED → CONFIRMED → RECONCILED
                     ↘ REJECTED            ↘ FAILED / EXPIRED / STUCK

Paper-Orders überspringen SIGNED/SUBMITTED nicht stillschweigend: sie gehen VALIDATED → CONFIRMED
(es gibt nichts zu signieren). Jeder Übergang wird in ``order_events`` festgehalten.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from memebot.database.models import Order, OrderEvent

TERMINAL = frozenset({"RECONCILED", "REJECTED", "FAILED", "EXPIRED", "STUCK"})
TRANSITIONS: dict[str, frozenset[str]] = {
    "CREATED": frozenset({"RISK_APPROVED", "REJECTED"}),
    "RISK_APPROVED": frozenset({"QUOTED", "REJECTED", "FAILED"}),
    "QUOTED": frozenset({"VALIDATED", "REJECTED", "FAILED", "QUOTED"}),
    "VALIDATED": frozenset({"SIGNED", "CONFIRMED", "FAILED", "REJECTED"}),   # CONFIRMED nur im Paper-Modus
    "SIGNED": frozenset({"SUBMITTED", "FAILED"}),
    "SUBMITTED": frozenset({"CONFIRMED", "FAILED", "EXPIRED", "SUBMITTED"}),
    "CONFIRMED": frozenset({"RECONCILED"}),
    "EXPIRED": frozenset({"STUCK"}),
    "FAILED": frozenset(),
    "REJECTED": frozenset(),
    "RECONCILED": frozenset(),
    "STUCK": frozenset(),
}


class InvalidTransition(RuntimeError):
    pass


def can_transition(src: str, dst: str, mode: str) -> bool:
    if dst not in TRANSITIONS.get(src, frozenset()):
        return False
    return not (src == "VALIDATED" and dst == "CONFIRMED" and mode != "paper")


async def transition(s: AsyncSession, order: Order, dst: str, now: datetime, **detail: Any) -> None:
    if not can_transition(order.state, dst, order.mode):
        raise InvalidTransition(f"Order {order.id}: {order.state} → {dst} nicht erlaubt")
    s.add(OrderEvent(order_id=order.id, ts=now, from_state=order.state, to_state=dst, detail=detail))
    order.state = dst
    order.updated_at = now


async def create_order(
    s: AsyncSession, *, key: str, position_id: int, mint: str, side: str, stage: str, mode: str,
    amount_in_raw: int, now: datetime,
) -> Order | None:
    """Legt eine Order an. Existiert der Idempotenzschlüssel bereits, wird ``None`` zurückgegeben."""
    if (await s.execute(select(Order.id).where(Order.idempotency_key == key))).scalar_one_or_none() is not None:
        return None
    o = Order(idempotency_key=key, position_id=position_id, mint=mint, side=side, stage=stage, mode=mode,
              state="CREATED", created_at=now, updated_at=now, amount_in_raw=amount_in_raw, fee_eur=0.0,
              tx_attempts=0, quote={})
    s.add(o)
    await s.flush()
    s.add(OrderEvent(order_id=o.id, ts=now, from_state=None, to_state="CREATED", detail={"key": key}))
    return o
