"""CoinGecko (keyless, sehr niedriges Limit) – nur für EUR-Umrechnung (SOL/EUR, USDC/EUR)."""

from __future__ import annotations

import httpx

from memebot.market_data._parse import to_float
from memebot.market_data.http import ApiClient, RateLimiter

BASE_URL = "https://api.coingecko.com/api/v3"


class CoinGecko:
    def __init__(self, api_key: str | None = None, transport: httpx.AsyncBaseTransport | None = None) -> None:
        self.api = ApiClient(
            "coingecko", BASE_URL,
            limits={"default": RateLimiter(0.2, 1)},
            headers={"x-cg-demo-api-key": api_key} if api_key else None,
            transport=transport,
        )

    async def aclose(self) -> None:
        await self.api.aclose()

    async def eur_prices(self, ids: tuple[str, ...] = ("solana", "usd-coin")) -> dict[str, float]:
        _, data = await self.api.request_json(
            "GET", "/simple/price", params={"ids": ",".join(ids), "vs_currencies": "eur"}
        )
        out: dict[str, float] = {}
        for i in ids:
            v = to_float((data.get(i) or {}).get("eur"))
            if v and v > 0:
                out[i] = v
        return out
