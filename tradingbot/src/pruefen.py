"""Prüft die Rohdaten, füllt Lücken nur mit echten Kursen einer zweiten Börse und trennt die letzten 20 % ab.
Aufruf:  python3 src/pruefen.py      Kurse aus dem gesperrten Teil werden nie ausgegeben, nur Fehlerzahlen."""
import json, pathlib, time
import pandas as pd, yaml
from laden import hole, iso, TAG

W = pathlib.Path(__file__).resolve().parents[1]
CFG = yaml.safe_load((W / "config.yaml").read_text())
KURS = ["eroeffnung", "hoch", "tief", "schluss"]
tag = lambda s: iso(s)[:10]


def roh(q): return pd.read_csv(W / "data" / "roh" / f"{q}.csv")


def pruefe(d):
    """Fehlerliste für eine Kerzentabelle. Überall 0 = sauber."""
    t = d.zeit
    return {"duplikate": int(t.duplicated().sum()),
            "nicht_mitternacht_utc": int((t % TAG != 0).sum()),
            "fehlende_tage": [tag(s) for s in range(int(t.min()) // TAG * TAG, int(t.max()) + 1, TAG) if s not in set(t)],
            "unlogische_kerzen": int(((d.hoch < d[["eroeffnung", "schluss"]].max(axis=1)) |
                                      (d.tief > d[["eroeffnung", "schluss"]].min(axis=1)) | (d.tief <= 0)).sum()),
            "leere_werte": int(d[KURS].isna().sum().sum())}


def fuelle(haupt, ersatz):
    """Fehlende Tage aus der Ersatzquelle, gekennzeichnet. Was auch dort fehlt, wird NICHT geschätzt."""
    haupt = haupt.assign(quelle="coinbase")
    fehlt = pruefe(haupt)["fehlende_tage"]
    neu = ersatz[ersatz.zeit.map(tag).isin(fehlt)].assign(quelle="bitstamp")
    return pd.concat([haupt, neu]).sort_values("zeit").reset_index(drop=True)


def ab_letzter_luecke(d):
    """Beginnt nach der letzten Lücke, die sich nicht füllen ließ."""
    l = d.index[d.zeit.diff() > TAG]
    return d.loc[l[-1]:].reset_index(drop=True) if len(l) else d


def versatz(a, b):
    """Zeitzonentest: Tagesänderungen zweier Börsen müssen bei Versatz 0 am besten zusammenpassen."""
    r, s = (x.set_index("zeit").schluss.pct_change() for x in (a, b))
    return {str(v): round(float(r.corr(s.shift(v))), 3) for v in (-1, 0, 1)}


def kraken_nach_schluss(zeit):
    """Echter erster Handel bei Kraken nach dem Tagesschluss."""
    r = hole(f"https://api.kraken.com/0/public/Trades?pair=XBTEUR&count=1&since={zeit + TAG}")
    time.sleep(1.1)
    return float(r["result"]["XXBTZEUR"][0][0])


def main():
    cb, bs, kr = roh("coinbase"), roh("bitstamp"), roh("kraken")
    d = ab_letzter_luecke(fuelle(cb, bs))
    schnitt = int(len(d) * (1 - CFG["test"]["zurueckgehalten"] / 100))
    ent, gesp = d[:schnitt], d[schnitt:]
    grenze = int(gesp.zeit.iloc[0]); limit = CFG["daten"]["max_abweichung_schluss"]
    j = d.merge(bs, on="zeit", suffixes=("", "_b"))
    ab = {k: (j[k] / j[k + "_b"] - 1) * 100 for k in ("schluss", "hoch", "tief")}
    cache = W / "data" / "roh" / "kraken_stichprobe.json"
    probe = json.loads(cache.read_text()) if cache.exists() else {}
    faelle = []
    for i in j.index[ab["schluss"].abs() > limit]:
        z = int(j.zeit[i])
        if tag(z) not in probe: probe[tag(z)] = kraken_nach_schluss(z)
        k = probe[tag(z)]
        faelle.append({"tag": tag(z), "gesperrt": z >= grenze, "coinbase_zu_kraken": round((j.schluss[i] / k - 1) * 100, 2),
                       "bitstamp_zu_kraken": round((j.schluss_b[i] / k - 1) * 100, 2)})
    cache.write_text(json.dumps(probe, indent=1) + "\n")
    ergebnis = {
        "roh": {q: pruefe(x) for q, x in (("coinbase", cb), ("bitstamp", bs), ("kraken", kr))},
        "fertig": pruefe(d), "aus_bitstamp_ergaenzt": [tag(z) for z in d.zeit[d.quelle == "bitstamp"]],
        "versatz_bitstamp": versatz(cb, bs), "versatz_kraken": versatz(cb, kr),
        "median_abweichung_bitstamp_prozent": {k: round(float(v.abs().median()), 3) for k, v in ab.items()},
        "tage_ueber_limit_je_jahr": {str(y): int(n) for y, n in j[ab["schluss"].abs() > limit].zeit.map(lambda z: iso(z)[:4]).value_counts().sort_index().items()},
        "faelle": faelle,
        "tief_viel_tiefer_als_bitstamp": [(tag(int(z)), round(float(v), 1)) for z, v in zip(j.zeit, ab["tief"]) if v < -5 and z < grenze],
        "hoch_viel_hoeher_als_bitstamp": [(tag(int(z)), round(float(v), 1)) for z, v in zip(j.zeit, ab["hoch"]) if v > 5 and z < grenze],
        "entwicklung": [tag(int(ent.zeit.iloc[0])), tag(int(ent.zeit.iloc[-1])), len(ent)],
        "gesperrt": [tag(grenze), tag(int(gesp.zeit.iloc[-1])), len(gesp)]}
    ent.to_csv(W / "data" / "kurse_entwicklung.csv", index=False)
    (W / "data" / "gesperrt").mkdir(exist_ok=True)
    gesp.to_csv(W / "data" / "gesperrt" / "kurse_gesperrt.csv", index=False)
    (W / "data" / "pruefung.json").write_text(json.dumps(ergebnis, indent=2, ensure_ascii=False) + "\n")
    return ergebnis


if __name__ == "__main__":
    e = main(); f = e.pop("faelle"); print(json.dumps(e, indent=1, ensure_ascii=False))
    o = pd.DataFrame([x for x in f if not x["gesperrt"]])
    print("Fälle gesamt", len(f), "davon gesperrter Teil", sum(x["gesperrt"] for x in f))
    a, b = o.coinbase_zu_kraken.abs(), o.bitstamp_zu_kraken.abs()
    print("Coinbase näher an Kraken:", int((a < b).sum()), "Bitstamp näher:", int((b < a).sum()), "| Coinbase >2% von Kraken:", int((a > 2).sum()), "| größte", a.max())
    print(o[a > 2].to_string())
