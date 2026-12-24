import pathlib, sys
import pandas as pd
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))
from laden import TAG
from pruefen import ab_letzter_luecke, fuelle, pruefe, versatz


def k(tage, basis=100.0, versch=0):
    return pd.DataFrame([{"zeit": t * TAG + versch, "eroeffnung": basis + t % 7, "hoch": basis + 9, "tief": basis - 9,
                          "schluss": basis + (t * t) % 7, "volumen": 1} for t in tage])


def test_sauber():
    assert pruefe(k(range(1, 9))) == {"duplikate": 0, "nicht_mitternacht_utc": 0, "fehlende_tage": [], "unlogische_kerzen": 0, "leere_werte": 0}


def test_findet_luecke_duplikat_zeitzone_und_unlogik():
    assert pruefe(k([1, 2, 4]))["fehlende_tage"] == ["1970-01-04"]
    assert pruefe(k([1, 2, 2]))["duplikate"] == 1
    assert pruefe(k([1, 2], versch=3600))["nicht_mitternacht_utc"] == 2
    d = k([1, 2]); d.loc[0, "hoch"] = 50
    assert pruefe(d)["unlogische_kerzen"] == 1


def test_luecke_nur_mit_echten_kursen_gefuellt():
    d = fuelle(k([1, 2, 5, 6]), k([3], basis=200))
    assert list(d.zeit // TAG) == [1, 2, 3, 5, 6]            # Tag 4 fehlt überall und wird nicht erfunden
    assert list(d.quelle) == ["coinbase"] * 2 + ["bitstamp"] + ["coinbase"] * 2
    assert list(ab_letzter_luecke(d).zeit // TAG) == [5, 6]


def test_versatz_erkennt_verschobene_tage():
    a = k(range(1, 60)); b = a.assign(zeit=a.zeit + TAG)
    v = versatz(a, b); assert max(v, key=v.get) != "0"
    v = versatz(a, a); assert max(v, key=v.get) == "0"
