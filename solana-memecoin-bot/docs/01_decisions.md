# Entscheidungen und Architektur-Anpassungen (Stand 10.12.2026)

Dieses Dokument ergänzt `00_phase1_plan.md`. Wo sich die beiden widersprechen, gilt **dieses Dokument**.

## Getroffene Entscheidungen

| # | Entscheidung |
|---|---|
| E1 | Die Positionsgröße wird aus dem Stop-Abstand berechnet. Max. Risiko pro Trade bleibt **2,50 €**. Effektive Positionen sind dadurch ca. 8–15 €, 40 € bleibt die Obergrenze. |
| E2 | Keine X/Twitter-Daten bis nach der Paper-Phase. Das Social-Kriterium zählt bis dahin als **fehlend**: 0 Punkte, die Datenqualität sinkt. Gewichte werden nicht umverteilt. |
| E3 | Freies Kapital in **USDC**, Gebührenreserve in SOL |
| E4 | Kein Redis, kein Next.js |
| E5 | **Keine** Claude API. Erklärungen erzeugt der Bot regelbasiert. |
| E6 | **Kostenrahmen 0 €**: nur kostenlose API-Tarife, kein Server |
| E8 | **Kein Server.** Der Bot ist eine **Windows-Desktop-Anwendung** (siehe unten). |
| E10 | Beim Beenden gilt **Option A**: „Sauber beenden“ |
| E11 | **Stop-Loss −15 % bis −20 %**: initial anhand der Volatilität (ATR), begrenzt auf diesen Bereich (`risk.yaml → stop_loss`). Feste Code-Grenze: 3–30 %. Bei 2,50 € Maximalrisiko und ca. 3 % Round-Trip-Kosten ergibt das Positionen von ca. **10,90 € (−20 %) bis 13,90 € (−15 %)**. |

Offen: E7 (Netzwerkzugriff dieser Cloud-Umgebung für Integrationstests) und E9 (Prototyp `memecoin-trader/` löschen).

## Betriebsmodell: Sitzungsbetrieb statt 24/7

Der Bot läuft nur, solange die App geöffnet ist.

- **App starten:**
  1. Konfiguration validieren
  2. Datenbank-Migrationen ausführen
  3. Recovery: offene Orders auflösen, Wallet abgleichen, offene Positionen übernehmen
  4. Erst danach ist Handel möglich. Der Start erfolgt immer im zuletzt freigegebenen Modus, standardmäßig Paper.
- **Sitzungsende planen (optional):** Ab `buy_stop_before_end_min` (Standard 30 Min.) vor dem geplanten Ende kauft der Bot nicht mehr.
- **App beenden (Option A):**
  1. Neue Käufe sofort blockieren.
  2. Gibt es keine offenen Positionen, beendet sich die App.
  3. Gibt es offene Positionen, zeigt die App sie an und bietet zwei Wege:
     - **„Alle verkaufen und beenden“:** Verkauf über die normale, abgesicherte Execution. Die App beendet sich erst, wenn alle Verkäufe bestätigt sind oder als nicht verkaufbar markiert wurden.
     - **„Ungeschützt offen lassen“:** nur mit ausdrücklicher Bestätigung. Das wird im Audit-Log festgehalten, und beim nächsten Start gibt es einen Hinweis.
  4. Abbrechen bringt zurück in den Betrieb, Käufe bleiben aber blockiert, bis du sie wieder freigibst.
- **Absturz oder Stromausfall:** Beim nächsten Start läuft die Recovery (Schritt 3 oben). Positionen werden anhand der On-Chain-Bestände rekonstruiert.
- **Testphase:** „30 Tage“ wird ersetzt durch **mindestens 100 abgeschlossene Paper-Trades, verteilt über mindestens 4 Kalenderwochen**. Die Laufzeit wird protokolliert.

## Technische Anpassungen für Windows

| Bereich | Vorher (Plan) | Jetzt |
|---|---|---|
| Datenbank | PostgreSQL | **SQLite** (WAL-Modus) über SQLAlchemy 2 + Alembic. Kapital wird mit `BEGIN IMMEDIATE` atomar reserviert. Das Schema bleibt mit PostgreSQL kompatibel, falls später ein Server dazukommt. |
| Deployment | Docker Compose | **Windows-App**: Python-Backend + natives Fenster (pywebview mit Edge WebView2, ⚠️ wird in M8 verifiziert), verteilt als Ordner mit `.exe` (PyInstaller) |
| Dashboard | Statisch von FastAPI ausgeliefert | Unverändert. FastAPI lauscht nur auf `127.0.0.1` mit Zufallsport und Sitzungstoken, das Fenster zeigt das Dashboard. |
| Signer | Eigener Container | **Eigener Kindprozess.** Kommunikation nur über eine Pipe, Zugriff nur auf den Key. Allowlist und Simulationsprüfung bleiben unverändert. |
| Key-Speicher | Docker Secret | **Verschlüsselte Keystore-Datei** (scrypt + AES-GCM). Die Passphrase wird beim Start in der App abgefragt und nie gespeichert. |
| Telegram | Bot API | Bot API mit **Long Polling** (`getUpdates`). Braucht keinen öffentlichen Server. Steuerung von unterwegs, solange die App läuft. |
| Kosten | 55–115 €/Monat | **0 €** (Helius Free, Jupiter Free-Key, DexScreener, GeckoTerminal, RugCheck, GoPlus, PumpPortal-Data, CoinGecko Demo, Telegram) |

## Unveränderliche Sicherheitsgrenzen (`HARD_LIMITS`)

Die zentralen Risiko- und Sicherheitsgrenzen stehen als Konstanten im Code (`memebot.config.hard_limits`). Die YAML-Konfiguration darf nur **strenger** sein. Ein lockererer Wert verhindert den Start. Diese Grenzen kann weder der Bot noch sein Lernsystem ändern. Das geht nur durch eine Code-Änderung, und Tests sichern es ab.

## Umsetzungsentscheidungen M7/M8 (vom Plan abweichend oder präzisiert)

| Thema | Plan | Umsetzung | Grund |
|---|---|---|---|
| Dashboard-Technik | React + Vite | HTML/CSS/JavaScript ohne Build-Schritt | Kein Node.js nötig, weniger Abhängigkeiten, strenge CSP (kein Inline-Script). Der Funktionsumfang ist gleich. |
| Login | Passwort + optional TOTP | Einmal-Token je Start (Fenster/URL) → HttpOnly-Cookie, CSRF, Host- und Origin-Prüfung | Lokal auf `127.0.0.1` ohne Fernzugriff ist ein zufälliges Sitzungstoken stärker als ein Passwort. Ein Passwort kommt hinzu, falls je Fernzugriff gewünscht wird. |
| WARNING-Freigabe | Freigabe-Queue | Harte Grenzen: nur WARNING, Risk ≤ 30, 10 Min. gültig, einmalig. Die Risk Engine prüft beim Kauf erneut. | Werte von 31–49 sind zu nah an DANGEROUS (≥ 50). |
| „Käufe blockieren“ | – | gilt für die laufende Sitzung; der Notfall-Stopp gilt dauerhaft bis zur Quittierung | Das Beenden blockiert Käufe; ein Neustart soll wieder normal handeln. |
| Erwartetes Kursziel | – | ATR-basierte Schätzung, Backtest misst die Trefferquote | ehrlich als Schätzung gekennzeichnet; Chance/Risiko ≥ 2 gilt trotzdem |
| Verteilung als `.exe` | PyInstaller | in M8 noch nicht gebaut; Start per `python -m memebot run` | Der Build muss auf Windows geschehen und wird nach der Fenster-Prüfung auf deinem PC nachgezogen. |

## Umsetzungsentscheidungen M9

| Thema | Plan | Umsetzung | Grund |
|---|---|---|---|
| Smart-Money-Daten | PumpPortal-Trade-Stream | GeckoTerminal-Pool-Trades (Polling, 8 Pools / 5 Min.) | Der PumpPortal-Trade-Stream braucht einen finanzierten API-Schlüssel (Live-Probe), was E6 (0 €) widerspricht. |
| Gewicht Smart Money | – | Band 0–3 smarte Käufer, fehlend ≠ gut | Die Statistik braucht Tage an Daten; anfangs soll das Signal nicht dominieren. |
| Lernsystem | selbstlernend | Vorschläge nur innerhalb fester Grenzen, Shadow auf neuen Daten, Aktivierung nur durch dich | Die Vorgabe „nur nach OOS-Validierung“ und „Bot ändert nie seine Sicherheitsregeln“. |
| Trade-Analyse | KI-Auswertung | regelbasiert mit festen Kategorien | E5: keine Claude-API |

## Umsetzungsentscheidungen M10

| Thema | Plan | Umsetzung | Grund |
|---|---|---|---|
| Signer-Isolation | eigener Docker-Container | eigener Prozess, stdin/stdout, kein Port | Windows-Desktop ohne Docker (E8). Ehrliche Grenze: gleicher Benutzer (siehe `docs/10_live_execution.md`). |
| Jupiter-Router | `/order` | nur „metis“ (`excludeRouters=jupiterz,dflow,okx`) | RFQ ist gasless mit fremdem Gebührenzahler und zweitem Signer, bei anderen Routern sind die Transaktionen ungeprüft. Live verifiziert, dass der Ausschluss wirkt. |
| Betragsgrenze im Signer | 40 € | 50 USDC je Kauf (≥ 40 € bis EURUSD 1,25), 0,01 SOL Gebühren/Miete je Tx | Der Signer kennt keinen EUR-Kurs vom Bot (der könnte manipuliert sein). Feste Werte in Kettenwährung. |
| Jito „DontFront“ | Option | nicht umgesetzt | braucht eigenes Senden (Variante B); `/execute` landet selbst |
| Bestätigung | Antwort von `/execute` | eigene Signatur per RPC + On-Chain-Salden | unabhängig vom (nicht verifizierten) Antwortformat |
| Unklare Order | – | STUCK + kritischer Vorfall + Kaufsperre, die Neustarts überlebt, bis du sie aufhebst | Lieber eine blockierte Sitzung als ein falsch gebuchter Bestand. |

## Umsetzungsentscheidungen Handy-App

| Thema | Optionen | Umsetzung | Grund |
|---|---|---|---|
| App-Art | native App (Store), PWA | PWA, vom Bot ausgeliefert | 0 € (E6), kein Store-Konto, keine zweite Codebasis. Ein Update kommt mit dem Bot. |
| Fernzugriff | Port-Freigabe am Router, Cloud-Relay, Tailscale | `tailscale serve` (nur Tailnet), Server nur auf 127.0.0.1 | Kein offener Port, keine fremde Cloud mit Bot-Daten, gültiges HTTPS und Nutzer-Identität per Header (verifiziert in der Tailscale-Doku). |
| Funnel | – | wird erkannt und abgelehnt (kein Identitäts-Header) | Schutz vor versehentlicher Veröffentlichung |
| Rechte | voller Zugriff wie am PC | Lesen, WARNING-Freigaben, Pause/Fortsetzen/Käufe sperren, Notfall-Stopp | Ein verlorenes Handy darf nichts lockern: kein Quittieren, keine Limits, kein Live |
| Push | Web Push | Telegram bleibt der Push-Kanal | Web Push braucht Service-Worker-Push mit externem Push-Dienst. Telegram ist schon eingerichtet und getestet. |
