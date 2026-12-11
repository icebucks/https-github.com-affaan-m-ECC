"""Live-Recovery und Wallet-Abgleich.

- ``recover_live_orders``: Nach einem Neustart werden Live-Orders, die signiert oder gesendet aber
  nicht abgeschlossen waren, per Signatur auf der Chain nachgeschlagen. Unklare Fälle werden nie
  stillschweigend als fehlgeschlagen gebucht: sie gehen auf STUCK, erzeugen einen Vorfall und
  sperren Käufe, bis du die Wallet geprüft hast.
- ``Reconciler``: vergleicht die On-Chain-Bestände mit den offenen Live-Positionen.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Any, Protocol

import structlog
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from memebot.config import hard_limits as hl
from memebot.database import state
from memebot.database.engine import immediate_transaction
from memebot.database.models import Order, Position
from memebot.execution.orders import transition
from memebot.scanner.service import Clock, utc_now

log = structlog.get_logger(__name__)

TOLERANCE = 0.001          # 0,1 % Rundungs-/Gebührenspielraum


class StatusReader(Protocol):
    async def get_signature_statuses(self, signatures: list[str]) -> list[dict[str, Any] | None]: ...


class BalanceReader(Protocol):
    async def get_token_balances(self, owner: str) -> dict[str, int]: ...


async def _block(s: AsyncSession, reason: str) -> None:
    st = await state.get_state(s)
    if not st.buys_blocked:
        await state.set_buys_blocked(s, True, actor="system", reason=reason)


async def recover_live_orders(sessions: async_sessionmaker[AsyncSession], chain: StatusReader,
                              clock: Clock = utc_now) -> dict[str, int]:
    now = clock()
    async with sessions() as s:
        orders = (await s.execute(select(Order).where(
            Order.mode == "live", Order.state.in_(("SIGNED", "SUBMITTED"))))).scalars().all()
    if not orders:
        return {"failed": 0, "stuck": 0, "confirmed": 0}
    sigs = [o.signature for o in orders if o.signature]
    statuses = dict(zip(sigs, await chain.get_signature_statuses(sigs), strict=True)) if sigs else {}
    counts = {"failed": 0, "stuck": 0, "confirmed": 0}
    async with immediate_transaction(sessions) as s:
        for o in orders:
            order = await s.get(Order, o.id)
            assert order is not None
            st = statuses.get(order.signature or "")
            if order.state == "SIGNED":
                await transition(s, order, "SUBMITTED", now, reason="recovery")
            if st and st.get("err") is not None:
                await transition(s, order, "FAILED", now, reason="recovery", error=str(st["err"])[:200])
                counts["failed"] += 1
                continue
            if st and st.get("confirmationStatus") in ("confirmed", "finalized"):
                # Gelandet, aber nicht gebucht: Beträge müssen geprüft werden, nicht geraten.
                await transition(s, order, "CONFIRMED", now, reason="recovery")
                await state.record_incident(s, "critical", "recovery_live_unbooked",
                                            f"Order {order.id} bestätigt, aber nicht gebucht – bitte prüfen",
                                            signature=order.signature)
                await _block(s, f"Order {order.id} bestätigt, nicht gebucht")
                counts["confirmed"] += 1
                continue
            await transition(s, order, "EXPIRED", now, reason="recovery")
            await transition(s, order, "STUCK", now)
            await state.record_incident(s, "critical", "recovery_live_unklar",
                                        f"Order {order.id}: Status unbekannt – Wallet prüfen",
                                        signature=order.signature)
            await _block(s, f"Order {order.id} unklar")
            counts["stuck"] += 1
        await state.audit(s, "system", "recovery_live", **counts)
    return counts


@dataclass(frozen=True)
class Deviation:
    mint: str
    expected_raw: int
    actual_raw: int
    kind: str                  # fehlt | zu_wenig | zu_viel | unbekannt


def compare(expected: dict[str, int], actual: dict[str, int], ignore: frozenset[str]) -> list[Deviation]:
    out: list[Deviation] = []
    for mint, exp in expected.items():
        act = actual.get(mint, 0)
        if act == 0 and exp > 0:
            out.append(Deviation(mint, exp, act, "fehlt"))
        elif act < exp * (1 - TOLERANCE):
            out.append(Deviation(mint, exp, act, "zu_wenig"))
        elif act > exp * (1 + TOLERANCE):
            out.append(Deviation(mint, exp, act, "zu_viel"))
    for mint, act in actual.items():
        if mint not in expected and mint not in ignore and act > 0:
            out.append(Deviation(mint, 0, act, "unbekannt"))
    return out


class Reconciler:
    """Wallet-Abgleich (alle 60 s im Live-Betrieb). Meldet neue Abweichungen einmal."""

    def __init__(self, sessions: async_sessionmaker[AsyncSession], chain: BalanceReader, owner: str,
                 clock: Clock = utc_now) -> None:
        self.sessions, self.chain, self.owner, self.clock = sessions, chain, owner, clock
        self._seen: set[tuple[str, str]] = set()
        self.last: list[Deviation] = []
        self.last_at: datetime | None = None

    async def tick(self) -> list[Deviation]:
        actual = await self.chain.get_token_balances(self.owner)
        async with self.sessions() as s:
            pos = (await s.execute(select(Position).where(
                Position.mode == "live", Position.status == "open"))).scalars().all()
            known_dust = {p.mint for p in (await s.execute(select(Position).where(
                Position.mode == "live", Position.status != "open"))).scalars()}
        expected: dict[str, int] = {}
        for p in pos:
            expected[p.mint] = expected.get(p.mint, 0) + int(p.qty_remaining)
        # Reste geschlossener Positionen (Staub) sind bekannt; USDC/WSOL sind Kasse.
        devs = compare(expected, actual, frozenset({hl.USDC_MINT, "So11111111111111111111111111111111111111112"})
                       | frozenset(known_dust - set(expected)))
        new = [d for d in devs if (d.mint, d.kind) not in self._seen]
        if new:
            async with self.sessions() as s, s.begin():
                for d in new:
                    msg = f"{d.mint}: erwartet {d.expected_raw}, on-chain {d.actual_raw} ({d.kind})"
                    await state.record_incident(s, "warning", "wallet_abweichung", msg)
                if any(d.kind in ("fehlt", "zu_wenig") for d in new):
                    await _block(s, "Wallet-Abweichung")
            log.warning("wallet_abweichung", count=len(new))
        self._seen = {(d.mint, d.kind) for d in devs}
        self.last, self.last_at = devs, self.clock()
        return devs
