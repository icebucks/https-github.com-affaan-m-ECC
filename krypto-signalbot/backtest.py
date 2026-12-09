#!/usr/bin/env python3
"""Testet die Signalregeln an den letzten 720 Kerzen (1 Std ≈ 30 Tage, 1 Tag ≈ 2 Jahre).

Simuliert: bei KAUF einsteigen, bei VERKAUF/STOP/ZIEL aussteigen, Gebühren pro Seite abgezogen.
Vergleicht mit einfachem Kaufen und Halten.

  python backtest.py                 alle aktiven Profile und Coins
  python backtest.py --profil daytrading --coin BTC --liste
"""
from __future__ import annotations

import argparse

from kern import berechne_indikatoren, lade_config, lade_kerzen, schritt


def teste(d, p, gebuehr):
    pos, trades = None, []
    for i in range(1, len(d)):
        pos, ev = schritt(pos, d, i, p)
        if ev and ev["typ"] in ("VERKAUF", "STOP", "ZIEL"):
            roh = ev["preis"] / ev["pos"]["einstieg"]
            trades.append((ev["pos"]["zeit"][:16], ev["zeit"].isoformat()[:16], ev["typ"], (roh * (1 - gebuehr) ** 2 - 1) * 100))
    if pos:  # offene Position zum letzten Kurs bewerten
        roh = d["close"].iloc[-1] / pos["einstieg"]
        trades.append((pos["zeit"][:16], "offen", "OFFEN", (roh * (1 - gebuehr) ** 2 - 1) * 100))
    return trades


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--profil")
    ap.add_argument("--coin")
    ap.add_argument("--liste", action="store_true", help="jeden Trade einzeln zeigen")
    args = ap.parse_args()

    cfg = lade_config()
    gebuehr = cfg["gebuehr_prozent"] / 100
    for pname, p in cfg["profile"].items():
        if (args.profil and pname != args.profil) or (not args.profil and not p.get("aktiv")):
            continue
        print(f"\n=== {p['name']} ({p['zeitrahmen_minuten']} Min-Kerzen) ===")
        print(f"{'Coin':5} {'Zeitraum':23} {'Trades':>6} {'Treffer':>8} {'Ø Trade':>8} {'Strategie':>10} {'Halten':>9}")
        for coin in cfg["coins"]:
            if args.coin and coin != args.coin:
                continue
            d = berechne_indikatoren(lade_kerzen(coin, cfg["waehrung"], p["zeitrahmen_minuten"]), p)
            trades = teste(d, p, gebuehr)
            # erst nach dem Aufwärmen der langsamsten Linie zählen
            start = d["trend"].first_valid_index()
            halten = (d["close"].iloc[-1] / d.loc[start, "close"] - 1) * 100
            gesamt = 1.0
            for t in trades:
                gesamt *= 1 + t[3] / 100
            treffer = sum(t[3] > 0 for t in trades)
            schnitt = sum(t[3] for t in trades) / len(trades) if trades else 0
            zeitraum = f"{start:%d.%m.%y}–{d.index[-1]:%d.%m.%y}"
            quote = f"{treffer / len(trades) * 100:.0f} %" if trades else "–"
            print(f"{coin:5} {zeitraum:23} {len(trades):>6} {quote:>8} {schnitt:>+7.2f}% {(gesamt - 1) * 100:>+9.1f}% {halten:>+8.1f}%")
            if args.liste:
                for t in trades:
                    print(f"      {t[0]} → {t[1]:16} {t[2]:7} {t[3]:+.2f} %")


if __name__ == "__main__":
    main()
