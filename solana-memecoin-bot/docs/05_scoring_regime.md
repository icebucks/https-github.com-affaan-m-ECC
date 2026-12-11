# M5 – Scoring (0–100) und Marktregime

Stand: 11.12.2026. Code: `src/memebot/scoring/`. Ausprobieren: `python -m memebot score`.

## Scoring

Jedes Kriterium liefert einen Teilscore von 0 bis 100. Aus den Rohwerten im rollierenden Universum der beobachteten Tokens wird das Perzentil gebildet, sobald ≥ 20 Werte vorliegen. Davor gelten feste Referenzbänder. Die Erklärung nennt immer Rohwert und Methode.

| Kriterium | Gewicht | Rohwerte (eigene Aufzeichnung) | Quelle heute |
|---|---|---|---|
| Momentum | 20 | Preisänderung 5 m / 1 h, Konsistenz der letzten Snapshots | DexScreener ✅ |
| Volumen | 15 | Beschleunigung (5 m × 12 / 1 h, max. 5), Umschlag Volumen/Liquidität (max. 10) | DexScreener ✅ |
| Liquidität | 15 | Liquidität, Trend 1 h, Roundtrip-Verlust | DexScreener + Jupiter ✅ |
| Käufer/Verkäufer | 10 | Kaufanteil 1 h und 5 m (nach Anzahl) | DexScreener ✅ |
| Holder-Wachstum | 10 | Δ Holder pro Stunde (aus RugCheck-Berichten im Abstand ≥ 20 min) | RugCheck ✅, sobald ein Token zweimal geprüft wurde |
| Wallet-Analyse | 10 | Smart-Money-Beteiligung | **M9** (PumpPortal-Trades) |
| Marktstruktur | 10 | höhere Hochs/Tiefs, Abstand zum Hoch, Volatilität (≥ 6 Snapshots) | eigene Aufzeichnung ✅ |
| Social | 10 | — | **fehlt dauerhaft bis nach der Paper-Phase (E2)** |

- **Fehlende Kriterien geben 0 Punkte.** Datenqualität = Summe der vorhandenen Gewichte. Für einen Kauf sind ≥ 0,8 nötig (`risk.security.min_data_quality`).
- **Folge:** Ohne Holder-Wachstum und Wallet-Analyse liegt die Datenqualität bei höchstens 0,70, der Score bei höchstens 70. Dann ist kein Kauf möglich. Mit beiden sind maximal 0,90 und 90 Punkte erreichbar. Das ist so gewollt: Ohne ausreichende Daten wird nicht gekauft.
- **Manipulationsverdacht:** Erzeugen wenige große Trades das Volumen (Ø-Tradegröße > 5 % der Liquidität), wird der Volumen-Teilscore halbiert und markiert.
- **Kategorien:** 90–100 sehr stark · 80–89 stark · 70–79 beobachten · 50–69 schwach · < 50 ignorieren. Ein Score allein löst nie einen Kauf aus.

## Marktregime

| Messgröße | Quelle |
|---|---|
| SOL-Rendite 1 h / 24 h | DexScreener (liquidestes SOL/USDC-Paar) |
| Breite: Anteil beobachteter Memecoins im Plus (1 h) | eigenes Universum |
| Rug-Rate: DANGEROUS-Tokens und Einbrüche der letzten 24 h / beobachtete Tokens | eigene Datenbank |

Die Schwellen stehen in `config/strategies.yaml → regime`. Ihre Reihenfolge wird beim Start geprüft.

| Regime | Bedingung (eine reicht) | Größe | Max. Positionen |
|---|---|---|---|
| CRASH / Scam-Welle | SOL 1 h ≤ −5 %, SOL 24 h ≤ −15 %, Rug-Rate ≥ 50 %, Breite ≤ 15 % | 0 | 0 |
| RISK_OFF | SOL 24 h ≤ −7 %, Breite < 30 %, Rug-Rate ≥ 35 %, **oder keine Marktdaten** | 0 | 0 |
| RISK_ON | SOL 24 h ≥ 0 **und** Breite ≥ 55 % **und** Rug-Rate ≤ 20 % (je ≥ 10 Tokens) | 100 % | 3 |
| NEUTRAL | alles andere, auch bei zu wenigen Daten | 60 % | 2 |

**Hysterese:** Ein Wechsel nach unten greift sofort. Nach oben braucht es 2 Messungen in Folge, dann gilt die vorsichtigere der beiden.

Live-Messung am 11.12.2026: NEUTRAL, 29 bewertete Tokens. Bester Score 37 bei Datenqualität 0,45–0,60, also kein Kandidat. Die Rug-Rate-Schwellen müssen in der Paper-Phase kalibriert werden, weil die meisten Memecoins innerhalb von Stunden einbrechen.
