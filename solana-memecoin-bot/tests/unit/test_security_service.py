from __future__ import annotations

from sqlalchemy import select
from test_security_engine import gp, mint, rc

from memebot.app import AppContext
from memebot.database.models import SecurityReportRow, Token, TokenEvent
from memebot.market_data.http import ApiError
from memebot.market_data.models import GoPlusFlags, MintInfo, RugcheckReport
from memebot.security.service import SecurityService


class Src:
    def __init__(self, onchain: MintInfo | None, report: RugcheckReport | None, flags: GoPlusFlags | None,
                 fail: str | None = None) -> None:
        self.onchain, self.r, self.flags, self.fail = onchain, report, flags, fail

    async def get_mint_info(self, m: str) -> MintInfo | None:
        if self.fail == "onchain":
            raise ApiError("solana_rpc", "HTTP 429", 429)
        return self.onchain

    async def report(self, m: str) -> RugcheckReport | None:
        if self.fail == "rugcheck":
            raise ApiError("rugcheck", "HTTP 503", 503)
        return self.r

    async def token_security(self, m: str) -> GoPlusFlags | None:
        return self.flags


async def _seed(ctx: AppContext, **kw: object) -> None:
    from scanner_fakes import T0

    async with ctx.sessions() as s, s.begin():
        s.add(Token(mint="Mint1111", first_source="test", status="candidate", status_changed_at=T0,
                    first_seen_at=T0, **kw))


def svc(ctx: AppContext, src: Src) -> SecurityService:
    from scanner_fakes import Clock

    return SecurityService(ctx.config, ctx.sessions, rpc=src, rugcheck=src, goplus=src, clock=Clock())


async def test_check_persists_report_and_updates_token(ctx: AppContext) -> None:
    from scanner_fakes import T0

    await _seed(ctx, roundtrip_loss_pct=2.0, sellability_checked_at=T0, pair_created_at=T0.replace(hour=8))
    s = svc(ctx, Src(mint(), rc(), gp()))
    r = await s.check("Mint1111")
    assert r.classification == "SAFE"
    async with ctx.sessions() as ses:
        tok = await ses.get(Token, "Mint1111")
        assert tok is not None and (tok.security_class, tok.risk_score) == ("SAFE", 0)
        row = (await ses.execute(select(SecurityReportRow))).scalar_one()
        assert row.report["sources"] == {"onchain": "ok", "rugcheck": "ok", "goplus": "ok"}
        ev = (await ses.execute(select(TokenEvent).where(TokenEvent.kind == "security_change"))).scalar_one()
        assert ev.data["to"] == "SAFE"
    assert await s.due() == []      # gerade geprüft


async def test_unchecked_sellability_never_safe(ctx: AppContext) -> None:
    await _seed(ctx)
    r = await svc(ctx, Src(mint(), rc(), gp())).check("Mint1111")
    assert r.classification == "WARNING" and "verkaufbarkeit" in r.missing


async def test_source_failure_is_recorded_not_safe(ctx: AppContext) -> None:
    from scanner_fakes import T0

    await _seed(ctx, roundtrip_loss_pct=2.0, sellability_checked_at=T0)
    r = await svc(ctx, Src(mint(), rc(), gp(), fail="onchain")).check("Mint1111")
    assert r.classification == "UNKNOWN"
    async with ctx.sessions() as ses:
        row = (await ses.execute(select(SecurityReportRow))).scalar_one()
    assert "onchain" in row.report["source_errors"]


async def test_checked_but_no_route_is_not_sellable(ctx: AppContext) -> None:
    from scanner_fakes import T0

    await _seed(ctx, roundtrip_loss_pct=None, sellability_checked_at=T0)
    r = await svc(ctx, Src(mint(), rc(), gp())).check("Mint1111")
    assert "nicht_verkaufbar" in r.hard_flags
