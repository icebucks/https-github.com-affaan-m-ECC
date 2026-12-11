"""GeckoTerminal (kostenlos, ohne Key, ca. 30 Aufrufe/min laut FAQ). Neue Pools, OHLCV, Pool-Trades.

``/networks/{net}/pools/{pool}/trades`` am 11.12.2026 geprüft: letzte 300 Trades (24 h) mit
``tx_from_address``, ``kind``, Mengen, USD-Preisen und ``is_anomalous``.
"""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any, Literal

import httpx

from memebot.market_data._parse import iso_to_dt, to_float, to_int
from memebot.market_data.http import ApiClient, RateLimiter
from memebot.market_data.models import Candle, PairSnapshot, PoolTrade, WindowStats

BASE_URL = "https://api.geckoterminal.com/api/v2"
WINDOWS = ("m5", "m15", "m30", "h1", "h6", "h24")


class GeckoTerminal:
    def __init__(self, transport: httpx.AsyncBaseTransport | None = None) -> None:
        self.api = ApiClient(
            "geckoterminal", BASE_URL,
            limits={"default": RateLimiter(0.3, 2)},  # frei ca. 30/min – Reserve für gleichzeitige Schleifen
            headers={"Accept": "application/json"},
            transport=transport,
        )

    async def aclose(self) -> None:
        await self.api.aclose()

    async def new_pools(self, network: str = "solana", page: int = 1) -> list[PairSnapshot]:
        _, data = await self.api.request_json("GET", f"/networks/{network}/new_pools", params={"page": page})
        return [s for s in (parse_pool(p, network) for p in data.get("data", [])) if s]

    async def ohlcv(
        self,
        pool: str,
        timeframe: Literal["minute", "hour", "day"] = "minute",
        aggregate: int = 1,
        limit: int = 100,
        before: datetime | None = None,
        network: str = "solana",
    ) -> list[Candle]:
        """Kerzen, aufsteigend nach Zeit sortiert (die API liefert absteigend)."""
        params: dict[str, Any] = {"aggregate": aggregate, "limit": min(limit, 1000)}
        if before:
            params["before_timestamp"] = int(before.timestamp())
        _, data = await self.api.request_json(
            "GET", f"/networks/{network}/pools/{pool}/ohlcv/{timeframe}", params=params
        )
        rows = data.get("data", {}).get("attributes", {}).get("ohlcv_list", [])
        candles = [
            Candle(datetime.fromtimestamp(r[0], UTC), float(r[1]), float(r[2]), float(r[3]), float(r[4]),
                   float(r[5]))
            for r in rows
            if isinstance(r, list) and len(r) >= 6
        ]
        return sorted(candles, key=lambda c: c.ts)


    async def trades(self, pool: str, network: str = "solana") -> list[PoolTrade]:
        """Letzte Trades eines Pools, aufsteigend nach Zeit. Als auffällig markierte Trades fallen weg."""
        _, data = await self.api.request_json("GET", f"/networks/{network}/pools/{pool}/trades")
        out = [t for t in (parse_trade(x) for x in data.get("data", [])) if t]
        return sorted(out, key=lambda t: t.ts)


def parse_trade(x: dict[str, Any]) -> PoolTrade | None:
    a = x.get("attributes") or {}
    if a.get("is_anomalous") is True or a.get("kind") not in ("buy", "sell"):
        return None
    buy = a["kind"] == "buy"
    mint = a.get("to_token_address") if buy else a.get("from_token_address")
    amount = to_float(a.get("to_token_amount") if buy else a.get("from_token_amount"))
    price = to_float(a.get("price_to_in_usd") if buy else a.get("price_from_in_usd"))
    usd = to_float(a.get("volume_in_usd"))
    ts = iso_to_dt(a.get("block_timestamp"))
    wallet, tx = a.get("tx_from_address"), a.get("tx_hash")
    if not (mint and wallet and tx and ts and amount and price and usd) or amount <= 0 or price <= 0:
        return None
    return PoolTrade(ts, str(tx), str(wallet), a["kind"], str(mint), amount, usd, price)


def parse_pool(p: dict[str, Any], network: str) -> PairSnapshot | None:
    a = p.get("attributes") or {}
    rel = p.get("relationships") or {}
    base_id = ((rel.get("base_token") or {}).get("data") or {}).get("id", "")
    quote_id = ((rel.get("quote_token") or {}).get("data") or {}).get("id", "")
    mint = base_id.split("_", 1)[1] if "_" in base_id else None
    if not mint or not a.get("address"):
        return None
    tx = a.get("transactions") or {}
    vol = a.get("volume_usd") or {}
    chg = a.get("price_change_percentage") or {}
    windows = {
        w: WindowStats(
            buys=to_int((tx.get(w) or {}).get("buys")),
            sells=to_int((tx.get(w) or {}).get("sells")),
            buyers=to_int((tx.get(w) or {}).get("buyers")),
            sellers=to_int((tx.get(w) or {}).get("sellers")),
            volume_usd=to_float(vol.get(w)),
            price_change_pct=to_float(chg.get(w)),
        )
        for w in WINDOWS
        if w in tx or w in vol
    }
    distinct = len({(s.buys, s.sells, s.volume_usd) for s in windows.values()}) > 1 or len(windows) <= 1
    name = a.get("name") or ""
    return PairSnapshot(
        source="geckoterminal",
        chain=network,
        mint=mint,
        symbol=name.split(" / ")[0] or None,
        name=None,
        pair_address=a["address"],
        dex=((rel.get("dex") or {}).get("data") or {}).get("id"),
        quote_mint=quote_id.split("_", 1)[1] if "_" in quote_id else None,
        price_usd=to_float(a.get("base_token_price_usd")),
        price_native=to_float(a.get("base_token_price_native_currency")),
        liquidity_usd=to_float(a.get("reserve_in_usd")),
        market_cap_usd=to_float(a.get("market_cap_usd")),
        fdv_usd=to_float(a.get("fdv_usd")),
        pair_created_at=iso_to_dt(a.get("pool_created_at")),
        windows=windows,
        windows_distinct=distinct,
    )
