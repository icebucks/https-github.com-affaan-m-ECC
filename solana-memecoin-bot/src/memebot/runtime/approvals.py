"""Freigabe-Queue für WARNING-Signale (Plan K6). Ohne Freigabe verfällt das Signal."""

from __future__ import annotations

from datetime import datetime, timedelta
from decimal import Decimal
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from memebot.config import hard_limits as hl
from memebot.database import state
from memebot.database.models import ApprovalRequest, Token
from memebot.scanner.filters import as_utc
from memebot.trading.engine import EntrySignal


def _signal_json(sig: EntrySignal) -> dict[str, Any]:
    return {"mint": sig.mint, "strategy": sig.strategy, "strategy_version": sig.strategy_version,
            "expected_reward_pct": str(sig.expected_reward_pct),
            "atr_pct": None if sig.atr_pct is None else str(sig.atr_pct), "reason": sig.reason}


def signal_from_json(d: dict[str, Any]) -> EntrySignal:
    return EntrySignal(d["mint"], d["strategy"], d["strategy_version"], Decimal(d["expected_reward_pct"]),
                       None if d["atr_pct"] is None else Decimal(d["atr_pct"]), d.get("reason", {}))


class Approvals:
    def __init__(self, sessions: async_sessionmaker[AsyncSession]) -> None:
        self.sessions = sessions

    async def request(self, sig: EntrySignal, tok: Token, now: datetime) -> ApprovalRequest | None:
        """Legt eine Anfrage an; pro Token höchstens eine offene."""
        async with self.sessions() as s, s.begin():
            open_ = (await s.execute(select(ApprovalRequest.id).where(
                ApprovalRequest.mint == sig.mint, ApprovalRequest.status.in_(("pending", "approved"))))).first()
            if open_ is not None:
                return None
            req = ApprovalRequest(created_at=now, expires_at=now + timedelta(minutes=hl.MANUAL_APPROVAL_TTL_MIN),
                                  mint=sig.mint, symbol=tok.symbol, strategy=sig.strategy,
                                  strategy_version=sig.strategy_version, signal=_signal_json(sig),
                                  security_class=tok.security_class or "UNKNOWN",
                                  risk_score=tok.risk_score if tok.risk_score is not None else 100, status="pending")
            s.add(req)
            await s.flush()
            await state.audit(s, "system", "approval_requested", id=req.id, mint=sig.mint, strategy=sig.strategy)
            s.expunge(req)
            return req

    async def expire(self, now: datetime) -> int:
        async with self.sessions() as s, s.begin():
            rows = (await s.execute(select(ApprovalRequest).where(
                ApprovalRequest.status == "pending", ApprovalRequest.expires_at <= now))).scalars().all()
            for r in rows:
                r.status, r.decided_at = "expired", now
            return len(rows)

    async def decide(self, req_id: int, approve: bool, actor: str, now: datetime) -> ApprovalRequest:
        """Nur offene, nicht abgelaufene Anfragen. Wirft ``ValueError`` sonst."""
        async with self.sessions() as s, s.begin():
            r = await s.get(ApprovalRequest, req_id)
            if r is None:
                raise ValueError("Freigabe-Anfrage nicht gefunden")
            if r.status != "pending":
                raise ValueError(f"Anfrage ist bereits {r.status}")
            if as_utc(r.expires_at) <= now:
                r.status, r.decided_at = "expired", now
                raise ValueError("Anfrage ist abgelaufen")
            r.status, r.decided_at, r.decided_by = ("approved" if approve else "rejected"), now, actor
            await state.audit(s, actor, "approval_" + r.status, id=r.id, mint=r.mint)
            await s.flush()
            s.expunge(r)
            return r

    async def mark(self, req_id: int, status: str, position_id: int | None = None, note: str | None = None) -> None:
        async with self.sessions() as s, s.begin():
            r = await s.get(ApprovalRequest, req_id)
            if r is not None:
                r.status, r.position_id, r.note = status, position_id, note

    async def pending(self) -> list[ApprovalRequest]:
        async with self.sessions() as s:
            return list((await s.execute(select(ApprovalRequest).where(ApprovalRequest.status == "pending")
                                         .order_by(ApprovalRequest.created_at))).scalars())
