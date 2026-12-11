from __future__ import annotations

import json
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
from scanner_fakes import Clock
from sqlalchemy import func, select

from memebot.app import AppContext
from memebot.config import load_config
from memebot.database.models import MarketSnapshot, Token, WalletStat, WalletTrade
from memebot.market_data.geckoterminal import parse_trade
from memebot.market_data.models import PoolTrade
from memebot.smartmoney.scoring import Stat, WTrade, is_smart, outcome, token_signal, wallet_stats
from memebot.smartmoney.service import SmartMoneyService

FIX = Path(__file__).resolve().parents[1] / "fixtures" / "geckoterminal_trades.json"
CFG = load_config(Path(__file__).resolve().parents[2] / "config").strategies.smart_money
T0 = datetime(2026, 12, 1, 12, tzinfo=UTC)
H = timedelta(minutes=CFG.horizon_min)


def test_parse_real_fixture() -> None:
    data = json.loads(FIX.read_text(encoding="utf-8"))["data"]
    trades = [t for t in (parse_trade(x) for x in data) if t]
    assert len(trades) >= 20
    for t in trades:
        assert t.kind in ("buy", "sell") and t.price_usd > 0 and t.usd > 0 and len(t.wallet) >= 32
        assert t.mint != "So11111111111111111111111111111111111111112"     # Token-Seite, nicht SOL
    anomalous = dict(data[0])
    anomalous["attributes"] = {**data[0]["attributes"], "is_anomalous": True}
    assert parse_trade(anomalous) is None


def test_outcome_first_touch() -> None:
    path = [(T0 + timedelta(minutes=m), p) for m, p in [(1, 1.2), (5, 0.4), (10, 2.0)]]
    assert outcome(T0, 1.0, path, H, 50, -50)[0] == "miss"        # -60 % kam zuerst
    path2 = [(T0 + timedelta(minutes=m), p) for m, p in [(1, 1.2), (5, 1.6), (10, 0.3)]]
    assert outcome(T0, 1.0, path2, H, 50, -50)[0] == "hit"
    assert outcome(T0, 1.0, [(T0 + timedelta(minutes=3), 1.1)], H, 50, -50) == ("neutral", pytest.approx(10))
    assert outcome(T0, 1.0, [(T0 + H + timedelta(minutes=1), 3.0)], H, 50, -50) is None


def make_wallet(w: str, results: list[str]) -> tuple[list[WTrade], dict[str, list[tuple[datetime, float]]]]:
    trades, paths = [], {}
    for i, r in enumerate(results):
        m = f"{w}-T{i}"
        ts = T0 + timedelta(hours=3 * i)
        trades.append(WTrade(ts, w, m, "buy", 100, 1.0))
        paths[m] = [(ts + timedelta(minutes=10), {"hit": 2.0, "miss": 0.3, "neutral": 1.1}[r])]
    return trades, paths


def test_wallet_scores_shrinkage_and_smart_threshold() -> None:
    t1, p1 = make_wallet("A", ["hit"] * 5)
    t2, p2 = make_wallet("B", ["hit", "hit", "hit"])
    t3, p3 = make_wallet("C", ["miss"] * 5)
    now = T0 + timedelta(days=3)
    st = wallet_stats(t1 + t2 + t3, {**p1, **p2, **p3}, now, CFG)
    assert st["A"].score == pytest.approx(100 * 6 / 9, abs=0.1) and is_smart(st["A"], CFG)
    assert not is_smart(st["B"], CFG)                    # zu wenige Tokens, egal wie gut
    assert st["C"].score == pytest.approx(100 * 1 / 9, abs=0.1) and not is_smart(st["C"], CFG)
    fresh = wallet_stats(t1, p1, T0 + timedelta(minutes=30), CFG)
    assert fresh["A"].tokens == 0 and fresh["A"].score == 25.0   # Fenster nicht abgeschlossen


def test_bots_are_excluded() -> None:
    trades = [WTrade(T0 + timedelta(seconds=10 * i), "BOT", f"M{i % 3}", "buy" if i % 2 else "sell", 10, 1.0)
              for i in range(500)]
    st = wallet_stats(trades, {}, T0 + timedelta(days=1), CFG)["BOT"]
    assert st.is_bot and st.score == 0.0


def test_token_signal_counts_only_smart_net_buyers() -> None:
    smart = Stat("S", 5, 5, 0, 100.0, 3.0, False, 66.7)
    dumb = Stat("D", 5, 0, 5, -60.0, 3.0, False, 11.1)
    recent = [WTrade(T0, "S", "M", "buy", 100, 1), WTrade(T0, "D", "M", "buy", 500, 1),
              WTrade(T0, "S2", "M", "buy", 100, 1)]
    assert token_signal(recent, {"S": smart, "D": dumb}, CFG) == pytest.approx(0.667)
    sold = recent + [WTrade(T0, "S", "M", "sell", 150, 1)]
    assert token_signal(sold, {"S": smart, "D": dumb}, CFG) == 0.0


class FakeTrades:
    def __init__(self, trades: list[PoolTrade]) -> None:
        self.trades_ = trades
        self.calls: list[str] = []

    async def trades(self, pool: str, network: str = "solana") -> list[PoolTrade]:
        self.calls.append(pool)
        return list(self.trades_)


async def test_service_poll_dedup_and_token_value(ctx: AppContext) -> None:
    clock = Clock(T0)
    async with ctx.sessions() as s, s.begin():
        s.add(Token(mint="M", symbol="M", first_source="t", status="candidate", first_seen_at=T0,
                    status_changed_at=T0))
        s.add(MarketSnapshot(mint="M", ts=T0, source="dexscreener", pair_address="POOL", price_usd=1.0,
                             windows_distinct=True, quality_flags=[]))
    trades = [PoolTrade(T0 - timedelta(minutes=5), "tx1", "W1", "buy", "M", 10, 10, 1.0),
              PoolTrade(T0 - timedelta(minutes=4), "tx2", "W2", "sell", "M", 5, 5, 1.0),
              PoolTrade(T0 - timedelta(minutes=4), "txX", "W3", "buy", "OTHER", 5, 5, 1.0)]
    src = FakeTrades(trades)
    svc = SmartMoneyService(ctx.config, ctx.sessions, source=src, clock=clock)
    assert await svc.poll() == 2 and src.calls == ["POOL"]
    assert await svc.poll() == 0                                   # doppelt -> ignoriert
    assert await svc.recompute() == 2
    async with ctx.sessions() as s:
        assert (await s.execute(select(func.count()).select_from(WalletTrade))).scalar_one() == 2
        assert (await s.execute(select(func.count()).select_from(WalletStat))).scalar_one() == 2
    assert await svc.token_value("M") == 0.0                       # Daten da, aber keine smarten Käufer
    assert await svc.token_value("UNBEKANNT") is None              # keine Daten -> fehlt (nicht „gut“)
    clock.advance(hours=3)
    assert await svc.token_value("M") is None                      # veraltet


async def test_poll_tolerates_single_pool_errors_but_reports_total_failure(ctx: AppContext) -> None:
    import pytest

    from memebot.market_data.http import ApiError

    clock = Clock(T0)
    async with ctx.sessions() as s, s.begin():
        for m in ("A", "B"):
            s.add(Token(mint=m, symbol=m, first_source="t", status="candidate", first_seen_at=T0,
                        status_changed_at=T0))
            s.add(MarketSnapshot(mint=m, ts=T0, source="dexscreener", pair_address=f"P{m}", price_usd=1.0,
                                 windows_distinct=True, quality_flags=[]))

    class Flaky:
        def __init__(self, bad: set[str]) -> None:
            self.bad = bad

        async def trades(self, pool: str, network: str = "solana") -> list[PoolTrade]:
            if pool in self.bad:
                raise ApiError("geckoterminal", "HTTP 429", 429)
            return [PoolTrade(T0 - timedelta(minutes=1), f"tx{pool}", "W", "buy", pool[1:], 1, 1, 1.0)]

    svc = SmartMoneyService(ctx.config, ctx.sessions, source=Flaky({"PA"}), clock=clock)
    assert await svc.poll() == 1                                   # B kommt trotz Fehler bei A durch
    svc_all_bad = SmartMoneyService(ctx.config, ctx.sessions, source=Flaky({"PA", "PB"}), clock=clock)
    with pytest.raises(ApiError):                                  # alles kaputt → nicht verschweigen
        await svc_all_bad.poll()
