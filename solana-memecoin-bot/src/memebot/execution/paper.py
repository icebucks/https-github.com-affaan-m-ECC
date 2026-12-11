"""Realistische Paper-Fills (Plan 7.8).

1. Quote zum Entscheidungszeitpunkt.
2. Simulierte Latenz (konfigurierbar, z. B. 2–6 s).
3. Erneute Quote – gefüllt wird zur ZWEITEN Quote abzüglich Slippage-Zuschlag.
4. Mit einstellbarer Wahrscheinlichkeit schlägt die Transaktion fehl; die Netzwerkgebühr ist trotzdem weg.
5. Fällt die zweite Quote stärker als die erlaubte Slippage, scheitert die Transaktion (wie on-chain).

Es gibt keine Fills zum zuletzt angezeigten Preis. Die Token-Konto-Miete (~0,002 SOL) wird nicht
gebucht: Der Bot schließt leere Konten nach dem Verkauf, die Miete kommt zurück.
"""

from __future__ import annotations

import asyncio
import random
from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from decimal import Decimal
from typing import Any

from memebot.config import AppConfig
from memebot.market_data.models import SwapQuote
from memebot.scanner.service import Clock, PriceSource, QuoteSource, utc_now

USDC_MINT = "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v"
BASE_FEE_LAMPORTS = 5_000
LAMPORTS = Decimal(1_000_000_000)
PRICE_TTL = timedelta(minutes=5)


@dataclass(frozen=True)
class Fill:
    ok: bool
    in_raw: int = 0
    out_raw: int = 0
    fee_eur: Decimal = Decimal(0)
    usdc_eur: Decimal = Decimal(0)
    sol_eur: Decimal = Decimal(0)
    error: str | None = None
    quote: dict[str, Any] = field(default_factory=dict)
    signature: str | None = None          # nur live: Signatur der gesendeten Transaktion


def _q(q: SwapQuote) -> dict[str, Any]:
    return {"in": q.in_amount, "out": q.out_amount, "impact": q.price_impact_pct, "fee_bps": q.fee_bps,
            "router": q.router, "route": list(q.route_labels), "request_id": q.request_id}


class EurRates:
    """SOL/EUR und USDC/EUR mit Cache (CoinGecko)."""

    def __init__(self, prices: PriceSource, clock: Clock = utc_now) -> None:
        self.prices, self.clock = prices, clock
        self._cache: tuple[Decimal, Decimal, datetime] | None = None

    async def get(self) -> tuple[Decimal, Decimal]:
        now = self.clock()
        if self._cache and now - self._cache[2] < PRICE_TTL:
            return self._cache[0], self._cache[1]
        p = await self.prices.eur_prices(("solana", "usd-coin"))
        sol, usdc = p.get("solana"), p.get("usd-coin")
        if not sol or not usdc or sol <= 0 or usdc <= 0:
            raise ValueError("kein gültiger SOL/EUR- oder USDC/EUR-Kurs")
        self._cache = (Decimal(str(sol)), Decimal(str(usdc)), now)
        return self._cache[0], self._cache[1]


class PaperExecutor:
    mode = "paper"

    def __init__(
        self, config: AppConfig, quotes: QuoteSource, rates: EurRates, *,
        sleep: Callable[[float], Awaitable[None]] = asyncio.sleep, rng: random.Random | None = None,
    ) -> None:
        self.p = config.trading.paper
        self.max_slippage_bps = config.risk.execution.max_slippage_bps
        self.quotes, self.rates, self.sleep = quotes, rates, sleep
        self.rng = rng or random.Random(self.p.seed)  # noqa: S311 - Simulation, keine Kryptografie

    def fee_lamports(self) -> int:
        return BASE_FEE_LAMPORTS + self.p.priority_fee_lamports

    async def swap(self, input_mint: str, output_mint: str, amount_raw: int) -> Fill:
        sol_eur, usdc_eur = await self.rates.get()
        fee_eur = Decimal(self.fee_lamports()) / LAMPORTS * sol_eur
        q1 = await self.quotes.quote(input_mint, output_mint, amount_raw)
        if q1 is None or q1.out_amount <= 0:
            return Fill(False, usdc_eur=usdc_eur, sol_eur=sol_eur, error="keine_route")
        lo, hi = self.p.simulated_latency_sec
        await self.sleep(self.rng.uniform(lo, hi))
        q2 = await self.quotes.quote(input_mint, output_mint, amount_raw)
        info = {"first": _q(q1), "second": _q(q2) if q2 else None}
        if q2 is None or q2.out_amount <= 0:
            return Fill(False, fee_eur=Decimal(0), usdc_eur=usdc_eur, sol_eur=sol_eur, error="keine_route_nach_latenz",
                        quote=info)
        if self.rng.random() < self.p.simulated_tx_failure_rate:
            return Fill(False, fee_eur=fee_eur, usdc_eur=usdc_eur, sol_eur=sol_eur, error="tx_fehlgeschlagen_simuliert",
                        quote=info)
        min_out = q1.out_amount * (10_000 - self.max_slippage_bps) // 10_000
        out = q2.out_amount * (10_000 - self.p.slippage_surcharge_bps) // 10_000
        if out < min_out:
            return Fill(False, fee_eur=fee_eur, usdc_eur=usdc_eur, sol_eur=sol_eur, error="slippage_ueberschritten",
                        quote=info)
        return Fill(True, in_raw=amount_raw, out_raw=out, fee_eur=fee_eur, usdc_eur=usdc_eur, sol_eur=sol_eur,
                    quote=info)
