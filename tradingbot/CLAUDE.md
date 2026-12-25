# Trading-Bot (nur Paper Trading) – feste Regeln

Gilt für alles im Ordner `tradingbot/`. Der Nutzer programmiert nicht selbst: alles in einfachem Deutsch erklären.
Erst wie ein Risikomanager denken, dann wie ein Entwickler. Gute Ergebnisse anzweifeln.

## Ziel
Ehrlich herausfinden, ob EINE einfache Strategie nach allen Kosten besser ist als Buy and Hold.
„Es lohnt sich nicht“ ist ein gültiges Ergebnis. Nur bei „bestanden“ wird ein Paper-Bot gebaut.

## Antworten aus dem Interview
Markt BTC/EUR · Tageskerzen (UTC) · 1.000 € Spielgeld · 1 % Risiko pro Trade · kein Broker, lokal simulieren · Messlatte Buy and Hold (100 % investiert).

## Ablauf
- 5 Phasen: Plan, Daten, Test, Paper-Bot, Dauerbetrieb. Nach jeder Phase anhalten, Ergebnis zeigen, auf „weiter“ warten.
- Phase 4 nur, wenn Phase 3 bestanden ist.
- Vor Phase 5 der Stresstest: Flash-Crash, doppelte Order, verpasster Stop, veraltete Kurse, API-Ausfall, Zeitzonenfehler, Teilausführung, Neustart mit offener Position. Je Test zeigen, was passiert ist und wie es behoben wurde.
- Phase 5: Neustart nach Abstürzen, zuerst offene Positionen abgleichen, danach mindestens 3 Monate Paper Trading.
- Phase 3 und 5 enden mit „WARUM DAS SCHEITERN KÖNNTE“ (größte Risiken, je eine Gegenmaßnahme).

## Prüfung
- Die Kriterien in `config.yaml` stehen VOR dem ersten Test fest und werden danach nicht mehr geändert.
- Walk-Forward: auf einem Abschnitt einstellen, auf dem nächsten unbekannten testen, weiterrücken.
- Die letzten 20 % der Daten sind gesperrt und werden genau einmal benutzt, ganz am Ende.
- Gebühren, Spread, Slippage und Finanzierungskosten einrechnen. Nie Daten aus der Zukunft nutzen.
- Wiederholen mit doppelten Kosten und leicht veränderten Parametern.
- Jede getestete Variante protokollieren, auch die schlechten.
- Alle Abschnitte in einer Tabelle zeigen, dazu eine grobe Schätzung nach deutschen Steuern.

## Risiko
- Jede Order geht zuerst durch die Risikoprüfung.
- Jede Position bekommt sofort einen Stop-Loss, wenn möglich direkt beim Broker. Stops und Notaus greifen automatisch, ohne auf den Nutzer zu warten.
- 3 % Tagesverlust: keine neuen Trades bis zum nächsten Tag.
- 15 % Gesamtverlust (Runde 2: 40 %, dazu 3 % statt 1 % Risiko pro Trade, freigegeben vom Nutzer am 25.12.2026, nur für den Test nach `PLAN_RUNDE2.md`): alles schließen, Bot stoppen, Neustart nur durch den Nutzer.
- Kein Hebel, kein Nachkaufen im Verlust.
- Veraltete Kurse oder unklarer Kontostand: nicht handeln, Nutzer benachrichtigen.

## Architektur
- Signale, Risikoprüfung und Orders sind fester, getesteter Code. Kein Sprachmodell entscheidet über Trades.
- KI nur für Entwicklung, Code-Prüfung und Auswertung.
- Höchstens zwei Agenten in `.claude/agents/`: Prüfer (Code und Backtest) und Analyst (Journal).

## Berichte
- Täglich kurz per Telegram: offene Trades, Gewinn/Verlust, Vergleich mit Buy and Hold, blockierte Orders, Fehler.
- Wöchentlich Vorschläge in `reports/improvements.md`, jeder mit Testergebnis. Nichts ohne Freigabe des Nutzers ändern.

## Immer
- Nie Kurse, Ausführungen oder Ergebnisse erfinden. Schätzungen kennzeichnen.
- API-Keys nur fürs Paper-Konto, ohne Auszahlungsrecht, nur in `.env` (steht in `.gitignore`). Der Nutzer trägt sie selbst ein, nie im Chat.
- Echtgeld ist nicht Teil des Auftrags. Keine Live-Funktion einbauen.
- Klar sagen, wenn etwas nicht funktioniert oder unsicher ist.

## Stand
- Runde 1 (24.12.2026) und Runde 2 (25.12.2026): beide nicht bestanden, siehe `reports/phase3.md` und `reports/runde2.md`. Kein Paper-Bot.
- Auf den Entwicklungsdaten nicht weiter an dieser Strategie drehen. `data/gesperrt/` ist weiter unbenutzt.
