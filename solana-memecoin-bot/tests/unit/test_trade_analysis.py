from __future__ import annotations

from datetime import UTC, datetime, timedelta

from memebot.analysis.trades import TradeFacts, analyse

T0 = datetime(2026, 12, 1, 12, tzinfo=UTC)


def facts(**kw: object) -> TradeFacts:
    base = dict(entry_ts=T0, exit_ts=T0 + timedelta(minutes=30), entry_price=1.0, pnl_eur=-2.0, cost_eur=10.0,
                exit_reason="stop_loss", mfe_pct=5.0, mae_pct=-18.0, roundtrip_cost_pct=3.0, score_at_entry=85.0,
                tp1_pct=20.0, path=[(T0 - timedelta(minutes=30), 0.95), (T0, 1.0)], regimes=())
    base.update(kw)
    return TradeFacts(**base)  # type: ignore[arg-type]


def test_stop_too_tight() -> None:
    path = [(T0, 1.0), (T0 + timedelta(minutes=30), 0.82), (T0 + timedelta(minutes=60), 1.15)]
    a = analyse(facts(path=path))
    assert "stop_zu_eng" in a.categories and "Stop" in a.explanation


def test_fomo_weak_signal_and_regime() -> None:
    path = [(T0 - timedelta(minutes=50), 0.5), (T0, 1.0)]
    a = analyse(facts(path=path, score_at_entry=60.0, regimes=[(T0 + timedelta(minutes=10), "RISK_OFF")]))
    assert {"fomo_einstieg", "schwaches_signal", "regime_verschlechtert"} <= set(a.categories)
    assert a.metrics["anstieg_1h_vor_einstieg_pct"] == 100.0


def test_gave_back_and_costs() -> None:
    a = analyse(facts(mfe_pct=25.0, pnl_eur=-0.2, exit_reason="breakeven_stop"))
    assert "gewinn_verschenkt" in a.categories and "kosten_frassen_gewinn" in a.categories


def test_clean_win_sold_too_early_and_forced_exit() -> None:
    assert analyse(facts(pnl_eur=3.0, exit_reason="trailing_stop", mfe_pct=40.0)).categories == ("sauber",)
    path = [(T0, 1.0), (T0 + timedelta(minutes=30), 1.3), (T0 + timedelta(minutes=90), 2.2)]
    assert "zu_frueh_verkauft" in analyse(facts(pnl_eur=3.0, exit_reason="trailing_stop", path=path)).categories
    assert "rug_oder_einbruch" in analyse(facts(exit_reason="sicherheitsalarm:DANGEROUS")).categories
    assert analyse(facts(path=[])).categories == ("verlust_ohne_muster",)
