"""Jupiter Swap V2 – in M2 ausschließlich Quotes (``GET /order`` ohne ``taker``).

Verifiziert am 10.12.2026: ``https://api.jup.ag/swap/v2/order`` antwortet ohne Key (Limit
keyless 0,5 RPS laut Doku); ohne ``taker`` ist ``transaction`` = null (reine Quote).
Mit API-Key (Header ``x-api-key``) steigt das Limit (Free: 1 RPS).
"""

from __future__ import annotations

from typing import Any

import httpx

from memebot.market_data._parse import to_float, to_int
from memebot.market_data.http import ApiClient, ApiError, RateLimiter
from memebot.market_data.models import SwapQuote

BASE_URL = "https://api.jup.ag/swap/v2"


class Jupiter:
    def __init__(self, api_key: str | None = None, transport: httpx.AsyncBaseTransport | None = None) -> None:
        rate = 0.9 if api_key else 0.45
        self.api = ApiClient(
            "jupiter", BASE_URL,
            limits={"default": RateLimiter(rate, 1)},
            headers={"x-api-key": api_key} if api_key else None,
            transport=transport,
        )

    async def aclose(self) -> None:
        await self.api.aclose()

    async def quote(self, input_mint: str, output_mint: str, amount_raw: int) -> SwapQuote | None:
        """Quote für ``amount_raw`` (kleinste Einheit des Input-Tokens).

        Gibt ``None`` zurück, wenn Jupiter keine Route findet oder den Token ablehnt – das ist
        für die Sicherheitsprüfung ein wichtiges Signal (nicht handelbar/verkaufbar).
        """
        if amount_raw <= 0:
            raise ValueError("amount_raw muss > 0 sein")
        params = {"inputMint": input_mint, "outputMint": output_mint, "amount": str(amount_raw)}
        try:
            _, data = await self.api.request_json("GET", "/order", params=params)
        except ApiError as e:
            if e.status in (400, 404, 422):
                return None
            raise
        return parse_quote(data)


def parse_quote(d: dict[str, Any]) -> SwapQuote | None:
    out = to_int(d.get("outAmount"))
    inn = to_int(d.get("inAmount"))
    if not out or not inn:
        return None
    labels = tuple(
        str((step.get("swapInfo") or {}).get("label", "?")) for step in d.get("routePlan") or []
    )
    return SwapQuote(
        input_mint=d.get("inputMint", ""),
        output_mint=d.get("outputMint", ""),
        in_amount=inn,
        out_amount=out,
        price_impact_pct=to_float(d.get("priceImpactPct")),
        slippage_bps=to_int(d.get("slippageBps")),
        fee_bps=to_int(d.get("feeBps")),
        prioritization_fee_lamports=to_int(d.get("prioritizationFeeLamports")),
        rent_fee_lamports=to_int(d.get("rentFeeLamports")),
        signature_fee_lamports=to_int(d.get("signatureFeeLamports")),
        router=d.get("router"),
        route_labels=labels,
        request_id=d.get("requestId"),
        in_usd=to_float(d.get("inUsdValue")),
        out_usd=to_float(d.get("outUsdValue")),
    )
