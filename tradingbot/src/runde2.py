"""Runde 2 nach PLAN_RUNDE2.md. Liest NUR Kurse aus dem Entwicklungsteil. Aufruf: python3 src/runde2.py"""
import csv, json, pathlib
import numpy as np, pandas as pd, yaml
from backtest import Kosten, kaufen_und_halten, max_verlust, walk_forward
from laden import iso
from phase3 import SP, arrays

W = pathlib.Path(__file__).resolve().parents[1]
CFG = yaml.safe_load((W / "config_runde2.yaml").read_text())
START = float(CFG["konto"]["startkapital"])


def mischung(d, zeit, a, e, anteil, cfg, faktor=1.0):
    """Fester Bitcoin-Anteil, zur Eröffnung am Monatsersten ausgeglichen, am Ende verkauft."""
    ko, geld, st, konto = Kosten(cfg["kosten"], faktor), START, 0.0, []
    for i in range(a, e):
        o = d["eroeffnung"][i]
        if i == a or iso(int(zeit[i]))[8:10] == "01":
            diff = anteil * (geld + st * o) - st * o                  # in Euro zum Marktpreis
            if diff > 0: g = min(diff, geld); st += g / ko.kauf(o); geld -= g
            else: st += diff / o; geld += -diff / o * ko.verkauf(o)
        konto.append(geld + st * d["schluss"][i])
    konto[-1] = geld + st * ko.verkauf(d["schluss"][e - 1])
    return np.array(konto)


def passende_mischung(d, zeit, a, e, ziel, cfg, faktor):
    """Anteil suchen, bei dem die Mischung denselben größten Verlust hat wie der Bot."""
    if max_verlust(mischung(d, zeit, a, e, 1.0, cfg, faktor), START) <= ziel: return 1.0
    u, o = 0.0, 1.0
    for _ in range(40):
        m = (u + o) / 2
        if max_verlust(mischung(d, zeit, a, e, m, cfg, faktor), START) < ziel: u = m
        else: o = m
    return u


def ohne_tage(konto, weg):
    """Endstand, wenn die Tage in weg gestrichen werden."""
    r = konto / np.r_[START, konto[:-1]]
    return float(START * np.prod(r[~weg]))


def bewerte(w, d, zeit, cfg, faktor=1.0):
    K, a, e = cfg["kriterien"], w["a"], w["e"]; jahre = (e - a) / 365.25
    pa = lambda x: (x / START) ** (1 / jahre) - 1
    bh = kaufen_und_halten(d, a, e, cfg, START, faktor); mv, mvb = max_verlust(w["konto"], START), max_verlust(bh, START)
    q = passende_mischung(d, zeit, a, e, mv, cfg, faktor); mi = mischung(d, zeit, a, e, q, cfg, faktor)
    vor = np.r_[START, w["konto"][:-1]]; m = K["k4_k3_ohne_zeitraeume_der_besten_trades"]
    beste = sorted(w["trades"], key=lambda t: t["gewinn"] / vor[t["start"] - a], reverse=True)[:m]
    weg = np.zeros(e - a, bool)
    for t in beste: weg[t["start"] - a:t["ende"] - a + 1] = True
    r = {"bot_ende": w["ende"], "bh_ende": float(bh[-1]), "misch_ende": float(mi[-1]), "misch_anteil": q,
         "bot_pa": pa(w["ende"]), "bh_pa": pa(bh[-1]), "misch_pa": pa(mi[-1]), "bot_mv": mv, "bh_mv": mvb, "misch_mv": max_verlust(mi, START),
         "trades": len(w["trades"]), "einsatz": float(w["einsatz"].mean()), "notaus": sum(x["notaus"] for x in w["abschnitte"]),
         "bot_ohne_beste": ohne_tage(w["konto"], weg), "misch_ohne_beste": ohne_tage(mi, weg), "beste": [[iso(int(zeit[t["start"]]))[:10], iso(int(zeit[t["ende"]]))[:10], t["gewinn"] / vor[t["start"] - a]] for t in beste]}
    r["k1"] = bool(mv <= K["k1_max_verlust_anteil_von_buy_and_hold"] * mvb)
    r["k2"] = bool(r["bot_pa"] >= K["k2_jahresrendite_anteil_von_buy_and_hold"] * r["bh_pa"])
    r["k3"] = bool(w["ende"] > mi[-1]); r["k4"] = bool(r["bot_ohne_beste"] > r["misch_ohne_beste"])
    return r, bh


def alles(t, prot, name, cfg=CFG):
    d, zeit = arrays(t), t.zeit.to_numpy(); p = cfg["test"]["parameter_abweichung"] / 100; K = cfg["kriterien"]; fk = K["k5_k1_bis_k3_bei_kostenfaktor"]
    L, basis = {}, None
    for l, f, nf, kf in (("basis", 1, 1, 1), ("kosten_doppelt", fk, 1, 1), ("tage-20%", 1, 1 - p, 1), ("tage+20%", 1, 1 + p, 1), ("stop-20%", 1, 1, 1 - p), ("stop+20%", 1, 1, 1 + p)):
        w = walk_forward(d, cfg, f, nf, kf, prot, f"{name}/{l}"); L[l], bh = bewerte(w, d, zeit, cfg, f)
        if l == "basis": basis, bhb = w, bh
    ok = lambda r: r["k1"] and r["k2"] and r["k3"]
    b = L["basis"]
    krit = {"K1": b["k1"], "K2": b["k2"], "K3": b["k3"], "K4": b["k4"], "K5": ok(L["kosten_doppelt"]), "K6": all(ok(L[x]) for x in L if "%" in x),
            "K7": b["trades"] >= K["k7_mindestanzahl_trades"] and not any(x["notaus"] for x in L.values())}
    ab, a = [], basis["a"]
    for x in basis["abschnitte"]:
        i, j = x["von"] - a, x["bis"] - a; v = bhb[i - 1] if i else START
        ab.append({"von": iso(int(zeit[x["von"]]))[:10], "bis": iso(int(zeit[x["bis"]]))[:10], "tage_n": x["n"], "stop_k": x["k"], "trades": x["trades"], "bot": x["ende"] / x["start"] - 1,
                   "bot_mv": x["max_verlust"], "bh": bhb[j] / v - 1, "bh_mv": max_verlust(bhb[i:j + 1], v)})
    s, J = cfg["steuer"], {}
    for t_ in basis["trades"]: y = iso(int(zeit[t_["ende"]]))[:4]; J[y] = J.get(y, 0) + t_["gewinn"]
    st = sum(g * s["persoenlicher_satz"] / 100 for y, g in J.items() if g >= (s["freigrenze_pro_jahr"] if y >= "2024" else s["freigrenze_bis_2023"]))
    g = sorted((x["gewinn"] for x in basis["trades"]), reverse=True)
    return {"kriterien": krit, "bestanden_k1_bis_k7": all(krit.values()), "laeufe": L, "abschnitte": ab, "steuer_bot_eur_schaetzung": st, "gewinn_je_jahr": J,
            "gewinner": sum(x > 0 for x in g), "info_alte_k3_bot_ohne_2_beste_eur": basis["ende"] - sum(g[:2])}


def kurse():
    ent = pd.read_csv(W / "data" / "kurse_entwicklung.csv"); letzter = int(ent.zeit.iloc[-1])
    bs = pd.read_csv(W / "data" / "roh" / "bitstamp.csv", nrows=(letzter - 1460764800) // 86400 + 1); assert bs.zeit.iloc[-1] == letzter
    b = ent[SP + ["zeit"]].merge(bs[["zeit"] + SP], on="zeit", how="left", suffixes=("", "_b"))
    for s in SP: b[s] = b[s + "_b"].fillna(b[s])
    return ent, b


if __name__ == "__main__":
    ent, b = kurse(); prot = []; e = {"coinbase": alles(ent, prot, "r2/coinbase"), "bitstamp_gegenprobe": alles(b, prot, "r2/bitstamp")}
    with (W / "reports" / "varianten_runde2.csv").open("w", newline="") as h:
        w = csv.DictWriter(h, list(prot[0])); w.writeheader(); w.writerows(prot)
    (W / "reports" / "runde2.json").write_text(json.dumps(e, indent=1, ensure_ascii=False, default=lambda z: z.item()) + "\n")
    print("Varianten protokolliert:", len(prot))
    for q, x in e.items():
        print("=====", q, x["kriterien"], "bestanden K1-K7:", x["bestanden_k1_bis_k7"])
        print(pd.DataFrame(x["laeufe"]).drop(index="beste").T.astype(float).round(3).T.to_string()); print(x["laeufe"]["basis"]["beste"])
        print(pd.DataFrame(x["abschnitte"]).round(3).to_string()); print({k: v for k, v in x.items() if k not in ("laeufe", "abschnitte", "kriterien")})
