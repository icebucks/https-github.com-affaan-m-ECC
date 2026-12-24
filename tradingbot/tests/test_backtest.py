import copy, pathlib, sys
import numpy as np, pytest, yaml
W = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(W / "src"))
from backtest import Kosten, kaufen_und_halten, max_verlust, simuliere, walk_forward
from risiko import Risiko
from strategie import durchschnitt, im_trend, schwankung
CFG = yaml.safe_load((W / "config.yaml").read_text())


def reihe(c, spanne=0.01):
    c = np.asarray(c, float); o = np.concatenate([[c[0]], c[:-1]])
    return {"eroeffnung": o, "schluss": c, "hoch": np.maximum(o, c) * (1 + spanne), "tief": np.minimum(o, c) * (1 - spanne)}


def zufall(n=1200, seed=1): return reihe(100 * np.exp(np.cumsum(np.random.default_rng(seed).normal(0.0005, 0.03, n))))


def test_durchschnitt_und_atr_von_hand():
    assert np.allclose(durchschnitt([1, 2, 3, 4], 2)[1:], [1.5, 2.5, 3.5])
    assert list(im_trend(np.array([1, 2, 3, 1.]), 2)) == [False, True, True, False]
    assert np.isclose(schwankung(np.array([10, 20.]), np.array([9, 18.]), np.array([9.5, 19.]), 1)[1], 10.5)


def test_kein_blick_in_die_zukunft():
    d = zufall(); x = copy.deepcopy(d)
    for v in x.values(): v[700:] *= np.random.default_rng(9).uniform(0.2, 5, 500)
    a, b = (simuliere(q, 200, 700, 50, 3.0, CFG, 1000.0) for q in (d, x))
    assert np.array_equal(a["konto"], b["konto"]) and len(a["trades"]) > 3


def test_kauf_erst_am_tag_nach_dem_signal():
    c = np.r_[np.full(60, 100.), 110, 111, 112, np.full(5, 113.)]
    r = simuliere(reihe(c), 55, 68, 50, 3.0, CFG, 1000.0)
    assert r["trades"][0]["start"] == 61          # Signal am Schluss von Tag 60


def test_stop_kostet_ein_prozent_und_kurssprung_mehr():
    c = np.r_[np.linspace(100, 130, 80), 128, 60, 60]
    d = reihe(c); d["eroeffnung"][81] = 128        # fällt innerhalb des Tages durch den Stop
    r = simuliere(d, 60, 83, 50, 3.0, CFG, 1000.0); t = r["trades"][0]
    assert t["grund"] == "stop" and t["gewinn"] == pytest.approx(-10, abs=1e-6)
    d["eroeffnung"][81] = 60                       # öffnet schon weit unter dem Stop
    assert simuliere(d, 60, 83, 50, 3.0, CFG, 1000.0)["trades"][0]["gewinn"] < -30


def test_kosten_von_hand_und_doppelt():
    k = Kosten(CFG["kosten"]); assert k.kauf(100) == pytest.approx(100 * 1.0015 * 1.004)
    assert k.verkauf(100, True) == pytest.approx(100 * (1 - .0065) * .996)
    assert Kosten(CFG["kosten"], 2).kauf(100) == pytest.approx(100 * 1.003 * 1.008)
    d = zufall(); assert simuliere(d, 200, 1000, 50, 3., CFG, 1000., 2.)["ende"] < simuliere(d, 200, 1000, 50, 3., CFG, 1000.)["ende"]


def test_geld_geht_auf():
    r = simuliere(zufall(), 200, 1200, 50, 3., CFG, 1000.)
    assert r["ende"] == pytest.approx(1000 + sum(t["gewinn"] for t in r["trades"])) == pytest.approx(r["konto"][-1])


def test_nach_stop_erst_neuer_anlauf():
    r = simuliere(zufall(3000, 4), 200, 3000, 200, 2., CFG, 1000.); c = zufall(3000, 4)["schluss"]; tr = im_trend(c, 200)
    st = [(x, y) for x, y in zip(r["trades"], r["trades"][1:]) if x["grund"] == "stop"]
    assert st and all((~tr[x["ende"]:y["start"]]).any() for x, y in st)


def test_risiko_regeln():
    r = Risiko(CFG["risiko"], 1000.)
    assert r.menge(1000, 1000, 100, 90, 0, 1) == pytest.approx(1.0)
    assert r.menge(1000, 1000, 100, 99.9, 0, 1) == pytest.approx(10.0)      # höchstens das ganze Geld, kein Hebel
    assert r.menge(1000, 1000, 100, 90, 1, 1) == 0                          # kein Nachkaufen
    r.tagesende(960, 1000, 5); assert r.menge(960, 960, 100, 90, 0, 5) == 0 and r.menge(960, 960, 100, 90, 0, 6) > 0
    r.gestoppt = True; assert r.menge(960, 960, 100, 90, 0, 6) == 0


def test_notaus_bei_15_prozent():
    cfg = copy.deepcopy(CFG); cfg["risiko"]["risiko_pro_trade"] = 60.0
    r = simuliere(reihe(np.r_[np.linspace(100, 130, 80), 128, 60, np.linspace(61, 200, 90)]), 60, 170, 50, 4., cfg, 1000.)
    # Danach steigt der Kurs 90 Tage kräftig, trotzdem darf es keinen neuen Trade geben
    assert r["notaus"] == [81] and all(t["ende"] <= 81 for t in r["trades"]) and r["konto"][-1] == r["konto"][21]
    ohne = copy.deepcopy(cfg); ohne["risiko"]["max_gesamtverlust"] = 99.0
    assert len(simuliere(reihe(np.r_[np.linspace(100, 130, 80), 128, 60, np.linspace(61, 200, 90)]), 60, 170, 50, 4., ohne, 1000.)["trades"]) > len(r["trades"])


def test_buy_and_hold_und_max_verlust():
    d = reihe([100, 100, 50, 200]); k = kaufen_und_halten(d, 1, 4, CFG, 1000.); ko = Kosten(CFG["kosten"])
    assert k[-1] == pytest.approx(1000 / ko.kauf(100) * ko.verkauf(200))
    assert max_verlust(np.array([100, 50, 80.]), 100.) == 0.5


def test_walk_forward_nahtlos():
    d = zufall(1700); w = walk_forward(d, CFG); s = w["abschnitte"]
    assert [x["von"] for x in s] == [730, 912, 1094, 1276, 1458] and all(x["ende"] == y["start"] for x, y in zip(s, s[1:]))
    x = copy.deepcopy(d)
    for v in x.values(): v[912:] *= 3
    assert walk_forward(x, CFG)["abschnitte"][0] == s[0]                   # Zukunft ändert ersten Abschnitt nicht


def test_notaus_vergisst_hoechststand_nicht():
    d = reihe(np.r_[np.linspace(100, 130, 80), 128, 100, 100, 100])
    assert not simuliere(d, 60, 84, 50, 3.0, CFG, 1000.)["notaus"]
    assert simuliere(d, 60, 84, 50, 3.0, CFG, 1000., hoechststand=1170.)["notaus"]     # 1000 € sind schon 14,5 % darunter
