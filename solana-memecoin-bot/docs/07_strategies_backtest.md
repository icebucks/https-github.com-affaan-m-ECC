# M7 – Strategien A/B/C und Backtester

## Strategien (`src/memebot/strategies/`)

Strategien sind reine Funktionen über 5-Minuten-Kerzen aus der **eigenen** Snapshot-Aufzeichnung
(`market_snapshots`). Sie liefern nur ein Signal (Strategie, Version, erwartetes Kursziel, ATR). Größe,
Freigabe und Ausführung entscheiden Risk Engine und Handels-Engine. Ein Architekturtest verbietet
Strategien den Import von Ausführung, Handel, Signer und Risk Engine.

| | Idee | Kernbedingungen (Standardparameter) |
|---|---|---|
| A `early_momentum` | junge Tokens mit beschleunigtem Kaufdruck | 4–36 Kerzen Historie, 3 steigende Schlusskurse, Kaufanteil ≥ 60 %, Volumen +30 %, Kurs über VWAP, aber höchstens 35 % darüber (kein FOMO-Einstieg), Score ≥ 60, Liquidität ≥ 15 000 $ |
| B `breakout` | Ausbruch aus einer Konsolidierung | 24 Kerzen Spanne ≤ 40 %, Schluss ≥ Hoch + 1 %, Volumen ≥ 2× Median, Kaufanteil ≥ 55 %, Score ≥ 55, Liquidität ≥ 20 000 $ |
| C `trend_following` | etablierter Aufwärtstrend | ≥ 48 Kerzen, EMA 9 > EMA 21, beide steigend, höhere Tiefs, Einstieg nach Rücksetzer an die EMA 9 (≤ 4 % darüber), Score ≥ 50, Liquidität ≥ 30 000 $ |

Gemeinsam: Datenflags `grosse_einzeltrades`, `preis_sprung`, `volumen_unplausibel` blockieren jeden Einstieg;
ohne Score kein Signal.

**Kursziel**: `ATR% × Faktor × √Horizont`, begrenzt auf 30–80 % (A) bzw. 30–100 % (B, C). Das ist eine
Schätzung, kein Versprechen. Weil die Risk Engine ein Netto-Chance/Risiko ≥ 2 verlangt und der Stop
15–20 % beträgt, kommen nur sehr volatile Tokens überhaupt in Frage. Das ist so gewollt. Ob die Schätzung
trägt, misst der Backtester.

**Versionierung**: Die Version ist ein Hash aus Name und Parametern (`v` + 8 Hex-Zeichen). Jede
Parameteränderung ergibt eine neue Version. Tabelle `strategy_versions`: Ein Trigger verbietet Änderungen
an Name, Version und Parametern, nur der Status wechselt
(draft → backtested → paper → shadow → candidate → active → retired/rejected).

## Backtester (`src/memebot/backtest/`)

- **Ereignisgetrieben** über alle Kerzen aller Tokens in Zeitreihenfolge.
- **Keine Vorausschau**: Die Strategie sieht nur abgeschlossene Kerzen. Der Einstieg erfolgt zum
  Eröffnungskurs der **nächsten** Kerze. Score und Regime stammen aus der letzten Messung **vor** dem
  Zeitpunkt. Ein Test schneidet die Zukunft ab und prüft, dass vergangene Trades identisch bleiben.
- **Kostenmodell** (konservativ): 1,5 % Slippage je Seite, Stop-Verkäufe zusätzlich 3 % und bei Kurslücken
  zum (schlechteren) Eröffnungskurs. Dazu 0,02 € Gebühr je Swap und 5 % gescheiterte Käufe (Gebühr verloren).
- **Exits**: dieselbe Exit Engine wie im Paper-/Live-Betrieb (TP 25 %@+20 %, 25 %@+40 %, Trailing,
  Breakeven, Haltedauer, Momentum-Verfall).
- **Gleiche Regeln** wie die Risk Engine: max. 3 Positionen, kein Kauf in CRASH oder RISK_OFF,
  Chance/Risiko ≥ 2.
- Am Ende noch offene Positionen werden zum letzten Kurs bewertet und als `backtest_ende` markiert.
- **Deterministisch**: gleicher Seed + gleiche Daten ⇒ gleiches Ergebnis.
- **Walk-Forward**: Das Trainingsfenster wächst (60 % Start, 3 Folds). Je Fold wird aus einem kleinen,
  festen Raster (`standard`, `streng` +10 Score, `locker` −10 Score) die Variante mit der besten
  In-Sample-Erwartung gewählt und danach nur auf dem folgenden Zeitraum gemessen.
- **Profitabilitäts-Gate** (`config/strategies.yaml`), **nur auf Out-of-Sample-Trades**: ≥ 50 Trades,
  Profit-Faktor ≥ 1,2, Drawdown ≤ 15 %, positiver Erwartungswert, ≥ 2 Marktregime.

```
python -m memebot backtest [--out ORDNER] [--seed N]
```

Der Befehl schreibt einen Markdown-Bericht (Standard: `<Datenordner>/backtests/`) und einen Eintrag in
`backtest_runs`.

## Ehrlicher Stand

Ein Backtest ist nur so gut wie die Aufzeichnung. Ein 4-Minuten-Lauf in der Entwicklungsumgebung ergibt
weniger als 6 Kerzen je Token, deshalb gilt „0 Tokens, Gate nicht bestanden“, und das ist korrekt.
Aussagekräftige Ergebnisse brauchen mehrere Tage Aufzeichnung auf deinem PC (der Scanner zeichnet
automatisch auf, solange die App läuft). **Solange das Gate nicht bestanden ist, bleibt Live-Handel für
die Strategie gesperrt.** Paper-Handel ist davon unabhängig erlaubt, er erzeugt ja die Daten.
