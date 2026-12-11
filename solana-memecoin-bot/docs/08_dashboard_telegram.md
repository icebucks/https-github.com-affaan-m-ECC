# M8 – Sitzungsbetrieb, Dashboard, Telegram, Steuer-Export

## Starten (Windows)

```powershell
cd solana-memecoin-bot
.venv\Scripts\activate
pip install -e ".[desktop]"        # einmalig: pywebview für das App-Fenster
python -m memebot run              # öffnet das Fenster mit dem Dashboard, der Bot läuft
```

Ohne Fenster: `python -m memebot run --headless`. Die Konsole gibt die Dashboard-Adresse aus
(mit Einmal-Token), die du im Browser öffnest.

⚠️ **Noch auf deinem Windows-PC zu prüfen:** das pywebview-Fenster (Edge WebView2) und das Abfangen des
Schließen-Knopfs. In der Entwicklungsumgebung gibt es keine grafische Oberfläche. Getestet sind dort
der Headless-Betrieb, das Dashboard im Browser (Screenshots) und alle API-Funktionen. Falls das Fenster
Probleme macht, funktioniert `--headless` mit dem Browser genauso.

## Sitzung (Entscheidungen E8/E10)

Beim Start laufen nacheinander:

1. Recovery (halbe Orders und Reservierungen werden aufgelöst).
2. Der Handel wird freigegeben, außer ein Notfall-Stopp ist aktiv. Der bleibt bestehen, bis du ihn
   quittierst.
3. Danach laufen diese Schleifen:

| Schleife | Takt | Aufgabe |
|---|---|---|
| monitor | 15 s | Stop, Teilgewinne, Trailing, Zwangsausstiege der offenen Positionen |
| approvals | 5 s | Freigaben ausführen, abgelaufene verwerfen |
| security | 60 s | höchstens 6 fällige Prüfungen, offene Positionen zuerst |
| scoring | 120 s | Score, Regime, danach Strategien auf allen Kandidaten |
| recorder / gecko / profiles / pumpportal | 15–60 s | Entdeckung und Aufzeichnung |
| status | 60 min | Zusammenfassung (Telegram) |

Fehlerbehandlung:

- Fehler einer Schleife werden geloggt, gezählt und im Dashboard angezeigt.
- Höchstens alle 10 Minuten wird zusätzlich ein Vorfall gespeichert.
- Die anderen Schleifen laufen weiter, vor allem die Überwachung.

Regeln für Signale:

- Strategien sehen nur abgeschlossene Kerzen, genau wie im Backtest.
- **SAFE** geht über die Risk Engine in den Kauf.
- **WARNING** mit Risk ≤ 30 kommt in die Freigabe-Queue.
- **DANGEROUS** und **UNKNOWN** werden nie gekauft.

**Beenden (Option A):** Beim Schließen des Fensters erscheint ein Dialog.

| Lage | Auswahl |
|---|---|
| Keine offene Position | „Beenden“ |
| Offene Positionen | „Alle verkaufen und beenden“, „Ungeschützt offen lassen“ (nur mit dem Text `UNGESCHUETZT OFFEN LASSEN`, wird protokolliert) oder „Abbrechen“ |

Im Headless-Betrieb öffnet das erste Strg+C nur einen Hinweis. Das zweite beendet sofort,
Positionen bleiben dann ungeschützt.

## Freigabe-Queue für WARNING (Plan K6)

Harte Grenzen in `hard_limits.py`:

- Nur WARNING mit Rug-Risk-Score ≤ 30.
- Die Freigabe verfällt nach 10 Minuten.
- Jede Anfrage lässt sich nur einmal entscheiden.

Vor dem Kauf prüft die Risk Engine erneut alles außer der SAFE-Pflicht. Wird das Token inzwischen als
DANGEROUS eingestuft, scheitert die Freigabe, und der Grund steht in der Queue. Freigeben kannst du im
Dashboard (Steuerung) oder per Telegram-Knopf.

## Dashboard

### Sicherheit

- FastAPI lauscht nur auf `127.0.0.1` mit Zufallsport.
- Das Einmal-Token in der URL wird gegen ein HttpOnly-Cookie (SameSite=Strict) getauscht.
- Schreibende Aufrufe brauchen zusätzlich einen CSRF-Header und die richtige Origin.
- Der Host-Header wird geprüft (Schutz gegen DNS-Rebinding).
- Strenge Content-Security-Policy: kein Inline-Script, keine fremden Quellen.
- Alle Token-Namen werden escaped (XSS-Schutz, Token-Namen sind frei wählbar).

### Seiten

| Seite | Inhalt |
|---|---|
| Übersicht | Kapital, Ereignisse, Regime, Dienste |
| Scanner | beobachtete Tokens |
| Aktive Trades | offene Positionen |
| Auswertung | nach Strategie, Regime und Ausstieg, Kapitalkurve |
| Trade-Analyse | Kaufgrund, Orders, Risk-Entscheidung |
| Sicherheit | Sicherheitsberichte |
| Strategien | Versionen, Backtests |
| Steuerung | Start/Pause, Käufe blockieren, Notfall-Stopp und Quittieren, Freigaben, Steuer-CSV, Risk-Entscheidungen, Limits (nur lesend), Vorfälle, Audit-Log |

Es gibt **keine** Endpunkte für den Live-Modus, für Limits, Wallets oder Transfers. Smart Money und
Lernsystem folgen in M9.

## Telegram (optional)

Telegram läuft per Long Polling, du brauchst also keinen Server.

1. Bot bei **@BotFather** anlegen (`/newbot`) und das Token kopieren.
2. Das Token **nicht** in die Konfiguration schreiben. Entweder als Umgebungsvariable
   `MEMEBOT_TELEGRAM_TOKEN` setzen oder in die Datei `%LOCALAPPDATA%\memebot\secrets\telegram_token`.
3. Deinem Bot eine Nachricht schreiben und die eigene Chat-ID herausfinden, z. B. über **@userinfobot**.
4. In `config/trading.yaml` eintragen: `notify.telegram_enabled: true`, `notify.telegram_chat_id: <ID>`.

Befehle: `/status`, `/positionen`, `/pause`, `/weiter`, `/kaufstopp`, `/kaufstopp_aus`, `/notstopp`.

Nur deine Chat-ID wird beachtet. Den Notfall-Stopp quittieren und den Live-Modus schalten kannst du
absichtlich nur im Dashboard.

## Steuer-Export (Plan 7.11)

Unter Steuerung findest du „CSV herunterladen“ (Paper oder Live, optional mit Jahr). Inhalt:

- FIFO je Token, EUR zum Zeitpunkt der Transaktion.
- Haltedauer und Spalte „innerhalb 1 Jahr“.
- Gebühren gescheiterter Transaktionen und nicht verkaufbare Positionen als eigene, markierte Zeilen.

Die Datei ist semikolongetrennt mit Dezimalkomma und öffnet direkt in Excel.

**Keine Steuerberatung.** USDC wird als Zahlungsmittel zum EUR-Kurs behandelt. Bitte das Ergebnis von
einer Steuerberatung prüfen lassen.
