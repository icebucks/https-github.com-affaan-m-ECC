"""Security-Dienst: Quellen parallel abfragen, bewerten, Bericht speichern."""

from __future__ import annotations

import asyncio
from collections.abc import Awaitable, Callable
from datetime import datetime, timedelta
from typing import Any, Protocol

from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from memebot.config import AppConfig
from memebot.database.models import SecurityReportRow, Token, TokenEvent
from memebot.market_data.http import ApiError
from memebot.market_data.models import GoPlusFlags, MintInfo, RugcheckReport
from memebot.monitoring.logging import get_logger
from memebot.scanner.filters import as_utc
from memebot.scanner.service import Clock, utc_now
from memebot.security.engine import SecurityInputs, SecurityReport, assess

log = get_logger("security")


class MintSource(Protocol):
    async def get_mint_info(self, mint: str) -> MintInfo | None: ...


class ReportSource(Protocol):
    async def report(self, mint: str) -> RugcheckReport | None: ...


class FlagSource(Protocol):
    async def token_security(self, mint: str) -> GoPlusFlags | None: ...


async def _safe[T](name: str, fn: Callable[[], Awaitable[T]], errors: dict[str, str]) -> T | None:
    """Ein Quellenfehler führt zu „fehlt“ (nie zu „sicher“) und wird protokolliert."""
    try:
        return await fn()
    except ApiError as e:
        errors[name] = str(e)
        log.warning("security_source_failed", source=name, error=str(e))
        return None


class SecurityService:
    def __init__(
        self, config: AppConfig, sessions: async_sessionmaker[AsyncSession], *,
        rpc: MintSource, rugcheck: ReportSource, goplus: FlagSource, clock: Clock = utc_now,
    ) -> None:
        self.cfg = config.risk.security
        self.max_roundtrip = float(config.risk.execution.max_roundtrip_loss_pct)
        self.sessions = sessions
        self.rpc, self.rugcheck, self.goplus = rpc, rugcheck, goplus
        self.clock = clock

    async def check(self, mint: str) -> SecurityReport:
        errors: dict[str, str] = {}
        onchain, rc, gp = await asyncio.gather(
            _safe("onchain", lambda: self.rpc.get_mint_info(mint), errors),
            _safe("rugcheck", lambda: self.rugcheck.report(mint), errors),
            _safe("goplus", lambda: self.goplus.token_security(mint), errors),
        )
        now = self.clock()
        async with self.sessions() as s:
            tok = await s.get(Token, mint)
        sellable: bool | None = None
        rt: float | None = None
        age: float | None = None
        collapsed = False
        if tok is not None:
            rt = tok.roundtrip_loss_pct
            if tok.sellability_checked_at is not None:
                sellable = rt is not None   # geprüft, aber kein Roundtrip -> keine Route
            collapsed = tok.collapsed_at is not None
            if tok.pair_created_at is not None:
                age = (now - as_utc(tok.pair_created_at)).total_seconds() / 60
        report = assess(
            SecurityInputs(
                mint=mint, onchain=onchain, rugcheck=rc, goplus=gp, roundtrip_loss_pct=rt,
                sellable=sellable, collapsed=collapsed, age_min=age,
                max_roundtrip_loss_pct=self.max_roundtrip,
            ),
            min_sources=self.cfg.min_independent_security_sources,
        )
        data: dict[str, Any] = report.to_json()
        if errors:
            data["source_errors"] = errors
        async with self.sessions() as s, s.begin():
            s.add(SecurityReportRow(
                mint=mint, ts=now, classification=report.classification, risk_score=report.risk_score,
                data_complete=report.data_complete, total_holders=report.total_holders,
                top10_pct=report.top10_pct, report=data,
            ))
            tok = await s.get(Token, mint)
            if tok is not None:
                old = tok.security_class
                tok.security_class, tok.risk_score, tok.security_checked_at = (
                    report.classification, report.risk_score, now,
                )
                if onchain is not None:
                    tok.decimals = onchain.decimals
                if old != report.classification:
                    s.add(TokenEvent(mint=mint, ts=now, kind="security_change", data={
                        "from": old, "to": report.classification, "risk_score": report.risk_score,
                        "hard_flags": report.hard_flags,
                    }))
        log.info("security_checked", mint=mint, cls=report.classification, risk=report.risk_score,
                 hard=report.hard_flags)
        return report

    async def due(self, extra_mints: list[str] | None = None) -> list[str]:
        """Kandidaten ohne aktuelle Prüfung plus zusätzliche Mints (z. B. offene Positionen)."""
        cutoff = self.clock() - timedelta(minutes=self.cfg.recheck_interval_min)
        async with self.sessions() as s:
            rows = (await s.execute(select(Token).where(
                Token.status == "candidate",
                or_(Token.security_checked_at.is_(None), Token.security_checked_at < cutoff),
            ))).scalars().all()
        mints = [t.mint for t in rows]
        for m in extra_mints or []:
            if m not in mints:
                mints.append(m)
        return mints

    async def latest(self, mint: str) -> tuple[datetime, SecurityReportRow] | None:
        async with self.sessions() as s:
            row = (await s.execute(
                select(SecurityReportRow).where(SecurityReportRow.mint == mint)
                .order_by(SecurityReportRow.id.desc()).limit(1)
            )).scalar_one_or_none()
        return (as_utc(row.ts), row) if row else None
