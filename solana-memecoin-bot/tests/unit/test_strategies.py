from __future__ import annotations

from dataclasses import replace
from datetime import UTC, datetime, timedelta

import pytest

from memebot.strategies.bars import BAR, Bar, Tick, atr_pct, ema, swings, to_bars, vwap
from memebot.strategies.base import Context
from memebot.strategies.rules import Breakout, EarlyMomentum, TrendFollowing, default_strategies

T0 = datetime(2026, 1, 5, 12, 0, tzinfo=UTC)
CTX = Context(score=80.0)


def bar(i: int, c: float, *, o: float | None = None, h: float | None = None, lo: float | None = None,
        vol: float = 1000.0, buys: int = 60, sells: int = 40, liq: float = 50_000.0) -> Bar:
    o = c if o is None else o
    return Bar(T0 + BAR * i, o, max(o, c) if h is None else h, min(o, c) if lo is None else lo, c, vol, buys,
               sells, liq)


def test_to_bars_groups_by_5min_and_skips_missing_prices() -> None:
    ticks = [Tick(T0 + timedelta(seconds=s), p, 10.0, 1, 1, 1e4) for s, p in
             [(0, 1.0), (60, 1.2), (120, None), (240, 0.9), (300, 1.1), (330, 1.3)]]
    bars = to_bars(ticks)
    assert len(bars) == 2
    assert (bars[0].open, bars[0].high, bars[0].low, bars[0].close) == (1.0, 1.2, 0.9, 0.9)
    assert bars[1].ts == T0 + BAR and bars[1].close == 1.3


def test_indicators() -> None:
    assert ema([1, 1, 1], 3) == [1, 1, 1]
    assert ema([0, 10], 3)[-1] == pytest.approx(5)
    bars = [bar(i, 100.0, h=101.0, lo=99.0) for i in range(5)]
    assert atr_pct(bars) == pytest.approx(2.0)
    assert vwap(bars) == pytest.approx(100.0)
    highs, lows = swings([1, 2, 5, 2, 1, 0, 1, 2, 3])
    assert highs == [5] and lows == [0]


def momentum_bars() -> list[Bar]:
    b = [bar(i, 1.0 + 0.002 * i, vol=1000) for i in range(6)]
    for k, c in enumerate([1.03, 1.06, 1.10]):
        b.append(bar(6 + k, c, o=b[-1].close, vol=1500 + 600 * k, buys=75, sells=25, h=c * 1.05, lo=c * 0.95))
    return b


def test_early_momentum_fires_and_respects_filters() -> None:
    s = EarlyMomentum()
    sig = s.evaluate(momentum_bars(), CTX)
    assert sig is not None and sig.strategy == "early_momentum"
    assert 30 <= sig.expected_reward_pct <= 80 and sig.atr_pct
    assert s.evaluate(momentum_bars(), Context(score=50.0)) is None             # Score zu niedrig
    assert s.evaluate(momentum_bars(), Context(score=90.0, flags=("preis_sprung",))) is None
    weak = momentum_bars()
    weak[-1] = replace(weak[-1], buys=40, sells=60)
    assert s.evaluate(weak, CTX) is None                                        # Verkaufsdruck
    old = [bar(i, 1.0) for i in range(40)] + momentum_bars()[-4:]
    assert s.evaluate(old, CTX) is None                                         # nicht mehr „früh“


def breakout_bars(vol_last: float = 5000.0) -> list[Bar]:
    b = [bar(i, 1.0 + (0.02 if i % 2 else -0.02), h=1.05, lo=0.95, vol=1000) for i in range(24)]
    b.append(bar(24, 1.08, o=1.0, h=1.09, lo=1.0, vol=vol_last, buys=70, sells=30))
    return b


def test_breakout_requires_volume() -> None:
    s = Breakout()
    assert s.evaluate(breakout_bars(), CTX) is not None
    assert s.evaluate(breakout_bars(vol_last=1200), CTX) is None
    assert s.evaluate(breakout_bars()[:-1] + [bar(24, 1.04, vol=5000)], CTX) is None   # kein Ausbruch


def trend_bars() -> list[Bar]:
    b: list[Bar] = []
    p = 1.0
    for i in range(60):
        p *= 1.01 if i % 6 not in (4, 5) else 0.995       # Aufwärtstrend mit kleinen Rücksetzern
        b.append(bar(i, p, h=p * 1.01, lo=p * 0.99))
    return b


def test_trend_following_entry_after_pullback() -> None:
    s = TrendFollowing()
    bars = trend_bars()
    hits = [i for i in range(48, len(bars)) if s.evaluate(bars[: i + 1], CTX)]
    assert hits, "Trend mit Rücksetzern sollte mindestens ein Signal liefern"
    down = [bar(i, 2.0 * 0.99 ** i) for i in range(60)]
    assert not any(s.evaluate(down[: i + 1], CTX) for i in range(48, 60))


def test_versions_are_stable_and_param_sensitive() -> None:
    a, b = EarlyMomentum(), EarlyMomentum()
    assert a.version == b.version and a.version.startswith("v")
    c = replace(a, params={**a.params, "min_score": 70})
    assert c.version != a.version
    assert {s.name for s in default_strategies({"breakout": True})} == {"breakout"}


def test_strategies_never_see_future() -> None:
    """Signal bei Index i hängt nur von bars[:i+1] ab (Änderung der Zukunft ändert nichts)."""
    bars = momentum_bars()
    future = [bar(len(bars) + k, 0.1) for k in range(10)]
    for s in (EarlyMomentum(), Breakout(), TrendFollowing()):
        assert s.evaluate(bars, CTX) == s.evaluate((bars + future)[: len(bars)], CTX)
