"""Contract-Tests gegen die ECHTEN APIs. Nur mit MEMEBOT_INTEGRATION=1.

Sie prüfen, ob die von uns genutzten Endpunkte und Felder noch so existieren wie dokumentiert.
Es werden ausschließlich Daten gelesen; es wird nie eine Transaktion erzeugt oder gesendet.
"""

from __future__ import annotations

import asyncio
import os

import pytest

from memebot.app import AppContext
from memebot.market_data.coingecko import CoinGecko
from memebot.market_data.dexscreener import DexScreener
from memebot.market_data.geckoterminal import GeckoTerminal
from memebot.market_data.goplus import GoPlus
from memebot.market_data.jupiter import Jupiter
from memebot.market_data.pumpportal import stream
from memebot.market_data.rugcheck import RugCheck
from memebot.market_data.solana_rpc import SolanaRpc

pytestmark = [
    pytest.mark.integration,
    pytest.mark.skipif(os.environ.get("MEMEBOT_INTEGRATION") != "1", reason="MEMEBOT_INTEGRATION=1 fehlt"),
]
SOL = "So11111111111111111111111111111111111111112"
USDC = "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v"


@pytest.fixture(scope="module")
def live_mint() -> str:
    """Ein aktuell gelisteter Solana-Token aus DexScreener (ändert sich laufend)."""
    async def find() -> str:
        ds = DexScreener()
        try:
            mints = await ds.latest_profiles("solana")
        finally:
            await ds.aclose()
        assert mints, "DexScreener lieferte keine Solana-Profile"
        return mints[0]
    return asyncio.run(find())


async def test_solana_rpc_mint_info() -> None:
    rpc = SolanaRpc()
    try:
        assert await rpc.get_slot() > 0
        usdc = await rpc.get_mint_info(USDC)
        assert usdc and usdc.program == "spl-token" and usdc.decimals == 6
        assert usdc.freeze_authority is not None   # USDC hat Freeze-Authority -> muss erkannt werden
    finally:
        await rpc.aclose()


async def test_dexscreener_pairs(live_mint: str) -> None:
    ds = DexScreener()
    try:
        pairs = await ds.token_pairs([live_mint])
        assert pairs[live_mint] and pairs[live_mint][0].price_usd
    finally:
        await ds.aclose()


async def test_geckoterminal_new_pools_and_ohlcv() -> None:
    gt = GeckoTerminal()
    try:
        pools = await gt.new_pools()
        assert pools
        candles = await gt.ohlcv(pools[0].pair_address, limit=5)
        assert isinstance(candles, list)
    finally:
        await gt.aclose()


async def test_jupiter_quote_sol_usdc() -> None:
    j = Jupiter()
    try:
        q = await j.quote(SOL, USDC, 100_000_000)  # 0,1 SOL
        assert q and q.out_amount > 0 and q.request_id
    finally:
        await j.aclose()


async def test_security_sources(live_mint: str) -> None:
    rc, gp = RugCheck(), GoPlus()
    try:
        summary = await rc.summary(live_mint)     # darf None sein (kein Bericht) – aber kein Fehler
        flags = await gp.token_security(live_mint)
        assert summary is None or summary.score_normalised is not None
        assert flags is None or flags.mintable is not None
    finally:
        await rc.aclose()
        await gp.aclose()


async def test_coingecko_eur() -> None:
    cg = CoinGecko()
    try:
        assert (await cg.eur_prices())["solana"] > 0
    finally:
        await cg.aclose()


async def test_pumpportal_receives_new_token() -> None:
    async def first() -> str:
        async for ev in stream(new_tokens=True):
            return ev.mint
        raise AssertionError("Stream endete")
    mint = await asyncio.wait_for(first(), timeout=60)
    assert len(mint) >= 32


async def test_scanner_cycle_against_real_apis(ctx: AppContext) -> None:
    """Echte Quellen: neue Pools entdecken, einen Aufzeichnungszyklus fahren, Zyklus protokolliert."""
    from sqlalchemy import func, select

    from memebot.database.models import MarketSnapshot, RecorderCycle
    from memebot.scanner.service import Scanner

    dex, gecko, jup, cg = DexScreener(), GeckoTerminal(), Jupiter(), CoinGecko()
    try:
        sc = Scanner(ctx.config, ctx.sessions, pairs=dex, pools=gecko, quotes=jup, prices=cg)
        assert await sc.poll_new_pools() > 0
        res = await sc.record_cycle()
        assert res.errors == 0 and res.snapshots_written > 0
    finally:
        for c in (dex, gecko, jup, cg):
            await c.aclose()
    async with ctx.sessions() as s:
        assert (await s.execute(select(func.count()).select_from(MarketSnapshot))).scalar_one() > 0
        assert (await s.execute(select(func.count()).select_from(RecorderCycle))).scalar_one() == 1


async def test_rugcheck_full_report_and_security_check(ctx: AppContext) -> None:
    from memebot.security.service import SecurityService

    rpc, rc, gp, dex = SolanaRpc(), RugCheck(), GoPlus(), DexScreener()
    try:
        mints = [m for m in await dex.latest_profiles()][:3]
        assert mints
        rep = await rc.report(mints[0])
        if rep is not None:
            assert rep.total_holders is None or rep.total_holders >= 0
        r = await SecurityService(ctx.config, ctx.sessions, rpc=rpc, rugcheck=rc, goplus=gp).check(mints[0])
        assert r.classification in ("SAFE", "WARNING", "DANGEROUS", "UNKNOWN")
        assert r.sources["onchain"] == "ok"
    finally:
        for c in (rpc, rc, gp, dex):
            await c.aclose()


async def test_signer_pipeline_against_mainnet_without_sending() -> None:
    """M10-Abnahme: echte Jupiter-Order für eine öffentliche, gedeckte Wallet → echte Mainnet-Simulation →
    vollständige Signer-Prüfung. Es wird weder signiert (fremde Wallet) noch gesendet.
    """
    import httpx
    from solders.pubkey import Pubkey

    from memebot.signer.policy import SwapIntent
    from memebot.signer.service import RpcSimulator, check_transaction

    bonk = "DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263"
    g = "https://api.geckoterminal.com/api/v2"
    async with httpx.AsyncClient(timeout=20) as c:
        pools = (await c.get(f"{g}/networks/solana/tokens/{USDC}/pools")).json()["data"]
        pool = next(p for p in pools if "SOL" in p["attributes"]["name"] and "USDC" in p["attributes"]["name"])
        await asyncio.sleep(2)
        trades = (await c.get(f"{g}/networks/solana/pools/{pool['attributes']['address']}/trades")).json()["data"]
    takers = list(dict.fromkeys(t["attributes"]["tx_from_address"] for t in trades
                                if t["attributes"]["to_token_address"] == USDC
                                and float(t["attributes"].get("volume_in_usd") or 0) > 50))[:5]
    assert takers, "keine öffentliche Wallet mit frischem USDC-Kauf gefunden"
    j, sim = Jupiter(), RpcSimulator()
    try:
        for taker in takers:
            order = await j.order_tx(USDC, bonk, 1_000_000, taker)
            if order is None:
                continue
            assert order.router == "metis" and not order.gasless
            res = await check_transaction(order.transaction, SwapIntent("buy", bonk, 1_000_000, order.min_out),
                                          Pubkey.from_string(taker), sim)
            if res.ok:
                assert res.summary["deltas"][USDC] == -1_000_000
                assert res.summary["deltas"][bonk] >= order.min_out
                return
            # Eine Wallet kann seit dem Trade ihr USDC ausgegeben haben – dann ist „abgelehnt“ korrekt.
            assert any("Simulation" in v or "Abfluss" in v or "Zufluss" in v for v in res.violations), res.violations
        pytest.fail("keine der Wallets konnte simuliert werden")
    finally:
        await j.aclose()
        await sim.aclose()
