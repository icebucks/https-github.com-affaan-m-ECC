"""DexScreener (kostenlos, ohne Key). Limits laut offizieller Referenz: Profile/Boosts 60/min;
Pairs/Tokens 300/min (Sekundärquelle) – wir bleiben deutlich darunter."""

from __future__ import annotations

from typing import Any

import httpx

from memebot.market_data._parse import ms_to_dt, to_float, to_int
from memebot.market_data.http import ApiClient, RateLimiter
from memebot.market_data.models import PairSnapshot, WindowStats

BASE_URL = "https://api.dexscreener.com"
WINDOWS = ("m5", "h1", "h6", "h24")


class DexScreener:
    def __init__(self, transport: httpx.AsyncBaseTransport | None = None) -> None:
        self.api = ApiClient(
            "dexscreener", BASE_URL,
            limits={"default": RateLimiter(0.8, 2), "tokens": RateLimiter(3.0, 3)},
            transport=transport,
        )

    async def aclose(self) -> None:
        await self.api.aclose()

    async def token_pairs(self, mints: list[str], chain: str = "solana") -> dict[str, list[PairSnapshot]]:
        """Alle Paare je Token (max. 30 Tokens pro Anfrage, wird automatisch aufgeteilt)."""
        out: dict[str, list[PairSnapshot]] = {m: [] for m in mints}
        for i in range(0, len(mints), 30):
            chunk = mints[i : i + 30]
            path = f"/tokens/v1/{chain}/{','.join(chunk)}"
            _, data = await self.api.request_json("GET", path, group="tokens")
            for raw in data if isinstance(data, list) else []:
                snap = parse_pair(raw)
                if snap and snap.mint in out:
                    out[snap.mint].append(snap)
        for pairs in out.values():
            pairs.sort(key=lambda p: p.liquidity_usd or 0, reverse=True)
        return out

    async def _token_list(self, path: str, chain: str) -> list[str]:
        _, data = await self.api.request_json("GET", path)
        seen: dict[str, None] = {}
        for t in data if isinstance(data, list) else []:
            if t.get("chainId") == chain and t.get("tokenAddress"):
                seen[t["tokenAddress"]] = None
        return list(seen)

    async def latest_profiles(self, chain: str = "solana") -> list[str]:
        return await self._token_list("/token-profiles/latest/v1", chain)

    async def latest_boosts(self, chain: str = "solana") -> list[str]:
        """Achtung: Boosts sind bezahlte Werbung – kein organisches Signal."""
        return await self._token_list("/token-boosts/latest/v1", chain)


def parse_pair(p: dict[str, Any]) -> PairSnapshot | None:
    base = p.get("baseToken") or {}
    if not base.get("address") or not p.get("pairAddress"):
        return None
    txns = p.get("txns") or {}
    vol = p.get("volume") or {}
    chg = p.get("priceChange") or {}
    windows = {
        w: WindowStats(
            buys=to_int((txns.get(w) or {}).get("buys")),
            sells=to_int((txns.get(w) or {}).get("sells")),
            volume_usd=to_float(vol.get(w)),
            price_change_pct=to_float(chg.get(w)),
        )
        for w in WINDOWS
        if w in txns or w in vol or w in chg
    }
    distinct = len({(s.buys, s.sells, s.volume_usd) for s in windows.values()}) > 1 or len(windows) <= 1
    return PairSnapshot(
        source="dexscreener",
        chain=p.get("chainId", ""),
        mint=base["address"],
        symbol=base.get("symbol"),
        name=base.get("name"),
        pair_address=p["pairAddress"],
        dex=p.get("dexId"),
        quote_mint=(p.get("quoteToken") or {}).get("address"),
        price_usd=to_float(p.get("priceUsd")),
        price_native=to_float(p.get("priceNative")),
        liquidity_usd=to_float((p.get("liquidity") or {}).get("usd")),
        market_cap_usd=to_float(p.get("marketCap")),
        fdv_usd=to_float(p.get("fdv")),
        pair_created_at=ms_to_dt(p.get("pairCreatedAt")),
        windows=windows,
        windows_distinct=distinct,
    )
