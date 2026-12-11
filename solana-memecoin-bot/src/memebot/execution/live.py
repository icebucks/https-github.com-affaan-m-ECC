"""Live-Ausführung über Jupiter ``/order`` (mit taker) → Signer → ``/execute``.

Senden ist per ``hard_limits.LIVE_SUBMISSION_ENABLED = False`` abgeschaltet: ``Jupiter.execute``
wirft dann ``LiveSubmissionDisabled``, und ``swap`` liefert einen fehlgeschlagenen Fill. Alles bis
einschließlich der Signatur (mit eigener Mainnet-Simulation im Signer) läuft echt.

Bestätigung (erst nach deiner Freigabe aktiv): Die Signatur ist lokal bekannt. Ob die Transaktion
gelandet ist und welche Beträge tatsächlich geflossen sind, wird unabhängig von Jupiters
Antwortformat per RPC geprüft (``getSignatureStatuses``, dann ``getTransaction``-Salden).
"""

from __future__ import annotations

import asyncio
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from decimal import Decimal
from typing import Any, Literal, Protocol

import structlog

from memebot.config import hard_limits as hl
from memebot.config.models import AppConfig
from memebot.execution.paper import BASE_FEE_LAMPORTS, LAMPORTS, EurRates, Fill
from memebot.market_data.jupiter import LiveSubmissionDisabled, OrderRejected, OrderTx
from memebot.signer.client import Signed
from memebot.signer.policy import SwapIntent, owner_deltas

log = structlog.get_logger(__name__)

CONFIRM_POLL_SEC = 2.0
CONFIRM_TIMEOUT_SEC = 90.0


class OrderSource(Protocol):
    async def order_tx(self, input_mint: str, output_mint: str, amount_raw: int, taker: str,
                       slippage_bps: int | None = None) -> OrderTx | None: ...

    async def execute(self, signed_tx_b64: str, request_id: str) -> dict[str, Any]: ...


class SignerPort(Protocol):
    pubkey: str

    async def sign_swap(self, tx_b64: str, intent: SwapIntent) -> Signed: ...


class ChainReader(Protocol):
    async def get_signature_statuses(self, signatures: list[str]) -> list[dict[str, Any] | None]: ...

    async def get_transaction_meta(self, signature: str) -> dict[str, Any] | None: ...


@dataclass(frozen=True)
class Confirmation:
    status: str                       # confirmed | failed | unknown
    in_raw: int = 0
    out_raw: int = 0
    fee_lamports: int = 0
    error: str | None = None


async def confirm(chain: ChainReader, signature: str, owner: str, input_mint: str, output_mint: str, *,
                  sleep: Callable[[float], Awaitable[None]] = asyncio.sleep,
                  max_wait: float = CONFIRM_TIMEOUT_SEC) -> Confirmation:
    """Wartet auf Bestätigung und liest die tatsächlichen Beträge aus den On-Chain-Salden."""
    waited = 0.0
    while waited <= max_wait:
        st = (await chain.get_signature_statuses([signature]))[0]
        if st and st.get("err") is not None:
            return Confirmation("failed", error=str(st["err"])[:200])
        if st and st.get("confirmationStatus") in ("confirmed", "finalized"):
            meta = await chain.get_transaction_meta(signature)
            if not meta:
                return Confirmation("unknown", error="bestätigt, aber Salden nicht abrufbar")
            if meta.get("err") is not None:
                return Confirmation("failed", fee_lamports=int(meta.get("fee") or 0), error=str(meta["err"])[:200])
            deltas, moved = owner_deltas(meta.get("preTokenBalances") or [], meta.get("postTokenBalances") or [], owner)
            if moved:
                return Confirmation("unknown", error="Token-Konto hat den Besitzer gewechselt")
            return Confirmation("confirmed", -deltas.get(input_mint, 0), deltas.get(output_mint, 0),
                                int(meta.get("fee") or 0))
        await sleep(CONFIRM_POLL_SEC)
        waited += CONFIRM_POLL_SEC
    return Confirmation("unknown", error="keine Bestätigung innerhalb der Frist")


class LiveExecutor:
    """Gleiche Schnittstelle wie ``PaperExecutor`` (``swap`` → ``Fill``)."""

    mode = "live"

    def __init__(self, config: AppConfig, orders: OrderSource, signer: SignerPort, chain: ChainReader,
                 rates: EurRates, *, sleep: Callable[[float], Awaitable[None]] = asyncio.sleep) -> None:
        self.max_slippage_bps = config.risk.execution.max_slippage_bps
        self.orders, self.signer, self.chain, self.rates, self.sleep = orders, signer, chain, rates, sleep

    def fee_lamports(self) -> int:
        return BASE_FEE_LAMPORTS

    async def prepare(self, input_mint: str, output_mint: str, amount_raw: int) -> tuple[OrderTx | None, Signed | None,
                                                                                            str | None]:
        """Order holen und signieren lassen – ohne zu senden. Liefert (Order, Signatur, Fehler)."""
        if hl.USDC_MINT not in (input_mint, output_mint):
            return None, None, "nur Swaps gegen USDC erlaubt"
        side: Literal["buy", "sell"] = "buy" if input_mint == hl.USDC_MINT else "sell"
        mint = output_mint if side == "buy" else input_mint
        try:
            order = await self.orders.order_tx(input_mint, output_mint, amount_raw, self.signer.pubkey,
                                               slippage_bps=self.max_slippage_bps)
        except OrderRejected as e:
            return None, None, f"order_abgelehnt: {e}"
        if order is None:
            return None, None, "keine_route"
        if order.router != "metis" or order.gasless:
            return order, None, f"router_nicht_erlaubt:{order.router}"
        signed = await self.signer.sign_swap(order.transaction, SwapIntent(side, mint, amount_raw, order.min_out))
        if not signed.ok or not signed.signed_tx or not signed.signature:
            return order, signed, "signer_abgelehnt: " + "; ".join(signed.violations)[:300]
        return order, signed, None

    async def swap(self, input_mint: str, output_mint: str, amount_raw: int) -> Fill:
        sol_eur, usdc_eur = await self.rates.get()
        order, signed, err = await self.prepare(input_mint, output_mint, amount_raw)
        info: dict[str, Any] = {"router": order.router if order else None,
                                "request_id": order.request_id if order else None,
                                "signer": signed.summary if signed else None}
        if err is not None or order is None or signed is None or signed.signed_tx is None or signed.signature is None:
            return Fill(False, usdc_eur=usdc_eur, sol_eur=sol_eur, error=err or "unbekannt", quote=info)
        try:
            await self.orders.execute(signed.signed_tx, order.request_id)
        except LiveSubmissionDisabled:
            log.warning("live_senden_gesperrt", signature=signed.signature)
            return Fill(False, usdc_eur=usdc_eur, sol_eur=sol_eur, error="live_senden_gesperrt", quote=info)
        conf = await confirm(self.chain, signed.signature, self.signer.pubkey, input_mint, output_mint,
                             sleep=self.sleep)
        fee_eur = Decimal(conf.fee_lamports) / LAMPORTS * sol_eur
        info["confirmation"] = conf.status
        if conf.status != "confirmed":
            return Fill(False, fee_eur=fee_eur, usdc_eur=usdc_eur, sol_eur=sol_eur,
                        error=f"tx_{conf.status}: {conf.error}", quote=info, signature=signed.signature)
        return Fill(True, conf.in_raw, conf.out_raw, fee_eur, usdc_eur, sol_eur, None, info, signed.signature)
