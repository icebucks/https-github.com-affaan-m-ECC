"""Baut einen Bot (Orchestrator) mit Fakes – ohne Netzwerk."""

from __future__ import annotations

import random
from dataclasses import dataclass, field
from datetime import timedelta
from decimal import Decimal
from typing import Any

from scanner_fakes import Clock, FakePairs, FakePools, FakePrices, FakeQuotes
from trading_fakes import Market, Prices, no_sleep

from memebot.analysis.service import TradeAnalyzer
from memebot.app import AppContext
from memebot.database.models import MarketSnapshot, Token
from memebot.execution.paper import EurRates, PaperExecutor
from memebot.learning.service import LearningService
from memebot.runtime.orchestrator import Bot
from memebot.scanner.service import Scanner
from memebot.scoring.service import ScoringService
from memebot.security.service import SecurityService
from memebot.smartmoney.service import SmartMoneyService
from memebot.strategies.bars import Bar
from memebot.strategies.base import Context, Signal
from memebot.trading.engine import TradingEngine


class NoSource:
    async def get_mint_info(self, mint: str) -> None:
        return None

    async def report(self, mint: str) -> None:
        return None

    async def token_security(self, mint: str) -> None:
        return None


@dataclass(frozen=True)
class AlwaysSignal:
    name: str = "early_momentum"
    params: dict[str, float] = field(default_factory=dict)

    @property
    def version(self) -> str:
        return "vfake"

    def evaluate(self, bars: list[Bar], ctx: Context) -> Signal | None:
        return Signal(self.name, self.version, 60.0, 6.0, {"fake": True}) if bars else None


class NoTrades:
    async def trades(self, pool: str, network: str = "solana") -> list[Any]:
        return []


def make_bot(ctx: AppContext, clock: Clock, market: Market | None = None, strategies: Any = None,
             full: bool = False) -> Bot:
    cfg = ctx.config
    paper = cfg.trading.paper.model_copy(update={"simulated_tx_failure_rate": 0.0})
    cfg = cfg.model_copy(update={"trading": cfg.trading.model_copy(update={"paper": paper})})
    pairs = FakePairs()
    rates = EurRates(Prices(), clock)
    ex = PaperExecutor(cfg, market or Market(), rates, sleep=no_sleep, rng=random.Random(1))
    eng = TradingEngine(cfg, ctx.sessions, executor=ex, rates=rates, pairs=pairs, clock=clock)
    eng.regime = "RISK_ON"
    src = NoSource()
    return Bot(
        config=cfg, sessions=ctx.sessions,
        scanner=Scanner(cfg, ctx.sessions, pairs=pairs, pools=FakePools(), quotes=FakeQuotes(), prices=FakePrices(),
                        clock=clock),
        security=SecurityService(cfg, ctx.sessions, rpc=src, rugcheck=src, goplus=src, clock=clock),
        scoring=ScoringService(cfg, ctx.sessions, pairs=pairs, clock=clock),
        engine=eng, strategies=strategies if strategies is not None else [AlwaysSignal()], clock=clock,
        smart=SmartMoneyService(cfg, ctx.sessions, source=NoTrades(), clock=clock) if full else None,
        analyzer=TradeAnalyzer(cfg, ctx.sessions, clock=clock) if full else None,
        learning=LearningService(cfg, ctx.sessions, clock=clock) if full else None,
    )


async def seed_token(ctx: AppContext, clock: Clock, mint: str = "M1", cls: str = "SAFE", risk: int = 4,
                     bars: int = 6, price: float = 0.001) -> None:
    async with ctx.sessions() as s, s.begin():
        s.add(Token(mint=mint, symbol=mint, first_source="test", status="candidate", first_seen_at=clock.t,
                    status_changed_at=clock.t, security_class=cls, risk_score=risk, decimals=6,
                    roundtrip_loss_pct=3.0, last_score=85.0, last_data_quality=0.9))
        for i in range(bars):
            s.add(MarketSnapshot(mint=mint, ts=clock.t - timedelta(minutes=5 * (bars - i)), source="dexscreener",
                                 pair_address=f"P{mint}", price_usd=price, liquidity_usd=200_000.0, vol_m5=1000.0,
                                 buys_m5=5, sells_m5=5, windows_distinct=True, quality_flags=[]))


USDC = Decimal("0.9")
