# M6 – Risk Engine, Portfolio, Order-Zustandsmaschine, Paper-Ausführung, Exit Engine

Stand: 11.12.2026. Code: `risk/`, `portfolio/`, `execution/`, `exits/`, `trading/`.

## Kaufablauf

1. Eine Strategie liefert ein **Signal** (`EntrySignal`). Strategien können nichts ausführen, das prüft ein Architekturtest.
2. Die Handels-Engine sammelt den Kontext: Sicherheitsklasse, Rug-Risk-Score, Datenqualität, Regime, Liquidität, Volatilität (ATR) und Roundtrip-Kosten.
3. **In einer einzigen Datenbanktransaktion mit Schreibsperre** (`BEGIN IMMEDIATE`) laufen Portfolio-Schnappschuss, Risk Engine und Protokoll (`risk_decisions`). Bei Freigabe wird die Position als `pending` angelegt, das Kapital ist damit reserviert, und die Order entsteht.
4. **Paper-Fill:** erste Quote, simulierte Latenz (2–6 s), **zweite Quote**. Der Fill erfolgt zur zweiten Quote abzüglich 0,5 % Zuschlag. Mit 5 % Wahrscheinlichkeit scheitert die Transaktion, die Gebühr ist trotzdem weg. Ist die zweite Quote um mehr als 3 % schlechter (Slippage-Limit), scheitert sie ebenfalls.
5. **Preisprüfung:** Weicht der Fill um mehr als 3 % vom unabhängigen DexScreener-Preis ab, wird die Order abgelehnt.
6. Gebucht werden die **tatsächlichen** Werte: Menge, Einstand inkl. Gebühren, Stop-Preis.

## Risk Engine (unabhängig, `risk/engine.py`)

Positionsgröße = Minimum aus:
- Risiko-Budget / (Stop % + Roundtrip-Kosten % + 1 % Slippage-Puffer). Das Budget ist min(2,50 €, 0,5 % des Kontowerts).
- 40 € Maximum (zusätzlich als Datenbank-Constraint)
- Liquiditätsgrenze: Preiswirkung ≤ 1 %, Näherung über das Constant-Product-Modell (Liquidität/2 × 1 %)
- freies Kapital
- Restspielraum bis 60 % Investitionsquote
- 10 % pro Coin

Das Ergebnis wird mit dem Regime-Faktor multipliziert (NEUTRAL 0,6). Beispiel mit Stop 18 % und Kosten 3 %: 2,50 € / 22 % = **11,36 €**.

**Ablehnungsgründe** (alle werden gemeldet, je einer ist getestet):
- Handel aus, Käufe blockiert oder Notfall aktiv
- Sitzungsende in < 30 min
- Tages- oder Wochenlimit erreicht (realisiert + unrealisiert). Das löst zusätzlich den **Notfall-Stopp** aus.
- Sicherheitsklasse nicht SAFE, Rug-Risk-Score > 10, Datenqualität < 0,8
- Regime erlaubt keine Käufe, maximale Positionsanzahl erreicht
- Position im selben Token besteht bereits (**kein Nachkauf**)
- Cooldown: 2 Verluste in Folge → 60 min Pause, 3 Verluste → Rest des Tages
- Stop außerhalb von 15–20 %, Roundtrip-Kosten > 8 %, Netto-Chance/Risiko < 2,0
- Liquiditätsgrenze unbekannt, Größe < 5 €

Tag und Woche gelten in deutscher Zeit (Europe/Berlin), die Woche beginnt montags.

## Exit Engine (`exits/engine.py`)

| Situation | Aktion |
|---|---|
| Sicherheitsalarm (Token wird DANGEROUS) · Einbruch · Haltedauer ≥ 24 h | alles verkaufen |
| Preis ≤ Stop | alles verkaufen (Stop-Loss / Break-even-Stop / Trailing-Stop) |
| +20 % | 25 % der Anfangsmenge verkaufen, Stop auf Einstand + Kosten |
| +40 % | weitere 25 % verkaufen, Trailing-Stop für den Rest: 2 × ATR, begrenzt auf 8–20 % |
| Score < 40 **und** Kaufanteil (1 h) < 40 % | alles verkaufen (Momentum-Verfall) |

Bei einem Kurssprung über beide Ziele werden beide Teilverkäufe zusammen ausgeführt. Der Stop wird nur nach oben gezogen. Der initiale Stop ist 3 × ATR, begrenzt auf **15–20 %** (E11).

**Nicht verkaufbar** (keine Route): Die Position wird als `unsellable` markiert und voll als Verlust gebucht. Dazu gibt es einen Vorfall-Eintrag. Nichts wird beschönigt.

## Order-Zustandsmaschine

`CREATED → RISK_APPROVED → QUOTED → VALIDATED → (SIGNED → SUBMITTED →) CONFIRMED → RECONCILED`, dazu die Endzustände `REJECTED / FAILED / EXPIRED / STUCK`.

- Jeder Übergang wird in `order_events` protokolliert. Unerlaubte Übergänge werfen einen Fehler.
- Der Idempotenzschlüssel ist eindeutig (Datenbank-Constraint).
- Im Paper-Modus ist `VALIDATED → CONFIRMED` erlaubt, im Live-Modus nicht.

## Buchhaltung

- Das **Kassenbuch** (`ledger`) ist unveränderlich (Datenbank-Trigger). Paper startet mit 400 €. Der Kontowert ist Kassenbuch + Positionswerte + 100 € Reserve.
- Equity-Schnappschüsse bei jedem Monitor-Tick bilden die Basis für Tages- und Wochenstartwert.
- Pro Position werden MAE und MFE (größter Buchverlust/-gewinn) für die Trade-Analyse in M9 mitgeschrieben.

## Sitzungsende (Option A, E10)

- `begin_shutdown()`: Käufe sofort blockieren, offene Positionen anzeigen.
- `sell_all()`: „Alle verkaufen und beenden“ über die normale Ausführung.
- `leave_unprotected("UNGESCHUETZT OFFEN LASSEN")`: wird im Audit-Log festgehalten und erzeugt einen Vorfall-Eintrag.

**Recovery beim Start:** Halb fertige Paper-Orders werden als FAILED markiert, reservierte Positionen freigegeben. Der Vorgang ist idempotent.

## Nachweise (Tests)

- `tests/risk/test_risk_engine.py`: jede Ablehnungsregel, dazu ein Property-Test über 300 Zufallsfälle. Geprüft wird: Größe ≤ 40 €, ≤ freies Kapital, ≤ Liquidität, Risiko ≤ 2,50 € und Investitionsquote ≤ 60 %.
- `tests/unit/test_trading_engine.py`, Ende-zu-Ende:
  - Teilgewinne → Trailing → Gewinn = Kassenbuch
  - Stop-Loss
  - nicht verkaufbar
  - Sicherheitsalarm
  - fehlgeschlagener Kauf
  - Preisabweichung
  - **100 parallele Kaufversuche → genau 3 Positionen, keine Überbuchung**
  - Tageslimit → Notfall-Stopp
  - Option A
  - Recovery
- `tests/security/test_architecture.py`: Import-Verbote (Risk Engine unabhängig, Strategien ohne Ausführung).

**Befund aus den Tests:** Mit SQLites Standardverhalten scheiterten parallele Schreibzugriffe sofort mit „database is locked“. Seitdem beginnt jede Transaktion mit `BEGIN IMMEDIATE`.
