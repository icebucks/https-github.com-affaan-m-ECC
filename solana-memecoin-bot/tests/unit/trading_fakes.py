"""Fakes für Handels-Tests: Markt mit veränderbarem Preis, sofortiger Schlaf, feste Kurse."""

from __future__ import annotations

from decimal import Decimal

from memebot.execution.paper import USDC_MINT
from memebot.market_data.models import SwapQuote


class Market:
    """Token-Preis in USD je UI-Token (6 Decimals); Rückweg mit ``sell_loss_pct`` Verlust."""

    def __init__(self, price: float = 0.001, sell_loss_pct: float = 2.0) -> None:
        self.price = price
        self.sell_loss_pct = sell_loss_pct
        self.routes = True
        self.calls = 0
        self.drift_after_first = 0.0      # Preisänderung zwischen erster und zweiter Quote

    async def quote(self, input_mint: str, output_mint: str, amount_raw: int) -> SwapQuote | None:
        self.calls += 1
        if not self.routes:
            return None
        p = self.price * (1 + self.drift_after_first if self.calls % 2 == 0 else 1)
        if input_mint == USDC_MINT:
            out = int(amount_raw / 1e6 / p * 1e6)
        else:
            out = int(amount_raw / 1e6 * p * 1e6 * (1 - self.sell_loss_pct / 100))
        return SwapQuote(input_mint, output_mint, amount_raw, out, 0.1, 50, 10, None, None, None, "iris", ("X",),
                         "rid", None, None)


class Prices:
    async def eur_prices(self, ids: tuple[str, ...] = ("solana", "usd-coin")) -> dict[str, float]:
        return {"solana": 50.0, "usd-coin": 0.9}


async def no_sleep(_: float) -> None:
    return None


USDC_EUR = Decimal("0.9")
