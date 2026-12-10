"""Hilfen für Scanner-Tests: Snapshot-Fabrik, feste Uhr und Fake-Datenquellen."""

from __future__ import annotations

from dataclasses import replace
from datetime import UTC, datetime, timedelta
from typing import Any

from memebot.market_data.models import PairSnapshot, SwapQuote, WindowStats

SOL = "So11111111111111111111111111111111111111112"
T0 = datetime(2026, 12, 1, 12, 0, tzinfo=UTC)


def snap(mint: str = "MintA", **kw: Any) -> PairSnapshot:
    win = {
        "m5": WindowStats(buys=10, sells=5, volume_usd=1_500, price_change_pct=2.0),
        "h1": WindowStats(buys=80, sells=40, volume_usd=20_000, price_change_pct=10.0),
        "h6": WindowStats(buys=300, sells=200, volume_usd=90_000, price_change_pct=30.0),
        "h24": WindowStats(buys=900, sells=700, volume_usd=250_000, price_change_pct=50.0),
    }
    base = PairSnapshot(
        source="dexscreener", chain="solana", mint=mint, symbol="AAA", name="Aaa",
        pair_address=f"Pair{mint}", dex="raydium", quote_mint=SOL, price_usd=0.001, price_native=1e-5,
        liquidity_usd=50_000, market_cap_usd=1_000_000, fdv_usd=1_000_000,
        pair_created_at=T0 - timedelta(hours=2), windows=win, windows_distinct=True,
    )
    return replace(base, **kw)


def quiet(mint: str = "MintA", **kw: Any) -> PairSnapshot:
    w = WindowStats(buys=0, sells=0, volume_usd=0, price_change_pct=0)
    return snap(mint, windows={"m5": w, "h1": w, "h6": w, "h24": w}, **kw)


class Clock:
    def __init__(self, t: datetime = T0) -> None:
        self.t = t

    def __call__(self) -> datetime:
        return self.t

    def advance(self, **kw: float) -> None:
        self.t += timedelta(**kw)


class FakePairs:
    def __init__(self) -> None:
        self.data: dict[str, list[PairSnapshot]] = {}
        self.profiles: list[str] = []
        self.calls: list[list[str]] = []
        self.fail = False

    async def token_pairs(self, mints: list[str], chain: str = "solana") -> dict[str, list[PairSnapshot]]:
        from memebot.market_data.http import ApiError

        self.calls.append(list(mints))
        if self.fail:
            raise ApiError("dexscreener", "HTTP 503", 503)
        return {m: list(self.data.get(m, [])) for m in mints}

    async def latest_profiles(self, chain: str = "solana") -> list[str]:
        return list(self.profiles)


class FakePools:
    def __init__(self) -> None:
        self.pools: list[PairSnapshot] = []

    async def new_pools(self, network: str = "solana", page: int = 1) -> list[PairSnapshot]:
        return list(self.pools)


def quote(inp: str, out: str, a_in: int, a_out: int) -> SwapQuote:
    return SwapQuote(
        inp, out, a_in, a_out, 0.1, 50, 10, None, None, None, "iris", ("Raydium",), "r", None, None
    )


class FakeQuotes:
    """Kauf: 1 Lamport -> 1000 Token-Einheiten. Verkauf: Rückgabe = in/1000 * (1 - loss)."""

    def __init__(self, loss_pct: float = 2.0, sellable: bool = True, buyable: bool = True) -> None:
        self.loss_pct, self.sellable, self.buyable = loss_pct, sellable, buyable
        self.calls: list[tuple[str, str, int]] = []

    async def quote(self, input_mint: str, output_mint: str, amount_raw: int) -> SwapQuote | None:
        self.calls.append((input_mint, output_mint, amount_raw))
        if input_mint == SOL:
            return quote(input_mint, output_mint, amount_raw, amount_raw * 1000) if self.buyable else None
        if not self.sellable:
            return None
        back = int(amount_raw / 1000 * (1 - self.loss_pct / 100))
        return quote(input_mint, output_mint, amount_raw, back)


class FakePrices:
    def __init__(self, sol_eur: float = 50.0) -> None:
        self.sol_eur = sol_eur
        self.calls = 0

    async def eur_prices(self, ids: tuple[str, ...] = ("solana",)) -> dict[str, float]:
        self.calls += 1
        return {"solana": self.sol_eur}
