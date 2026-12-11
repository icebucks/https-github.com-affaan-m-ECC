# M9: Smart Money, Trade-Analyse, Lernsystem

## Smart Money

**Datenquelle:** GeckoTerminal `GET /networks/solana/pools/{pool}/trades`, kostenlos, ohne Schlüssel, bis zu 300 Trades je Pool mit `tx_from_address`. Eine echte Antwort liegt als Fixture in `tests/fixtures/geckoterminal_trades.json`.

Der Plan sah den PumpPortal-Trade-Stream vor. Eine Live-Probe ergab: `subscribeTokenTrade`/`subscribeAccountTrade` gibt es nur mit einem *finanzierten* API-Schlüssel. Das widerspricht E6 (0 € Kosten), deshalb nutzen wir GeckoTerminal.

**Ablauf (Schleife `wallets`, alle 300 s):**
1. Pools offener Positionen werden jedes Mal abgefragt. Danach folgen Kandidaten reihum, bis zu 8 Pools je Runde.
2. Trades kommen in `wallet_trades`. Doppelte (tx, wallet, mint) werden ignoriert.
3. Ein Fehler bei einem Pool (z. B. HTTP 429) wird protokolliert, und die übrigen Pools laufen weiter. Schlagen *alle* fehl, meldet die Schleife einen Vorfall.

**Wallet-Bewertung** (`smartmoney/scoring.py`):
- Ein Kauf gilt als Treffer, wenn der Kurs innerhalb von 120 Min. zuerst +50 % erreicht, und als Fehlschlag, wenn er zuerst −50 % erreicht (first touch).
- Score = 100 × (Treffer + 1) / (Käufe + 4). Die Schrumpfung verhindert, dass ein einzelner Glückstreffer zu 100 führt.
- „Smart“ heißt: Score ≥ 60 bei mindestens 4 bewerteten Tokens.
- Wallets mit mehr als 200 Trades pro Tag gelten als Bots und bekommen Score 0.

**Wirkung auf den Score:** Kriterium `smart_money`, Band 0–3. Das ist die Anzahl smarter Käufer in den letzten 60 Min.
- Ohne Trades in den letzten 2 h fehlt der Wert. Er senkt dann die Datenqualität und zählt nicht als „gut“.
- Smart Money ist ein Zusatzsignal. Es löst nie allein einen Kauf aus, und die Risk Engine bleibt die letzte Instanz.

**Ehrliche Grenzen:** 300 Trades decken bei aktiven Tokens nur Minuten ab. Die Wallet-Statistik braucht deshalb Tage an Sitzungslaufzeit, bevor sie aussagekräftig ist. Bis dahin liefert sie meist „0 smarte Käufer“.

## Trade-Analyse

`analysis/trades.py` ist regelbasiert, ohne Sprachmodell (E5).
- Jede Position, die seit mindestens 2 h geschlossen ist, bekommt eine Kategorie und einen deutschen Text. Die 2 h braucht es, um zu sehen, was *nach* dem Verkauf passierte.
- Kategorien: `rug_oder_einbruch`, `stop_zu_eng`, `fomo_einstieg`, `gewinn_verschenkt`, `zu_frueh_verkauft`, `kosten_frassen_gewinn`, `regime_verschlechtert`, `schwaches_signal`, `zeitablauf`, `momentum_verfall`, `sauber`, `verlust_ohne_muster`.
- Die Analyse ist im Dashboard bei jedem Trade und als Fehlerstatistik unter „Lernen“ zu sehen.

## Lernsystem

Grundsätze:
- Es ändert **nie** Sicherheitsregeln, `HARD_LIMITS` oder die Konfiguration. Ein AST-Test prüft, dass das Lernmodul nichts in Config-Objekte schreibt.
- Es aktiviert **nie** selbst etwas.

| Schritt | Was passiert |
|---|---|
| Überwachung | Die letzten 20 Trades je Strategie werden bewertet: `ok`, `warnung` oder `degradiert`. Gründe sind z. B. ein negativer Erwartungswert, ein Profit-Faktor < 0,8, eine um mehr als 20 Punkte gefallene Trefferquote oder weniger als die halbe Backtest-Erwartung. Bei Verschlechterung gibt es eine Meldung im Dashboard und per Telegram. |
| Vorschlag | Auf Knopfdruck testet der Bot Varianten der aktiven Version: je Parameter einen Schritt nach oben und nach unten, nur innerhalb fester Grenzen (`BOUNDS`). Getestet wird im Walk-Forward-Backtest, und nur die Out-of-Sample-Werte zählen. Eine Variante wird nur vorgeschlagen, wenn sie das Profitabilitäts-Gate besteht und den Erwartungswert um mehr als 0,05 €/Trade verbessert. |
| Shadow | Die vorgeschlagene Version läuft „im Schatten“ und wird nur auf Daten *nach* ihrer Erstellung bewertet (kein Rückblick-Vorteil). |
| Freigabe | Erst bei mindestens 20 Shadow-Trades, positivem Erwartungswert und einem Ergebnis mindestens so gut wie die aktive Version. Dann bestätigst du mit der Eingabe `VERSION AKTIVIEREN`. Die alte Version wird `retired`. |
| Rollback | Jede frühere Version kann reaktiviert werden, ebenfalls mit Bestätigung. Parameter einer Version sind per Datenbank-Trigger unveränderlich. |

## Dashboard

- Tab **Smart Money**: Wallets mit Score, Bot-Kennzeichnung und letzten Trades.
- Tab **Lernen**: Gesundheit je Strategie, Fehlerkategorien, Vorschläge, Shadow-Stand, Freigabe/Rollback/Verwerfen.

## Gefundener Fehler (Live-Test)

Die Integration lief in den Unit-Tests grün. Im Live-Lauf meldeten die Schleifen dann `database is locked`.
- Ursache: Das Scoring rief den Wallet-Wert *innerhalb* einer offenen Sitzung ab. Dieser Abruf öffnet eine eigene Sitzung, und jede Sitzung nimmt sofort die Schreibsperre (BEGIN IMMEDIATE). Das ergab eine Selbstblockade bis zum Busy-Timeout von 15 s.
- Behoben: Die Wallet-Werte werden jetzt vorher abgerufen.
- Ein Regressionstest mit echter verschachtelter Sitzung sichert das ab. Er schlägt ohne die Korrektur fehl.
