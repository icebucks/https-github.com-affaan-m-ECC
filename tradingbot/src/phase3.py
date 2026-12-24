"""Phase 3: der eingefrorene Test. Liest NUR data/kurse_entwicklung.csv.
Der gesperrte Teil wird hier nicht geladen; Kriterium 7 bekommt ein eigenes Programm, falls K1 bis K6 bestehen."""
import csv, json, pathlib
import numpy as np, pandas as pd, yaml
from backtest import kaufen_und_halten, max_verlust, walk_forward
from laden import iso

W = pathlib.Path(__file__).resolve().parents[1]
CFG = yaml.safe_load((W / "config.yaml").read_text())
SP = ["eroeffnung", "hoch", "tief", "schluss"]


def arrays(t): return {s: t[s].to_numpy(float) for s in SP}


def kennzahlen(w, d, faktor=1.0):
    """Bot gegen Buy and Hold über alle Testabschnitte zusammen."""
    st = float(CFG["konto"]["startkapital"]); bh = kaufen_und_halten(d, w["a"], w["e"], CFG, st, faktor)
    r = {"bot_rendite": w["ende"] / st - 1, "bot_max_verlust": max_verlust(w["konto"], st), "bh_rendite": bh[-1] / st - 1,
         "bh_max_verlust": max_verlust(bh, st), "trades": len(w["trades"]), "einsatz_mittel": float(w["einsatz"].mean()),
         "notaus": sum(x["notaus"] for x in w["abschnitte"])}
    r["k1"], r["k2"] = bool(r["bot_rendite"] > r["bh_rendite"]), bool(r["bot_max_verlust"] < r["bh_max_verlust"])
    return r, bh


def gleicher_einsatz(d, a, e, anteil):
    """Zur Information: dauerhaft gleicher Bitcoin-Anteil wie der Bot im Schnitt, ohne Kosten gerechnet (zugunsten der Vergleichsgröße)."""
    c = d["schluss"][a:e]; r = np.r_[c[0] / d["eroeffnung"][a] - 1, c[1:] / c[:-1] - 1]
    return np.cumprod(1 + anteil * r) * CFG["konto"]["startkapital"]


def steuer(trades, zeit):
    """GROBE Schätzung § 23 EStG: je Kalenderjahr, Freigrenze (bis 2023: 600 €), persönlicher Satz. Verlustvortrag vereinfacht weggelassen."""
    s, jahre = CFG["steuer"], {}
    for t in trades:
        if t["ende"] - t["start"] <= s["steuerfrei_nach_tagen"]:
            j = iso(int(zeit[t["ende"]]))[:4]; jahre[j] = jahre.get(j, 0) + t["gewinn"]
    return sum(g * s["persoenlicher_satz"] / 100 for j, g in jahre.items() if g >= (s["freigrenze_pro_jahr"] if j >= "2024" else s["freigrenze_bis_2023"])), jahre


def alles(t, protokoll, name):
    d, zeit = arrays(t), t.zeit.to_numpy()
    basis = walk_forward(d, CFG, protokoll=protokoll, lauf=name); kb, bh = kennzahlen(basis, d)
    p = CFG["test"]["parameter_abweichung"] / 100; fk = CFG["kriterien"]["k4_k1_k2_bei_kostenfaktor"]
    laeufe = {"basis": kb, "kosten_doppelt": kennzahlen(walk_forward(d, CFG, fk, protokoll=protokoll, lauf=name + "/kosten_doppelt"), d, fk)[0]}
    for l, nf, kf in (("tage-20%", 1 - p, 1), ("tage+20%", 1 + p, 1), ("stop-20%", 1, 1 - p), ("stop+20%", 1, 1 + p)):
        laeufe[l] = kennzahlen(walk_forward(d, CFG, 1.0, nf, kf, protokoll, f"{name}/{l}"), d)[0]
    g = sorted((x["gewinn"] for x in basis["trades"]), reverse=True); m = CFG["kriterien"]["k3_k1_auch_ohne_beste_trades"]
    st = CFG["konto"]["startkapital"]; ohne = (basis["ende"] - sum(max(x, 0) for x in g[:m])) / st - 1
    ok = lambda r: r["k1"] and r["k2"]
    krit = {"K1": kb["k1"], "K2": kb["k2"], "K3": bool(ohne > kb["bh_rendite"]), "K4": ok(laeufe["kosten_doppelt"]),
            "K5": all(ok(laeufe[x]) for x in laeufe if "%" in x), "K6": kb["trades"] >= CFG["kriterien"]["k6_mindestanzahl_trades"]}
    krit["K7"] = "offen" if all(krit.values()) else "nicht geprüft (K1–K6 nicht alle erfüllt), Daten bleiben gesperrt"
    ab = []
    for x in basis["abschnitte"]:
        i, j = x["von"] - basis["a"], x["bis"] - basis["a"]; v = bh[i - 1] if i else st
        ab.append({"von": iso(int(zeit[x["von"]]))[:10], "bis": iso(int(zeit[x["bis"]]))[:10], "tage_n": x["n"], "stop_k": x["k"], "trades": x["trades"],
                   "bot": x["ende"] / x["start"] - 1, "bot_max_verlust": x["max_verlust"], "bh": bh[j] / v - 1, "bh_max_verlust": max_verlust(bh[i:j + 1], v), "notaus": x["notaus"]})
    ge = gleicher_einsatz(d, basis["a"], basis["e"], kb["einsatz_mittel"]); steu, jahre = steuer(basis["trades"], zeit)
    gr = [x["grund"] for x in basis["trades"]]
    info = {"ohne_beste_trades": ohne, "beste_trades_eur": g[:3], "schlechteste_trades_eur": g[-3:], "gewinner": sum(x > 0 for x in g),
            "summe_kosten_hinweis": {"gruende": {x: gr.count(x) for x in set(gr)}},
            "gleicher_einsatz_rendite": ge[-1] / st - 1, "gleicher_einsatz_max_verlust": max_verlust(ge, st),
            "rendite_pro_verlust": {"bot": kb["bot_rendite"] / kb["bot_max_verlust"], "bh": kb["bh_rendite"] / kb["bh_max_verlust"], "gleicher_einsatz": (ge[-1] / st - 1) / max_verlust(ge, st)},
            "steuer_bot_eur": steu, "gewinn_je_jahr_eur": jahre, "steuer_buy_and_hold_eur": 0.0,
            "zeitraum": [ab[0]["von"], ab[-1]["bis"]], "einsatz_max": float(basis["einsatz"].max())}
    return {"kriterien": krit, "laeufe": laeufe, "abschnitte": ab, "info": info}


if __name__ == "__main__":
    ent = pd.read_csv(W / "data" / "kurse_entwicklung.csv")
    bs = pd.read_csv(W / "data" / "roh" / "bitstamp.csv", nrows=int((ent.zeit.iloc[-1] - 1460764800) // 86400 + 1))   # ab 16.04.2016, endet mit dem Entwicklungsteil
    assert bs.zeit.iloc[-1] == ent.zeit.iloc[-1]
    b = ent[SP + ["zeit"]].merge(bs[["zeit"] + SP], on="zeit", how="left", suffixes=("", "_b"))   # Bitstamp, davor (vor 04/2016) Coinbase; nur Entwicklungstage
    for s in SP: b[s] = b[s + "_b"].fillna(b[s])
    prot = []; e = {"coinbase": alles(ent, prot, "coinbase"), "bitstamp_gegenprobe": alles(b, prot, "bitstamp")}
    (W / "reports").mkdir(exist_ok=True)
    with (W / "reports" / "varianten.csv").open("w", newline="") as h:
        w = csv.DictWriter(h, list(prot[0])); w.writeheader(); w.writerows(prot)
    (W / "reports" / "phase3.json").write_text(json.dumps(e, indent=1, ensure_ascii=False, default=lambda z: z.item()) + "\n")
    print("Varianten protokolliert:", len(prot))
    for q, x in e.items():
        print("=====", q); print(x["kriterien"])
        print(pd.DataFrame(x["laeufe"]).T.to_string()); print(pd.DataFrame(x["abschnitte"]).round(3).to_string()); print(json.dumps(x["info"], indent=0, ensure_ascii=False, default=lambda z: z.item()))
