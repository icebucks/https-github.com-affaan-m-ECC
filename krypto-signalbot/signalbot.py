#!/usr/bin/env python3
"""Krypto-Signalbot: analysiert Charts und schickt Kauf-/Verkaufssignale per Signal (oder Telegram).

Er handelt NICHT selbst – du entscheidest und kaufst/verkaufst selbst auf Revolut X.

  python signalbot.py               einmal prüfen, neue Signale senden (für GitHub Actions / cron)
  python signalbot.py --dauerlauf   läuft ständig weiter und prüft alle 5 Minuten (eigener PC/Server)
  python signalbot.py --status      Marktübersicht anzeigen (mit --senden auch per Signal/Telegram)
  python signalbot.py --test        Testnachricht an Signal/Telegram schicken
"""
from __future__ import annotations

import argparse
import html
import json
import os
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import pandas as pd
import requests

from kern import HIER, berechne_indikatoren, lade_config, lade_kerzen, schritt

BERLIN = ZoneInfo("Europe/Berlin")
STATE_PFAD = Path(os.environ.get("SIGNALBOT_STATE", HIER / "state.json"))
# Ereignisse auf älteren Kerzen (z. B. nach längerer Pause) werden nicht mehr gemeldet
MAX_ALTER_KERZEN = 2


# ---------------------------------------------------------------- Ausgabe
def preis(x: float, waehrung: str = "EUR") -> str:
    stellen = 0 if x >= 1000 else 2 if x >= 1 else 4
    text = f"{x:,.{stellen}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"{text} {'€' if waehrung == 'EUR' else waehrung}"


def prozent(x: float) -> str:
    return f"{x:+.1f} %".replace(".", ",")


def zeitrahmen(minuten: int) -> str:
    return {15: "15 Min", 60: "1 Std", 240: "4 Std", 1440: "1 Tag", 10080: "1 Woche"}.get(minuten, f"{minuten} Min")


def chart_link(coin: str, waehrung: str) -> str:
    return f"https://www.tradingview.com/chart/?symbol=KRAKEN:{coin}{waehrung}"


def nachricht(ev: dict, coin: str, w: str, p: dict) -> str:
    e = html.escape
    kopf = {
        "KAUF": "🟢 <b>KAUF-Signal</b>",
        "VERKAUF": "🔴 <b>VERKAUF-Signal</b>",
        "STOP": "🛑 <b>STOP-LOSS erreicht – Verkaufen</b>",
        "ZIEL": "🎯 <b>KURSZIEL erreicht – Gewinn mitnehmen</b>",
        "WARNUNG": "🟠 <b>VERKAUF-Warnung</b> (falls du hältst)",
    }[ev["typ"]]
    bew, pos = ev["bew"], ev["pos"]
    zeilen = [
        f"{kopf} · <b>{coin}/{w}</b>",
        f"{e(p['name'])} ({zeitrahmen(p['zeitrahmen_minuten'])})",
        f"Preis: <b>{preis(ev['preis'], w)}</b>",
    ]
    if ev["typ"] == "KAUF":
        zeilen.append("Auslöser: " + e("; ".join(bew["kauf"])))
        bestaetigt = ", ".join(bew["bestaetigung"]).replace(".", ",")
        zeilen.append(f"Bestätigt ({len(bew['bestaetigung'])}/5): " + e(bestaetigt))
        zeilen.append(f"Stop-Loss: {preis(pos['stop'], w)} ({prozent((pos['stop'] / ev['preis'] - 1) * 100)})")
        if pos.get("ziel"):
            zeilen.append(f"Kursziel: {preis(pos['ziel'], w)} ({prozent((pos['ziel'] / ev['preis'] - 1) * 100)})")
        else:
            zeilen.append("Kursziel: keins – halten bis Verkaufssignal oder Stop")
    else:
        if bew["verkauf"] and ev["typ"] in ("VERKAUF", "WARNUNG"):
            zeilen.append("Grund: " + e("; ".join(bew["verkauf"])))
        if pos:
            ergebnis = (ev["preis"] / pos["einstieg"] - 1) * 100
            zeilen.append(f"Seit Kaufsignal ({preis(pos['einstieg'], w)}): <b>{prozent(ergebnis)}</b>")
    # Kraken stempelt Kerzen mit ihrer Startzeit; gemeldet wird die Schlusszeit
    schluss = ev["zeit"] + pd.Timedelta(minutes=p["zeitrahmen_minuten"])
    zeit = schluss.astimezone(BERLIN).strftime("%d.%m.%Y %H:%M")
    zeilen.append(f"Kerze geschlossen: {zeit} · <a href=\"{chart_link(coin, w)}\">Chart</a>")
    zeilen.append("<i>Keine Anlageberatung – du entscheidest selbst.</i>")
    return "\n".join(zeilen)


def als_klartext(text: str) -> str:
    """HTML der Nachricht in reinen Text umwandeln (für Signal und das Terminal)."""
    text = re.sub(r'<a href="([^"]+)">([^<]+)</a>', r"\2: \1", text)
    return html.unescape(re.sub(r"</?(b|i)>", "", text))


def signal_messenger(text: str) -> bool | None:
    """Über CallMeBot an die eigene Signal-Nummer senden. None = nicht eingerichtet."""
    nummer, schluessel = os.environ.get("SIGNAL_PHONE"), os.environ.get("SIGNAL_APIKEY")
    if not nummer or not schluessel:
        return None
    r = requests.get(
        "https://signal.callmebot.com/signal/send.php",
        params={"phone": nummer.replace(" ", ""), "apikey": schluessel, "text": als_klartext(text)},
        timeout=30,
    )
    ok = r.ok and "ERROR" not in r.text.upper()
    if not ok:
        fehler = re.sub(r"<[^>]+>", " ", r.text)
        print(f"Signal-Fehler {r.status_code}: {' '.join(fehler.split())[:200]}", file=sys.stderr)
    time.sleep(3)  # CallMeBot nicht mit vielen Nachrichten auf einmal überfluten
    return ok


def telegram(text: str) -> bool | None:
    """An Telegram senden. None = nicht eingerichtet."""
    token, chat = os.environ.get("TELEGRAM_BOT_TOKEN"), os.environ.get("TELEGRAM_CHAT_ID")
    if not token or not chat:
        return None
    r = requests.post(
        f"https://api.telegram.org/bot{token}/sendMessage",
        json={"chat_id": chat, "text": text, "parse_mode": "HTML", "disable_web_page_preview": True},
        timeout=20,
    )
    if not r.ok:
        print(f"Telegram-Fehler {r.status_code}: {r.text[:200]}", file=sys.stderr)
    return r.ok


def eingerichtet() -> bool:
    return bool(os.environ.get("SIGNAL_APIKEY") or os.environ.get("TELEGRAM_BOT_TOKEN"))


def senden(text: str) -> bool:
    """Gibt die Nachricht aus und schickt sie an alle eingerichteten Messenger."""
    print(als_klartext(text), "\n")
    ergebnisse = [r for r in (signal_messenger(text), telegram(text)) if r is not None]
    return bool(ergebnisse) and all(ergebnisse)


# ---------------------------------------------------------------- Zustand
def lade_state() -> dict:
    if STATE_PFAD.exists():
        return json.loads(STATE_PFAD.read_text(encoding="utf-8"))
    return {}


def speichere_state(state: dict) -> None:
    STATE_PFAD.write_text(json.dumps(state, indent=2, ensure_ascii=False), encoding="utf-8")


# ---------------------------------------------------------------- Durchlauf
def durchlauf(cfg: dict, state: dict) -> int:
    w = cfg["waehrung"]
    anzahl = 0
    for pname, p in cfg["profile"].items():
        if not p.get("aktiv"):
            continue
        for coin in cfg["coins"]:
            schluessel = f"{pname}|{coin}"
            try:
                d = berechne_indikatoren(lade_kerzen(coin, w, p["zeitrahmen_minuten"]), p)
            except Exception as fehler:  # ein kaputter Coin soll den Rest nicht stoppen
                print(f"⚠️ {coin} ({p['name']}): {fehler}", file=sys.stderr)
                continue
            st = state.get(schluessel)
            if st is None:
                start = len(d) - 1  # erster Lauf: nur die letzte geschlossene Kerze prüfen
                pos = None
            else:
                letzte = pd.Timestamp(st["letzte_kerze"])
                start = int((d.index > letzte).argmax()) if (d.index > letzte).any() else len(d)
                pos = st.get("position")
            for i in range(max(start, 1), len(d)):
                pos, ev = schritt(pos, d, i, p)
                if ev and i >= len(d) - MAX_ALTER_KERZEN:
                    senden(nachricht(ev, coin, w, p))
                    anzahl += 1
            state[schluessel] = {"letzte_kerze": d.index[-1].isoformat(), "position": pos}
    return anzahl


def status(cfg: dict, state: dict) -> str:
    w = cfg["waehrung"]
    zeilen = [f"📊 <b>Marktübersicht</b> · {datetime.now(BERLIN):%d.%m.%Y %H:%M}"]
    for coin in cfg["coins"]:
        teile = []
        for pname, p in cfg["profile"].items():
            if not p.get("aktiv"):
                continue
            try:
                d = berechne_indikatoren(lade_kerzen(coin, w, p["zeitrahmen_minuten"]), p)
            except Exception as fehler:
                teile.append(f"{p['name']}: Fehler ({html.escape(str(fehler))})")
                continue
            j = d.iloc[-1]
            trend = "📈 Aufwärts" if j["close"] > j["trend"] else "📉 Abwärts"
            pos = (state.get(f"{pname}|{coin}") or {}).get("position")
            offen = ""
            if pos:
                offen = f" · offen seit {preis(pos['einstieg'], w)} ({prozent((j['close'] / pos['einstieg'] - 1) * 100)})"
            teile.append(f"{p['name']} ({zeitrahmen(p['zeitrahmen_minuten'])}): {trend}, RSI {j['rsi']:.0f}{offen}")
            letzter = j["close"]
        zeilen.append(f"\n<b>{coin}</b> {preis(letzter, w)}\n  " + "\n  ".join(teile))
    return "\n".join(zeilen)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--status", action="store_true", help="Marktübersicht anzeigen")
    ap.add_argument("--senden", action="store_true", help="mit --status: Übersicht auch per Signal/Telegram senden")
    ap.add_argument("--test", action="store_true", help="Testnachricht an Signal/Telegram")
    ap.add_argument("--dauerlauf", action="store_true", help="ständig laufen, alle --intervall Sekunden prüfen")
    ap.add_argument("--intervall", type=int, default=300)
    args = ap.parse_args()

    cfg = lade_config()
    if not eingerichtet():
        print("Hinweis: SIGNAL_PHONE/SIGNAL_APIKEY (oder Telegram) fehlen – Signale werden nur hier angezeigt.\n")

    if args.test:
        ok = senden("✅ Dein Krypto-Signalbot ist verbunden. Signale kommen ab jetzt hier an.")
        print("Testnachricht gesendet." if ok else "Senden fehlgeschlagen – Nummer und API-Key prüfen.")
        sys.exit(0 if ok else 1)

    state = lade_state()
    if args.status:
        text = status(cfg, state)
        if args.senden:
            senden(text)
        else:
            print(als_klartext(text))
        return

    while True:
        anzahl = durchlauf(cfg, state)
        speichere_state(state)
        print(f"{datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC – {anzahl} neue Signale")
        if not args.dauerlauf:
            break
        time.sleep(args.intervall)


if __name__ == "__main__":
    main()
