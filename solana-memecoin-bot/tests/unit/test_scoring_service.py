from __future__ import annotations

from datetime import timedelta

from scanner_fakes import SOL, Clock, FakePairs, snap
from sqlalchemy import select

from memebot.app import AppContext
from memebot.database.models import RegimeHistory, Token, TokenScore
from memebot.scanner.service import Scanner
from memebot.scoring.service import ScoringService


async def test_scores_persisted_for_candidates_and_regime_recorded(ctx: AppContext) -> None:
    from scanner_fakes import FakePools, FakePrices, FakeQuotes

    clock, pairs = Clock(), FakePairs()
    sc = Scanner(ctx.config, ctx.sessions, pairs=pairs, pools=FakePools(), quotes=FakeQuotes(),
                 prices=FakePrices(), clock=clock)
    for i, m in enumerate(("A", "B")):
        pairs.data[m] = [snap(m, price_usd=0.001 * (1 + i))]
        await sc.register_discovered(m, "test")
    for _ in range(3):
        await sc.record_cycle()
        clock.advance(minutes=5)
    pairs.data[SOL] = [snap(SOL, quote_mint="EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v")]
    svc = ScoringService(ctx.config, ctx.sessions, pairs=pairs, clock=clock)
    scored = await svc.score_all()
    assert {s.mint for s in scored} == {"A", "B"}
    async with ctx.sessions() as s:
        statuses = {t.mint: t.status for t in (await s.execute(select(Token))).scalars()}
        rows = (await s.execute(select(TokenScore))).scalars().all()
        tok = await s.get(Token, "A")
    assert {r.mint for r in rows} == {m for m, st in statuses.items() if st == "candidate"}
    assert tok is not None and tok.last_data_quality is not None
    reg = await svc.update_regime(scored)
    assert reg in ("NEUTRAL", "RISK_OFF", "CRASH")     # 2 Tokens < min_sample -> nie RISK_ON
    async with ctx.sessions() as s:
        h = (await s.execute(select(RegimeHistory))).scalar_one()
    assert h.inputs["sol_h24_pct"] == 50.0 and h.inputs["breadth_n"] == 2
    _ = timedelta
