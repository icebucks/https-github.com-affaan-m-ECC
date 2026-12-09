"""Gemeinsamer Kern: Kursdaten, Indikatoren, Signalregeln und Positionslogik.

Live-Bot (signalbot.py) und Backtest (backtest.py) benutzen exakt dieselben Regeln.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import pandas as pd
import requests

KRAKEN_URL = "https://api.kraken.com/0/public/OHLC"
# Kraken nennt manche Coins anders als Revolut X
KRAKEN_NAMEN = {"BTC": "XBT", "DOGE": "XDG"}

HIER = Path(__file__).resolve().parent


def lade_config(pfad: Path | None = None) -> dict:
    return json.loads((pfad or HIER / "config.json").read_text(encoding="utf-8"))


# ---------------------------------------------------------------- Kursdaten
def lade_kerzen(coin: str, waehrung: str, minuten: int) -> pd.DataFrame:
    """Holt bis zu 720 Kerzen von Kraken. Die letzte, noch offene Kerze wird entfernt."""
    paar = KRAKEN_NAMEN.get(coin, coin) + waehrung
    r = requests.get(KRAKEN_URL, params={"pair": paar, "interval": minuten}, timeout=20)
    r.raise_for_status()
    daten = r.json()
    if daten.get("error"):
        raise RuntimeError(f"Kraken: {', '.join(daten['error'])} ({paar})")
    reihen = next(v for k, v in daten["result"].items() if k != "last")
    df = pd.DataFrame(reihen, columns=["zeit", "open", "high", "low", "close", "vwap", "volume", "anzahl"])
    df["zeit"] = pd.to_datetime(df["zeit"].astype("int64"), unit="s", utc=True)
    for spalte in ("open", "high", "low", "close", "volume"):
        df[spalte] = df[spalte].astype(float)
    df = df[["zeit", "open", "high", "low", "close", "volume"]].set_index("zeit")
    return df.iloc[:-1]  # offene Kerze weg: Signale nur auf geschlossenen Kerzen


# ---------------------------------------------------------------- Indikatoren
def ema(s: pd.Series, n: int) -> pd.Series:
    return s.ewm(span=n, adjust=False).mean()


def sma(s: pd.Series, n: int) -> pd.Series:
    return s.rolling(n).mean()


def rsi(s: pd.Series, n: int = 14) -> pd.Series:
    diff = s.diff()
    gewinn = diff.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean()
    verlust = (-diff.clip(upper=0)).ewm(alpha=1 / n, adjust=False).mean()
    return 100 - 100 / (1 + gewinn / verlust)


def atr(df: pd.DataFrame, n: int = 14) -> pd.Series:
    vorher = df["close"].shift()
    tr = pd.concat([df["high"] - df["low"], (df["high"] - vorher).abs(), (df["low"] - vorher).abs()], axis=1).max(axis=1)
    return tr.ewm(alpha=1 / n, adjust=False).mean()


def berechne_indikatoren(df: pd.DataFrame, p: dict) -> pd.DataFrame:
    linie = ema if p["linie"] == "ema" else sma
    d = df.copy()
    d["schnell"] = linie(d["close"], p["schnell"])
    d["langsam"] = linie(d["close"], p["langsam"])
    d["trend"] = linie(d["close"], p["trend"])
    d["rsi"] = rsi(d["close"])
    macd = ema(d["close"], 12) - ema(d["close"], 26)
    d["macd_hist"] = macd - ema(macd, 9)
    d["atr"] = atr(d)
    d["vol_schnitt"] = d["volume"].rolling(20).mean()
    d["hoch_vorher"] = d["high"].rolling(p["ausbruch_kerzen"]).max().shift()
    # Linien erst nutzen, wenn genug Kerzen für ihre Länge vorliegen (EMA wäre sonst am Anfang verfälscht)
    for spalte, n in (("schnell", p["schnell"]), ("langsam", p["langsam"]), ("trend", p["trend"])):
        d.iloc[: n - 1, d.columns.get_loc(spalte)] = float("nan")
    return d


# ---------------------------------------------------------------- Signalregeln
def _kreuzt_hoch(a_jetzt, b_jetzt, a_vor, b_vor) -> bool:
    return a_jetzt > b_jetzt and a_vor <= b_vor


def bewerte(d: pd.DataFrame, i: int, p: dict) -> dict:
    """Bewertet die Kerze an Position i. Liefert Auslöser, Bestätigungen und das Signal."""
    j, v = d.iloc[i], d.iloc[i - 1]
    L = p["linie"].upper()
    ergebnis = {"kauf": [], "verkauf": [], "bestaetigung": [], "signal": None}
    if any(math.isnan(x) for x in (j["trend"], j["langsam"], j["rsi"], j["atr"], v["langsam"])):
        return ergebnis

    ueber_trend = j["close"] > j["trend"]
    k = p["ausloeser_kauf"]
    s = p["ausloeser_verkauf"]
    os_, ob = p["rsi_ueberverkauft"], p["rsi_ueberkauft"]

    # Kauf-Auslöser
    if "kreuzung_hoch" in k and _kreuzt_hoch(j["schnell"], j["langsam"], v["schnell"], v["langsam"]):
        name = "Golden Cross" if p["langsam"] >= 200 else "Kreuzung"
        ergebnis["kauf"].append(f"{name}: {L} {p['schnell']} kreuzt {L} {p['langsam']} nach oben")
    if "trend_rueckeroberung" in k and _kreuzt_hoch(j["close"], j["trend"], v["close"], v["trend"]):
        ergebnis["kauf"].append(f"Preis schließt wieder über {L} {p['trend']}")
    if "rsi_erholung" in k and j["rsi"] > os_ >= v["rsi"]:
        ergebnis["kauf"].append(f"RSI erholt sich aus überverkauft (< {os_})")
    if "ausbruch" in k and not math.isnan(j["hoch_vorher"]) and j["close"] > j["hoch_vorher"] and v["close"] <= j["hoch_vorher"]:
        ergebnis["kauf"].append(f"Ausbruch über das {p['ausbruch_kerzen']}-Kerzen-Hoch")

    # Verkauf-Auslöser
    if "kreuzung_runter" in s and _kreuzt_hoch(j["langsam"], j["schnell"], v["langsam"], v["schnell"]):
        name = "Death Cross" if p["langsam"] >= 200 else "Kreuzung"
        ergebnis["verkauf"].append(f"{name}: {L} {p['schnell']} kreuzt {L} {p['langsam']} nach unten")
    if "trend_bruch" in s and _kreuzt_hoch(j["trend"], j["close"], v["trend"], v["close"]):
        ergebnis["verkauf"].append(f"Preis fällt unter {L} {p['trend']} (Trendbruch)")
    if "rsi_ueberkauft" in s and j["rsi"] < ob <= v["rsi"]:
        ergebnis["verkauf"].append(f"RSI fällt aus überkauft (> {ob}) zurück")

    # Bestätigungen für Käufe
    b = ergebnis["bestaetigung"]
    if j["macd_hist"] > 0:
        b.append("MACD-Momentum positiv")
    if ueber_trend:
        b.append(f"über {L} {p['trend']} (Aufwärtstrend)")
    if j["schnell"] > j["langsam"] or _kreuzt_hoch(j["schnell"], j["langsam"], v["schnell"], v["langsam"]):
        b.append(f"{L} {p['schnell']} über {L} {p['langsam']}")
    if 40 <= j["rsi"] <= ob or j["rsi"] > os_ >= v["rsi"]:
        b.append(f"RSI {j['rsi']:.0f} (nicht überkauft)")
    if j["vol_schnitt"] > 0 and j["volume"] >= p["volumen_faktor"] * j["vol_schnitt"]:
        b.append(f"Volumen {j['volume'] / j['vol_schnitt']:.1f}× Durchschnitt")

    if ergebnis["verkauf"]:
        ergebnis["signal"] = "VERKAUF"
    elif ergebnis["kauf"]:
        trend_ok = ueber_trend or not p["nur_im_aufwaertstrend_kaufen"]
        if trend_ok and len(b) >= p["min_bestaetigungen"]:
            ergebnis["signal"] = "KAUF"
    return ergebnis


# ---------------------------------------------------------------- Positionslogik
def schritt(pos: dict | None, d: pd.DataFrame, i: int, p: dict) -> tuple[dict | None, dict | None]:
    """Verarbeitet eine geschlossene Kerze. Gibt (neue Position, Ereignis) zurück.

    Ereignis-Typen: KAUF, VERKAUF, STOP, ZIEL, WARNUNG (Verkaufssignal ohne vom Bot gemeldeten Kauf).
    """
    j = d.iloc[i]
    zeit = d.index[i]
    bew = bewerte(d, i, p)

    if pos is not None:
        # Stop zuerst prüfen (vorsichtige Annahme, falls Stop und Ziel in derselben Kerze liegen)
        if j["low"] <= pos["stop"]:
            return None, {"typ": "STOP", "zeit": zeit, "preis": pos["stop"], "pos": pos, "bew": bew}
        if pos.get("ziel") and j["high"] >= pos["ziel"]:
            return None, {"typ": "ZIEL", "zeit": zeit, "preis": pos["ziel"], "pos": pos, "bew": bew}
        if bew["signal"] == "VERKAUF":
            return None, {"typ": "VERKAUF", "zeit": zeit, "preis": j["close"], "pos": pos, "bew": bew}
        return pos, None

    if bew["signal"] == "KAUF":
        preis = j["close"]
        neu = {
            "einstieg": preis,
            "zeit": zeit.isoformat(),
            "stop": preis - p["stop_atr"] * j["atr"],
            "ziel": preis + p["ziel_atr"] * j["atr"] if p.get("ziel_atr") else None,
        }
        return neu, {"typ": "KAUF", "zeit": zeit, "preis": preis, "pos": neu, "bew": bew}
    if bew["signal"] == "VERKAUF" and p.get("verkauf_auch_ohne_kauf"):
        return None, {"typ": "WARNUNG", "zeit": zeit, "preis": j["close"], "pos": None, "bew": bew}
    return None, None
