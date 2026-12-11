"""Jupiter Swap V2 – Quotes (``GET /order`` ohne ``taker``) und Swap-Transaktionen (mit ``taker``).

Verifiziert am 11.12.2026 (M10): ``/order`` mit ``taker`` liefert eine unsignierte v0-Transaktion
(Base64) und ``requestId``. Bei kleinen Beträgen wählt Jupiter oft RFQ („jupiterz“, gasless, fremder
Gebührenzahler, zwei Signer). ``excludeRouters`` wirkt: mit ``jupiterz,dflow,okx`` kommt „metis“
(Aggregator v6, ein Signer, eigener Gebührenzahler).

Verifiziert am 10.12.2026: ``https://api.jup.ag/swap/v2/order`` antwortet ohne Key (Limit
keyless 0,5 RPS laut Doku); ohne ``taker`` ist ``transaction`` = null (reine Quote).
Mit API-Key (Header ``x-api-key``) steigt das Limit (Free: 1 RPS).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import httpx

from memebot.config import hard_limits as hl
from memebot.market_data._parse import to_float, to_int
from memebot.market_data.http import ApiClient, ApiError, RateLimiter
from memebot.market_data.models import SwapQuote

BASE_URL = "https://api.jup.ag/swap/v2"


class OrderRejected(Exception):
    """Jupiter liefert keine Transaktion und nennt einen Grund (z. B. errorCode 1 „Insufficient funds“)."""


class LiveSubmissionDisabled(RuntimeError):
    """Senden ist per Code-Konstante abgeschaltet (``hard_limits.LIVE_SUBMISSION_ENABLED``)."""


@dataclass(frozen=True)
class OrderTx:
    transaction: str            # unsignierte Transaktion, Base64
    request_id: str
    router: str | None
    gasless: bool
    quote: SwapQuote
    min_out: int                # otherAmountThreshold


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

    async def order_tx(self, input_mint: str, output_mint: str, amount_raw: int, taker: str,
                       slippage_bps: int | None = None) -> OrderTx | None:
        """Swap-Transaktion für ``taker`` (nur Router „metis“). ``None``, wenn keine passende Route."""
        if amount_raw <= 0:
            raise ValueError("amount_raw muss > 0 sein")
        params = {"inputMint": input_mint, "outputMint": output_mint, "amount": str(amount_raw), "taker": taker,
                  "excludeRouters": ",".join(hl.JUPITER_EXCLUDED_ROUTERS)}
        if slippage_bps is not None:
            params["slippageBps"] = str(slippage_bps)
        try:
            _, data = await self.api.request_json("GET", "/order", params=params)
        except ApiError as e:
            if e.status in (400, 404, 422):
                return None
            raise
        if not data.get("transaction") and data.get("errorMessage"):
            raise OrderRejected(f"{data['errorMessage']} (errorCode {data.get('errorCode')})")
        return parse_order_tx(data)

    async def execute(self, signed_tx_b64: str, request_id: str) -> dict[str, Any]:
        """Übergibt eine signierte Transaktion an Jupiter. Im Code abgeschaltet, bis du Live freigibst.

        Die Antwort wird roh zurückgegeben: Ob die Transaktion gelandet ist, prüft der Aufrufer
        selbst per RPC anhand der eigenen Signatur (unabhängig vom Antwortformat).
        """
        if not hl.LIVE_SUBMISSION_ENABLED:
            raise LiveSubmissionDisabled("Live-Senden ist abgeschaltet (keine Freigabe)")
        _, data = await self.api.request_json(           # pragma: no cover – nie ohne Freigabe ausgeführt
            "POST", "/execute", json={"signedTransaction": signed_tx_b64, "requestId": request_id},
            group="execute", ok_statuses=frozenset({200, 400}))
        return dict(data)


def parse_order_tx(d: dict[str, Any]) -> OrderTx | None:
    q = parse_quote(d)
    tx, rid = d.get("transaction"), d.get("requestId")
    min_out = to_int(d.get("otherAmountThreshold"))
    if q is None or not tx or not rid or not min_out:
        return None
    return OrderTx(str(tx), str(rid), d.get("router"), bool(d.get("gasless")), q, min_out)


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
