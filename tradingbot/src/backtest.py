"""Rechenkern. Reihenfolge je Tag: Eröffnung (Orders vom Vortagssignal) -> Stop/Notaus im Tagesverlauf -> Schluss (neues Signal)."""
import numpy as np
from risiko import Risiko
from strategie import im_trend, schwankung


class Kosten:
    def __init__(self, k, faktor=1.0):
        f = faktor / 100
        self.fee, self.rutsch, self.stop = k["gebuehr"] * f, (k["spread"] + k["slippage"]) * f, k["slippage_stop"] * f
        assert k["finanzierung"] == 0, "Finanzierungskosten sind nur bei Hebel nötig"

    def kauf(self, p): return p * (1 + self.rutsch) * (1 + self.fee)                       # Kosten je Stück
    def verkauf(self, p, stop=False): return p * (1 - self.rutsch - (self.stop if stop else 0)) * (1 - self.fee)


def simuliere(d, a, e, n, k, cfg, kapital, faktor=1.0, hoechststand=None):
    """Handelt an den Tagen a..e-1 (Positionen in den Arrays d). Offenes wird zum letzten Schluss verkauft.
    hoechststand: höchster Kontostand aus früheren Abschnitten, damit der Notaus ihn nicht vergisst."""
    o, h, l, c = d["eroeffnung"], d["hoch"], d["tief"], d["schluss"]
    trend, atr = im_trend(c, n), schwankung(h, l, c, cfg["strategie"]["atr_tage"])
    ko, ri = Kosten(cfg["kosten"], faktor), Risiko(cfg["risiko"], max(kapital, hoechststand or 0.0))
    geld, stueck, stop, warten, gestern = kapital, 0.0, 0.0, False, kapital
    trades, konto, einsatz, notaus = [], [], [], []

    def raus(i, preis, grund, ist_stop=False):
        nonlocal geld, stueck
        erl = stueck * ko.verkauf(preis, ist_stop)
        geld += erl
        trades[-1].update(ende=i, erloes=erl, gewinn=erl - trades[-1]["kosten"], grund=grund)
        stueck = 0.0

    for i in range(a, e):
        # 1) Eröffnung: nur das Signal vom Vortag zählt
        s = i - 1
        if s >= 0 and stueck and not trend[s]: raus(i, o[i], "signal")
        elif s >= 0 and not stueck and trend[s] and not warten and not np.isnan(atr[s]):
            sl = o[i] - k * atr[s]
            m = ri.menge(geld, geld, ko.kauf(o[i]), ko.verkauf(sl, True), 0, i)
            if m > 0:
                stueck, stop = m, sl
                trades.append({"start": i, "kosten": m * ko.kauf(o[i]), "stop": sl}); geld -= m * ko.kauf(o[i])
        # 2) Tagesverlauf: im Zweifel wurde der Stop erreicht; Kurssprung -> schlechterer Kurs
        if stueck:
            notpreis = (ri.notaus_grenze() - geld) / stueck
            if l[i] <= max(stop, notpreis):
                ist_not = notpreis > stop
                raus(i, min(o[i], max(stop, notpreis)), "notaus" if ist_not else "stop", True); warten = True
                if ist_not: ri.gestoppt = True; notaus.append(i)
        # 3) Schluss
        if i == e - 1 and stueck: raus(i, c[i], "abschnittsende")
        wert = geld + stueck * c[i]
        konto.append(wert); einsatz.append(stueck * c[i] / wert)
        if wert < ri.notaus_grenze() and not ri.gestoppt:
            if stueck: raus(i, c[i], "notaus", True); konto[-1] = geld
            ri.gestoppt = True; notaus.append(i)
        ri.tagesende(konto[-1], gestern, i); gestern = konto[-1]
        if not trend[i]: warten = False
    return {"konto": np.array(konto), "trades": trades, "einsatz": np.array(einsatz), "notaus": notaus, "ende": geld, "hoechststand": ri.hoechststand}


def kaufen_und_halten(d, a, e, cfg, kapital, faktor=1.0):
    ko = Kosten(cfg["kosten"], faktor)
    st = kapital / ko.kauf(d["eroeffnung"][a])
    k = st * d["schluss"][a:e].copy(); k[-1] = st * ko.verkauf(d["schluss"][e - 1])
    return k


def max_verlust(konto, start):
    k = np.concatenate([[start], konto])
    return float((1 - k / np.maximum.accumulate(k)).max())


def walk_forward(d, cfg, faktor=1.0, n_f=1.0, k_f=1.0, protokoll=None, lauf="basis"):
    """Einstellen auf 730 Tagen, testen auf den nächsten 182, weiterrücken. Nur volle Testabschnitte."""
    T, S = cfg["test"], cfg["strategie"]
    ein, tes, N = T["einstellen_tage"], T["testen_tage"], len(d["schluss"])
    geld, konto, einsatz, trades, absch = float(cfg["konto"]["startkapital"]), [], [], [], []
    hoch = geld
    a = ein
    while a + tes <= N or (T.get("rest_abschnitt") and a < N):
        tes = min(tes, N - a)
        best = None
        for n in S["durchschnitt_tage"]:
            for k in S["stop_faktor"]:
                r = simuliere(d, a - ein, a, n, k, cfg, 1000.0, faktor)
                ren, mv = r["ende"] / 1000 - 1, max_verlust(r["konto"], 1000.0)
                punkte = ren / mv if mv > 0 else 0.0
                if ren < 0 and T.get("auswahl_bei_verlust") == "hoechste_rendite": punkte = ren
                if protokoll is not None:
                    protokoll.append({"lauf": lauf, "art": "einstellen", "von": a - ein, "bis": a - 1, "tage_n": n, "stop_k": k,
                                      "rendite": ren, "max_verlust": mv, "trades": len(r["trades"]), "punkte": punkte})
                if best is None or punkte > best[0]: best = (punkte, n, k)
        n, k = int(round(best[1] * n_f)), best[2] * k_f
        r = simuliere(d, a, a + tes, n, k, cfg, geld, faktor, hoch)
        # Nach einem Notaus startet im nächsten Abschnitt alles neu (Annahme: Freigabe durch den Nutzer), auch der Höchststand
        hoch = r["ende"] if r["notaus"] else r["hoechststand"]
        absch.append({"von": a, "bis": a + tes - 1, "n": n, "k": k, "start": geld, "ende": r["ende"], "trades": len(r["trades"]),
                      "max_verlust": max_verlust(r["konto"], geld), "notaus": len(r["notaus"])})
        if protokoll is not None:
            protokoll.append({"lauf": lauf, "art": "test", "von": a, "bis": a + tes - 1, "tage_n": n, "stop_k": k, "rendite": r["ende"] / geld - 1,
                              "max_verlust": absch[-1]["max_verlust"], "trades": len(r["trades"]), "punkte": ""})
        geld = r["ende"]; konto += list(r["konto"]); einsatz += list(r["einsatz"]); trades += r["trades"]; a += tes
    return {"konto": np.array(konto), "einsatz": np.array(einsatz), "trades": trades, "abschnitte": absch, "ende": geld, "a": ein, "e": a}
