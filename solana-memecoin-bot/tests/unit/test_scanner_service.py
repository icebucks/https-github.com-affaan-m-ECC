"""Scanner-Lebenszyklus mit Fake-Quellen und gesteuerter Uhr (keine Netzwerkzugriffe)."""

from __future__ import annotations

from datetime import timedelta
from typing import Any

from scanner_fakes import SOL, T0, Clock, FakePairs, FakePools, FakePrices, FakeQuotes, quiet, snap
from sqlalchemy import func, select

from memebot.app import AppContext
from memebot.config import AppConfig
from memebot.database.models import MarketSnapshot, Pool, RecorderCycle, Token, TokenEvent
from memebot.market_data.pumpportal import parse_event
from memebot.scanner.service import Scanner, recorder_gaps


def make(ctx: AppContext, *, quotes: FakeQuotes | None = None, config: AppConfig | None = None,
         **scanner_cfg: Any) -> tuple[Scanner, Clock, FakePairs, FakePools, FakeQuotes]:
    cfg = config or ctx.config
    if scanner_cfg:
        sc = cfg.trading.scanner.model_copy(update=scanner_cfg)
        cfg = cfg.model_copy(update={"trading": cfg.trading.model_copy(update={"scanner": sc})})
    clock, pairs, pools, q = Clock(), FakePairs(), FakePools(), quotes or FakeQuotes()
    sc_ = Scanner(cfg, ctx.sessions, pairs=pairs, pools=pools, quotes=q, prices=FakePrices(), clock=clock)
    return sc_, clock, pairs, pools, q


async def token(ctx: AppContext, mint: str = "MintA") -> Token:
    async with ctx.sessions() as s:
        t = await s.get(Token, mint)
        assert t is not None
        return t


async def events(ctx: AppContext, mint: str = "MintA", kind: str | None = None) -> list[TokenEvent]:
    async with ctx.sessions() as s:
        q = select(TokenEvent).where(TokenEvent.mint == mint).order_by(TokenEvent.id)
        if kind:
            q = q.where(TokenEvent.kind == kind)
        return list((await s.execute(q)).scalars().all())


async def count(ctx: AppContext, model: Any) -> int:
    async with ctx.sessions() as s:
        return int((await s.execute(select(func.count()).select_from(model))).scalar_one())


async def to_candidate(sc: Scanner, clock: Clock, pairs: FakePairs, mint: str = "MintA") -> None:
    pairs.data[mint] = [snap(mint)]
    await sc.register_discovered(mint, "test")
    await sc.record_cycle()              # discovered -> tracking
    clock.advance(minutes=5)
    await sc.record_cycle()              # Mindestfilter + Verkaufbarkeit -> candidate


# ------------------------------------------------------------------ Entdeckung
async def test_launch_is_registered_but_not_recorded(ctx: AppContext) -> None:
    sc, _, pairs, _, _ = make(ctx)
    ev = parse_event({"txType": "create", "mint": "PumpMint", "symbol": "PMP", "name": "Pump"})
    assert ev is not None
    assert await sc.register_launch(ev) is True
    assert await sc.register_launch(ev) is False
    t = await token(ctx, "PumpMint")
    assert (t.status, t.launch_source, t.name) == ("launched", "pumpfun", "Pump")
    assert await sc.due_tokens() == []
    await sc.record_cycle()
    assert pairs.calls == []


async def test_migration_promotes_launch(ctx: AppContext) -> None:
    sc, *_ = make(ctx)
    for raw in ({"txType": "create", "mint": "M1"}, {"txType": "migrate", "mint": "M1", "pool": "pump-amm"}):
        ev = parse_event(raw)
        assert ev is not None
        await sc.handle_pump_event(ev)
    assert (await token(ctx, "M1")).status == "discovered"
    assert [e.kind for e in await events(ctx, "M1")] == ["status_change", "migration"]


async def test_poll_sources_register_new_tokens_once(ctx: AppContext) -> None:
    sc, _, pairs, pools, _ = make(ctx)
    pools.pools = [snap("G1"), snap("G2", chain="ethereum")]
    pairs.profiles = ["P1", "G1"]
    assert await sc.poll_new_pools() == 1
    assert await sc.poll_profiles() == 1          # G1 ist schon bekannt
    assert await sc.poll_new_pools() == 0
    assert (await token(ctx, "G1")).first_source == "geckoterminal"
    assert await count(ctx, Pool) == 1


# ------------------------------------------------------------------ Lebenszyklus
async def test_full_path_to_candidate(ctx: AppContext) -> None:
    sc, clock, pairs, _, q = make(ctx)
    await to_candidate(sc, clock, pairs)
    t = await token(ctx)
    assert t.status == "candidate"
    assert t.roundtrip_loss_pct is not None and 1.9 < t.roundtrip_loss_pct < 2.1
    # 12 € bei 50 €/SOL = 0,24 SOL – nur Quotes, keine Transaktion
    assert q.calls[0] == (SOL, "MintA", 240_000_000)
    assert q.calls[1][0] == "MintA" and q.calls[1][1] == SOL
    check = (await events(ctx, kind="sellability_check"))[0]
    assert check.data["result"] == "ok"
    assert await count(ctx, MarketSnapshot) == 2


async def test_unsellable_token_never_becomes_candidate(ctx: AppContext) -> None:
    sc, clock, pairs, _, q = make(ctx, quotes=FakeQuotes(sellable=False))
    await to_candidate(sc, clock, pairs)
    t = await token(ctx)
    assert t.status == "tracking"
    assert t.status_reason == "Verkaufbarkeit: nicht_verkaufbar"
    calls = len(q.calls)
    clock.advance(minutes=5)
    await sc.record_cycle()
    assert len(q.calls) == calls          # erneuter Test frühestens nach 30 min
    clock.advance(minutes=26)
    await sc.record_cycle()
    assert len(q.calls) > calls


async def test_negative_roundtrip_is_marked(ctx: AppContext) -> None:
    sc, clock, pairs, _, _ = make(ctx, quotes=FakeQuotes(loss_pct=-1.0))
    await to_candidate(sc, clock, pairs)
    check = (await events(ctx, kind="sellability_check"))[0]
    assert check.data["warning"] == "negativer_roundtrip"


async def test_no_buy_route(ctx: AppContext) -> None:
    sc, clock, pairs, _, _ = make(ctx, quotes=FakeQuotes(buyable=False))
    await to_candidate(sc, clock, pairs)
    assert (await token(ctx)).status_reason == "Verkaufbarkeit: keine_kaufroute"


async def test_roundtrip_loss_above_limit_rejected(ctx: AppContext) -> None:
    sc, clock, pairs, _, _ = make(ctx, quotes=FakeQuotes(loss_pct=9.0))   # Limit: 8 %
    await to_candidate(sc, clock, pairs)
    t = await token(ctx)
    assert t.status == "tracking" and t.status_reason == "Verkaufbarkeit: verlust_zu_hoch"


async def test_failing_min_filter_stays_tracking_without_quotes(ctx: AppContext) -> None:
    sc, clock, pairs, _, q = make(ctx)
    pairs.data["MintA"] = [snap(liquidity_usd=5_000.0)]
    await sc.register_discovered("MintA", "test")
    for _ in range(3):
        await sc.record_cycle()
        clock.advance(minutes=5)
    assert (await token(ctx)).status == "tracking"
    assert q.calls == []


async def test_quiet_token_is_ignored_after_timeout(ctx: AppContext) -> None:
    sc, clock, pairs, _, _ = make(ctx)
    pairs.data["MintA"] = [quiet()]
    await sc.register_discovered("MintA", "test")
    await sc.record_cycle()
    assert (await token(ctx)).status == "discovered"
    clock.advance(minutes=121)
    await sc.record_cycle()
    assert (await token(ctx)).status == "ignored"
    assert await sc.due_tokens() == []


async def test_inactive_tracked_token_is_dropped(ctx: AppContext) -> None:
    sc, clock, pairs, _, _ = make(ctx)
    pairs.data["MintA"] = [snap(liquidity_usd=5_000.0)]
    await sc.register_discovered("MintA", "test")
    await sc.record_cycle()
    pairs.data["MintA"] = [replace_m5_quiet()]
    for _ in range(25):
        clock.advance(minutes=5)
        await sc.record_cycle()
    t = await token(ctx)
    assert t.status == "dropped" and t.status_reason == "inaktiv"


def replace_m5_quiet() -> Any:
    from dataclasses import replace

    from memebot.market_data.models import WindowStats

    s = snap(liquidity_usd=5_000.0)
    return replace(s, windows={**s.windows, "m5": WindowStats(buys=0, sells=0, volume_usd=0)})


async def test_max_track_hours(ctx: AppContext) -> None:
    sc, clock, pairs, _, _ = make(ctx, max_track_hours=1)
    pairs.data["MintA"] = [snap(liquidity_usd=5_000.0)]
    await sc.register_discovered("MintA", "test")
    await sc.record_cycle()
    clock.advance(minutes=61)
    await sc.record_cycle()
    assert (await token(ctx)).status_reason == "maximale Beobachtungsdauer erreicht"


async def test_collapse_demotes_candidate_and_keeps_recording(ctx: AppContext) -> None:
    sc, clock, pairs, _, _ = make(ctx)
    await to_candidate(sc, clock, pairs)
    pairs.data["MintA"] = [snap(price_usd=0.00001, liquidity_usd=21_000.0)]
    clock.advance(minutes=5)
    await sc.record_cycle()
    t = await token(ctx)
    assert t.status == "tracking" and t.collapsed_at is not None
    assert "eingebrochen" in (t.status_reason or "")
    assert (await events(ctx, kind="collapse"))[0].data["reason"] == "preis_einbruch"
    clock.advance(minutes=5)
    await sc.record_cycle()
    assert (await token(ctx)).status == "tracking"       # bleibt eingebrochen, kein neuer Kandidat
    assert await count(ctx, MarketSnapshot) == 4


async def test_max_tracked_limit(ctx: AppContext) -> None:
    sc, _, pairs, _, _ = make(ctx, max_tracked=1)
    for m in ("A1", "A2"):
        pairs.data[m] = [snap(m)]
        await sc.register_discovered(m, "test")
    await sc.record_cycle()
    statuses = [(await token(ctx, "A1")).status, (await token(ctx, "A2")).status]
    assert sorted(statuses) == ["discovered", "tracking"]


# ------------------------------------------------------------------ Aufzeichnung
async def test_young_tokens_are_polled_more_often(ctx: AppContext) -> None:
    sc, clock, pairs, _, _ = make(ctx)
    pairs.data["Young"] = [snap("Young", pair_created_at=T0 - timedelta(minutes=10))]
    pairs.data["Old"] = [snap("Old")]
    for m in ("Young", "Old"):
        await sc.register_discovered(m, "test")
    await sc.record_cycle()
    clock.advance(seconds=61)
    assert await sc.due_tokens() == ["Young"]
    clock.advance(seconds=240)
    assert set(await sc.due_tokens()) == {"Young", "Old"}


async def test_api_failure_is_counted_not_swallowed(ctx: AppContext) -> None:
    sc, _, pairs, _, _ = make(ctx)
    await sc.register_discovered("MintA", "test")
    pairs.fail = True
    res = await sc.record_cycle()
    assert res.errors == 1 and res.snapshots_written == 0
    assert await sc.due_tokens() == ["MintA"]               # bleibt fällig, wird erneut versucht
    async with ctx.sessions() as s:
        cyc = (await s.execute(select(RecorderCycle))).scalar_one()
    assert (cyc.tokens_polled, cyc.errors) == (1, 1)


async def test_snapshot_contents_and_quality_flags(ctx: AppContext) -> None:
    sc, _, pairs, _, _ = make(ctx)
    pairs.data["MintA"] = [snap(windows_distinct=False)]
    await sc.register_discovered("MintA", "test")
    await sc.record_cycle()
    async with ctx.sessions() as s:
        row = (await s.execute(select(MarketSnapshot))).scalar_one()
    assert (row.vol_h1, row.buys_m5, row.liquidity_usd) == (20_000, 10, 50_000)
    assert row.quality_flags == ["windows_identical"]


async def test_recorder_gaps(ctx: AppContext) -> None:
    sc, clock, _, _, _ = make(ctx)
    for step in (0, 1, 1, 30, 1):
        clock.advance(minutes=step)
        await sc.record_cycle()
    gaps = await recorder_gaps(ctx.sessions, T0 - timedelta(hours=1), timedelta(minutes=5))
    assert gaps == [(T0 + timedelta(minutes=2), T0 + timedelta(minutes=32))]
