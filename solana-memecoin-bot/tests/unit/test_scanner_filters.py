from __future__ import annotations

from dataclasses import replace
from datetime import timedelta

import pytest
from hypothesis import given
from hypothesis import strategies as st
from scanner_fakes import SOL, T0, quiet, snap

from memebot.config.models import Collapse, MinActivity, MinFilter
from memebot.market_data.models import WindowStats
from memebot.scanner import filters as f

MF = MinFilter(min_liquidity_usd=20_000, min_age_min=15, quote_mints=(SOL,))
MA = MinActivity(volume_h1_usd=5_000, txns_h1=50)
COL = Collapse(price_drop_from_peak_pct=90, liquidity_drop_from_peak_pct=80)


def test_good_snapshot_passes_min_filter() -> None:
    assert f.min_filter(snap(), MF, T0) == f.FilterResult(ok=True, reasons=[])


@pytest.mark.parametrize(("change", "reason"), [
    ({"liquidity_usd": None}, "daten:no_liquidity"),
    ({"price_usd": None}, "daten:no_price"),
    ({"price_usd": 0.0}, "daten:nonpositive_price"),
    ({"windows_distinct": False}, "daten:windows_identical"),
    ({"pair_created_at": None}, "daten:no_pair_created_at"),
    ({"liquidity_usd": 2_000_000.0}, "daten:liquidity_exceeds_fdv"),
    ({"quote_mint": "OtherQuote"}, "quote_nicht_erlaubt"),
    ({"liquidity_usd": 19_999.0}, "liquiditaet_zu_gering"),
    ({"pair_created_at": T0 - timedelta(minutes=14)}, "zu_jung"),
])
def test_min_filter_rejects(change: dict[str, object], reason: str) -> None:
    r = f.min_filter(replace(snap(), **change), MF, T0)  # type: ignore[arg-type]
    assert not r.ok and reason in r.reasons


def test_min_filter_reports_all_reasons() -> None:
    r = f.min_filter(snap(liquidity_usd=100.0, quote_mint="X", pair_created_at=T0), MF, T0)
    assert set(r.reasons) == {"liquiditaet_zu_gering", "quote_nicht_erlaubt", "zu_jung"}


def test_negative_values_flagged() -> None:
    s = snap(windows={"h1": WindowStats(buys=-1, sells=3, volume_usd=10)})
    assert "negative_value" in f.plausibility_flags(s)


def test_activity_gate() -> None:
    assert f.has_activity(snap(), MA)
    assert not f.has_activity(quiet(), MA)
    assert not f.has_activity(snap(windows={}), MA)  # unbekannt ist nie „aktiv“
    assert not f.has_activity(snap(windows={"h1": WindowStats(buys=None, sells=None, volume_usd=1e6)}), MA)


def test_is_active_now() -> None:
    assert f.is_active_now(snap())
    assert not f.is_active_now(quiet())


def test_best_pair_prefers_allowed_quote_then_liquidity() -> None:
    a = snap(pair_address="A", liquidity_usd=10_000)
    b = snap(pair_address="B", liquidity_usd=90_000, quote_mint="Other")
    c = snap(pair_address="C", liquidity_usd=30_000)
    assert f.best_pair([a, b, c], (SOL,)) is c
    assert f.best_pair([a, b, c]) is b
    assert f.best_pair([]) is None


def test_best_pair_falls_back_to_volume_without_liquidity() -> None:
    lo = snap(pair_address="L", liquidity_usd=None, windows={"h24": WindowStats(volume_usd=10)})
    hi = snap(pair_address="H", liquidity_usd=None, windows={"h24": WindowStats(volume_usd=99)})
    assert f.best_pair([lo, hi]) is hi


def test_collapse() -> None:
    assert f.collapse_reason(snap(price_usd=0.00009), 0.001, None, COL) == "preis_einbruch"
    assert f.collapse_reason(snap(liquidity_usd=10_000), None, 60_000, COL) == "liquiditaet_einbruch"
    assert f.collapse_reason(snap(), 0.0011, 55_000, COL) is None
    assert f.collapse_reason(snap(), None, None, COL) is None


def test_roundtrip_loss() -> None:
    assert f.roundtrip_loss_pct(1000, 950) == pytest.approx(5.0)
    with pytest.raises(ValueError):
        f.roundtrip_loss_pct(0, 1)


@given(st.integers(1, 10**15), st.integers(0, 10**15))
def test_roundtrip_loss_bounds(a_in: int, back: int) -> None:
    loss = f.roundtrip_loss_pct(a_in, back)
    assert loss <= 100
    assert (loss <= 0) == (back >= a_in)


def test_as_utc_naive() -> None:
    assert f.as_utc(T0.replace(tzinfo=None)) == T0
