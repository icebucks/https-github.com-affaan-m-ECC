"""Parser-Tests auf Basis ECHTER, am 10.12.2026 aufgezeichneter API-Antworten (tests/fixtures)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import httpx

from memebot.market_data.coingecko import CoinGecko
from memebot.market_data.dexscreener import DexScreener, parse_pair
from memebot.market_data.geckoterminal import GeckoTerminal, parse_pool
from memebot.market_data.goplus import GoPlus, parse_flags
from memebot.market_data.jupiter import Jupiter, parse_quote
from memebot.market_data.pumpportal import parse_event
from memebot.market_data.rugcheck import RugCheck, parse_summary
from memebot.market_data.solana_rpc import parse_mint_account

FIX = Path(__file__).resolve().parents[1] / "fixtures"


def fx(name: str) -> Any:
    return json.loads((FIX / name).read_text(encoding="utf-8"))


def mock(status: int, body: Any) -> httpx.MockTransport:
    return httpx.MockTransport(lambda req: httpx.Response(status, json=body))


# ---------------------------------------------------------------- DexScreener
def test_dexscreener_pair_young_pumpfun_pair() -> None:
    p = parse_pair(fx("dexscreener_tokens.json")[0])
    assert p is not None
    assert p.dex == "pumpfun"
    assert p.liquidity_usd is None            # Bonding Curve: keine Liquiditätsangabe -> unbekannt
    assert p.windows_distinct is False        # m5 = h1 = h6 = h24 -> keine unabhängigen Signale
    assert p.windows["m5"].buys == 397
    assert p.price_usd and p.price_usd > 0


async def test_dexscreener_token_pairs_groups_by_mint() -> None:
    raw = fx("dexscreener_tokens.json")
    mint = raw[0]["baseToken"]["address"]
    ds = DexScreener(transport=mock(200, raw))
    pairs = await ds.token_pairs([mint, "Unbekannt1111111111111111111111111111111111"])
    assert len(pairs[mint]) == len(raw) and pairs["Unbekannt1111111111111111111111111111111111"] == []
    await ds.aclose()


async def test_dexscreener_profiles_filter_chain() -> None:
    ds = DexScreener(transport=mock(200, fx("dexscreener_profiles.json")))
    mints = await ds.latest_profiles("solana")
    assert mints and all(len(m) >= 32 for m in mints)
    assert len(mints) == len(set(mints))
    await ds.aclose()


# ---------------------------------------------------------------- GeckoTerminal
def test_geckoterminal_new_pool() -> None:
    p = parse_pool(fx("geckoterminal_new_pools.json")["data"][0], "solana")
    assert p is not None
    assert p.mint == "BdqT7eLwmL7xgB5TpY6bDEkbZWxFpWjAP5L6BsonD3mW"
    assert p.quote_mint == "So11111111111111111111111111111111111111112"
    assert p.dex == "pump-fun" and p.liquidity_usd is None and p.market_cap_usd is None
    assert p.windows["m5"].buyers == 1
    assert p.pair_created_at is not None


async def test_geckoterminal_ohlcv_sorted_ascending() -> None:
    gt = GeckoTerminal(transport=mock(200, fx("geckoterminal_ohlcv.json")))
    candles = await gt.ohlcv("pool")
    assert len(candles) >= 2
    assert all(a.ts < b.ts for a, b in zip(candles, candles[1:], strict=False))
    assert all(c.low <= min(c.open, c.close) and c.high >= max(c.open, c.close) for c in candles)
    await gt.aclose()


# ---------------------------------------------------------------- Jupiter
def test_jupiter_quote_fields() -> None:
    q = parse_quote(fx("jupiter_order_quote.json"))
    assert q is not None
    assert q.in_amount == 10_000_000 and q.out_amount > 0
    assert q.fee_bps == 10
    assert q.route_labels[-1] == "Pump.fun"   # Jupiter routet auch über die Bonding Curve
    assert q.request_id


async def test_jupiter_invalid_mint_returns_none() -> None:
    j = Jupiter(transport=mock(400, fx("jupiter_order_invalid_mint.json")))
    assert await j.quote("A", "B", 1000) is None
    await j.aclose()


# ---------------------------------------------------------------- Solana RPC
def test_rpc_mint_token2022_with_metadata_extensions() -> None:
    raw = fx("rpc_get_account_info_mint.json")["result"]
    m = parse_mint_account("o18PKj9nHH5i4t7i1g8XasvrmDJfjmLUMXdrAvWpump", raw)
    assert m is not None
    assert m.program == "spl-token-2022"
    assert m.mint_authority is None and m.freeze_authority is None
    assert {e.name for e in m.extensions} == {"metadataPointer", "tokenMetadata"}
    assert m.decimals == 6 and m.supply_raw == 1_000_000_000_000_000


def test_rpc_missing_account_is_none() -> None:
    assert parse_mint_account("x", {"value": None}) is None


# ---------------------------------------------------------------- RugCheck
def test_rugcheck_summary() -> None:
    s = parse_summary("m", fx("rugcheck_summary.json"))
    assert s.score_normalised == 1 and s.risks == () and s.lp_locked_pct == 100


async def test_rugcheck_unable_to_report_is_unknown() -> None:
    rc = RugCheck(transport=mock(400, {"error": "unable to generate report"}))
    assert await rc.summary("m") is None
    await rc.aclose()


# ---------------------------------------------------------------- GoPlus
def test_goplus_flags_real_response() -> None:
    raw = fx("goplus_token_security.json")["result"]
    mint, entry = next(iter(raw.items()))
    f = parse_flags(mint, entry)
    assert f.mintable is False and f.freezable is False
    assert f.default_account_state_frozen is False   # "1" = initialisiert, NICHT eingefroren
    assert f.transfer_fee_present is False and f.transfer_hook_present is False
    assert f.non_transferable is False


def test_goplus_frozen_default_state_detected() -> None:
    f = parse_flags("m", {"default_account_state": "2"})
    assert f.default_account_state_frozen is True
    assert f.mintable is None                         # Feld fehlt -> unbekannt


async def test_goplus_not_spl_is_none() -> None:
    gp = GoPlus(transport=mock(200, fx("goplus_not_spl.json")))
    assert await gp.token_security("m") is None
    await gp.aclose()


# ---------------------------------------------------------------- CoinGecko / PumpPortal
async def test_coingecko_eur_prices() -> None:
    cg = CoinGecko(transport=mock(200, fx("coingecko_simple_price.json")))
    prices = await cg.eur_prices()
    assert prices["solana"] > 0 and 0.5 < prices["usd-coin"] < 1.5
    await cg.aclose()


def test_pumpportal_create_event() -> None:
    ev = parse_event({"txType": "create", "mint": "M", "symbol": "DFC", "initialBuy": 85379207.79,
                      "solAmount": 2.59, "marketCapSol": 33.0, "vSolInBondingCurve": 32.59,
                      "vTokensInBondingCurve": 987_000_000.0, "pool": "pump"})
    assert ev is not None and ev.kind == "create" and ev.token_amount == 85379207.79
    assert ev.price_sol and abs(ev.price_sol - 32.59 / 987_000_000.0) < 1e-15


def test_pumpportal_ignores_status_messages() -> None:
    assert parse_event({"message": "Successfully subscribed to token creation events."}) is None
