"""Scoring: Gewichte, fehlende Daten, Datenqualität, Erklärung, Perzentile, Manipulation."""

from __future__ import annotations

from datetime import timedelta

import pytest
from hypothesis import given
from hypothesis import strategies as st
from scanner_fakes import T0

from memebot.scoring.engine import MIN_UNIVERSE, Universe, category, score
from memebot.scoring.features import Features, Point, compute

W = {"momentum": 20, "volume": 15, "liquidity": 15, "buy_sell_ratio": 10, "holder_growth": 10,
     "wallet_analysis": 10, "market_structure": 10, "social": 10}


def pt(i: int, price: float = 1.0, **kw: object) -> Point:
    base = dict(ts=T0 + timedelta(minutes=5 * i), price=price, liquidity=50_000.0, buys_m5=20, sells_m5=10,
                vol_m5=2_000.0, chg_m5=3.0, buys_h1=150, sells_h1=100, vol_h1=12_000.0, chg_h1=15.0,
                windows_distinct=True)
    base.update(kw)
    return Point(**base)  # type: ignore[arg-type]


def rising(n: int = 12) -> list[Point]:
    return [pt(i, price=1.0 + 0.05 * i) for i in range(n)]


def test_full_features_except_social_and_wallet() -> None:
    f = compute(rising(), roundtrip_loss_pct=2.0, holders_now=500, holders_before=400, holders_minutes=60)
    assert set(f.values) == {"momentum", "volume", "liquidity", "buy_sell_ratio", "holder_growth",
                             "market_structure"}
    r = score(f, W)
    assert r.data_quality == pytest.approx(0.80)
    assert r.missing == ["wallet_analysis", "social"]
    assert r.subscores["social"] is None
    assert "keine Daten" in r.explanation["social"][0]
    assert all(r.explanation[c] for c in W)


def test_missing_criterion_contributes_zero() -> None:
    f = compute(rising())
    r = score(f, W)
    present = sum(W[c] for c, s in r.subscores.items() if s is not None)
    assert r.data_quality == present / 100
    assert r.score <= present


def test_identical_windows_disable_momentum_and_volume() -> None:
    f = compute([pt(i, windows_distinct=False) for i in range(3)])
    assert "momentum" not in f.values and "volume" not in f.values
    assert "fenster_identisch" in f.flags


def test_consistency_and_market_structure() -> None:
    f = compute(rising())
    assert f.values["momentum"]["konsistenz"] == 1.0
    ms = f.values["market_structure"]
    assert ms["hoehere_hochs_tiefs"] == 2 and ms["abstand_zum_hoch_pct"] == pytest.approx(0)


def test_holder_growth_needs_20_minutes() -> None:
    assert "holder_growth" not in compute(rising(), holders_now=500, holders_before=400, holders_minutes=10).values
    g = compute(rising(), holders_now=500, holders_before=400, holders_minutes=30).values["holder_growth"]
    assert g["wachstum_pct_pro_h"] == pytest.approx(50.0)


def test_big_trades_halve_volume_score() -> None:
    normal = score(compute(rising()), W)
    pts = rising()
    pts[-1] = pt(11, price=1.55, buys_h1=2, sells_h1=1, vol_h1=12_000.0)
    sus = score(compute(pts), W)
    assert "grosse_einzeltrades" in sus.flags
    assert any("halbiert" in line for line in sus.explanation["volume"])
    assert sus.subscores["volume"] is not None and normal.subscores["volume"] is not None


def test_percentile_used_with_large_universe() -> None:
    feats = [compute([pt(0), pt(1, chg_h1=float(i))]) for i in range(MIN_UNIVERSE + 5)]
    uni = Universe(feats)
    best = score(feats[-1], W, uni)
    worst = score(feats[0], W, uni)
    assert "Perzentil" in best.explanation["momentum"][1]
    assert best.subscores["momentum"] > worst.subscores["momentum"]  # type: ignore[operator]


def test_reference_band_used_with_small_universe() -> None:
    r = score(compute(rising()), W, Universe([compute(rising())]))
    assert "Referenzband" in r.explanation["momentum"][0]


def test_categories() -> None:
    assert [category(x) for x in (95, 85, 75, 60, 10)] == ["sehr stark", "stark", "beobachten", "schwach", "ignorieren"]


def test_without_wallet_and_holders_score_can_never_reach_80() -> None:
    # Ohne Holder-, Wallet- und Social-Daten fehlen 30 Gewichtspunkte -> max. 70 (kein Kandidat).
    r = score(compute(rising(), roundtrip_loss_pct=1.0), W)
    assert r.data_quality == pytest.approx(0.70) and r.score <= 70


@given(st.lists(st.floats(-50, 200), min_size=1, max_size=30), st.floats(-50, 200))
def test_score_bounds(chgs: list[float], last: float) -> None:
    pts = [pt(i, chg_h1=c) for i, c in enumerate(chgs)] + [pt(len(chgs), chg_h1=last)]
    r = score(compute(pts), W)
    assert 0 <= r.score <= 100 and 0 <= r.data_quality <= 1
    assert all(s is None or 0 <= s <= 100 for s in r.subscores.values())


def test_empty() -> None:
    r = score(Features({}, []), W)
    assert r.score == 0 and r.data_quality == 0
