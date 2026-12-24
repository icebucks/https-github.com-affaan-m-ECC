# Phase 1: Plan (Stand 24.12.2026)

## Projektstruktur
| Pfad | Zweck | Phase |
|---|---|---|
| `CLAUDE.md`, `config.yaml`, `PLAN.md` | Regeln, Einstellungen, Plan | 1 |
| `data/` | Rohdaten, geprüfte Daten, Quelle und Abrufdatum | 2 |
| `src/daten.py` | Laden und Prüfen der Kurse | 2 |
| `src/strategie.py`, `src/risiko.py`, `src/backtest.py` | Signal, Risikoprüfung, Test | 3 |
| `reports/varianten.csv`, `reports/phase3.md` | Protokoll aller Varianten, Ergebnis | 3 |
| `src/order.py`, `src/journal.py`, `src/bericht.py` | Simulierte Order, Journal, Tagesbericht | 4 |
| `tests/` | Automatische Tests für jeden Teil | ab 2 |
| `../.claude/agents/` | Prüfer (Phase 3) und Analyst (Phase 4) | 3–4 |

## Datenquelle
- **Haupt:** Coinbase Exchange, öffentliche Tageskerzen BTC-EUR. Erwartet ab etwa 2015 (wird in Phase 2 geprüft).
- **Gegenprobe:** Bitstamp BTC/EUR (auch Hoch/Tief) und Kraken (fertige Tageskerzen nur für rund 720 Tage).
- Erwartete Crashs im Zeitraum: 2018, März 2020, 2022.

## Strategie: Trendfolge mit Durchschnitt
Kaufen, wenn der Tagesschluss über dem N-Tage-Durchschnitt liegt. Verkaufen, wenn er darunter fällt oder der Stop-Loss greift. Zwei Parameter, 9 Kombinationen.
Kauf und Verkauf immer erst zur Eröffnung des Folgetags. Öffnet der Kurs schon unter dem Stop, zählt der schlechtere Kurs.

## Walk-Forward
2 Jahre einstellen, ½ Jahr testen, um ½ Jahr weiterrücken. Am Ende jedes Abschnitts wird eine offene Position verkauft (mit Kosten). Das Konto läuft über alle Abschnitte weiter. Buy and Hold kauft einmal am ersten Testtag und verkauft am letzten.
Löst der Notaus bei 15 % aus, bleibt der Bot im Test bis zum Ende des Abschnitts ohne Position; der Vorfall wird gemeldet.

## Bestanden, wenn ALLES gilt
1. Rendite nach Kosten größer als Buy and Hold.
2. Größter zwischenzeitlicher Verlust kleiner als Buy and Hold.
3. Punkt 1 gilt auch ohne die zwei besten Trades.
4. Punkt 1 und 2 gelten auch bei doppelten Kosten.
5. Punkt 1 und 2 gelten auch, wenn jeder Parameter um 20 % nach oben und unten verschoben wird.
6. Mindestens 30 abgeschlossene Trades.
7. Punkt 1 und 2 gelten auf den zurückgehaltenen letzten 20 %. Einmaliger Test, nur wenn 1 bis 6 erfüllt sind.

Nur zur Information: Buy and Hold mit gleichem Einsatz, Gewinn pro Euro Maximalverlust, Steuerschätzung.

## Bekannte Schwächen des Tests
- **Kleiner Einsatz:** Bei 1 % Risiko und Stops von grob 6–20 % (Schätzung) sind nur etwa 5–17 % des Geldes investiert. Steigt Bitcoin im Testzeitraum stark, ist Kriterium 1 kaum zu schaffen.
- **Rückblick-Wissen:** Dass Bitcoin überlebt hat und wann die Crashs waren, ist heute bekannt. Auch die zurückgehaltenen Daten sind deshalb nicht völlig „unbekannt“.
- **Tageskerzen:** Der Verlauf innerhalb eines Tages ist unbekannt. Im Zweifel gilt: Stop wurde erreicht.
- **Kosten** sind Annahmen und werden in Phase 3 mit einer echten Preisliste verglichen.
