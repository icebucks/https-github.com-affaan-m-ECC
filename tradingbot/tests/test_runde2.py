import numpy as np, pytest
from test_backtest import reihe, zufall
from backtest import Kosten, kaufen_und_halten, max_verlust, walk_forward
from runde2 import CFG, bewerte, mischung, ohne_tage, passende_mischung

Z = np.arange(3000) * 86400


def test_mischung_100_prozent_ist_buy_and_hold_und_0_bleibt_bargeld():
    d = zufall()
    assert np.allclose(mischung(d, Z, 10, 900, 1.0, CFG), kaufen_und_halten(d, 10, 900, CFG, 1000.))
    assert np.allclose(mischung(d, Z, 10, 900, 0.0, CFG), 1000)


def test_mischung_ausgleich_von_hand():
    d = reihe(np.r_[np.full(31, 100.), np.full(29, 200.)]); d["eroeffnung"][31] = 200     # Kurs verdoppelt sich zum Monatsersten
    ko = Kosten(CFG["kosten"]); st = 500 / ko.kauf(100); wert = 500 + st * 200; weg = st - wert / 2 / 200
    assert mischung(d, Z, 0, 40, .5, CFG)[31] == pytest.approx(500 + weg * ko.verkauf(200) + (st - weg) * 200)


def test_passende_mischung_trifft_den_verlust():
    d = zufall(); q = passende_mischung(d, Z, 0, 1200, .2, CFG, 1.0)
    assert 0 < q < 1 and max_verlust(mischung(d, Z, 0, 1200, q, CFG), 1000.) == pytest.approx(.2, abs=1e-6)


def test_ohne_tage():
    k = np.array([1100., 2200, 1100]); assert ohne_tage(k, np.array([0, 1, 0], bool)) == pytest.approx(550)


def test_rest_abschnitt_und_bewertung():
    d = zufall(1700); w = walk_forward(d, CFG); assert w["abschnitte"][-1]["bis"] == 1699 and len(w["konto"]) == 970
    r, _ = bewerte(w, d, Z, CFG); assert r["misch_mv"] == pytest.approx(r["bot_mv"], abs=1e-6) or r["misch_anteil"] == 1.0
