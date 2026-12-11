# Solana AI Memecoin Trading Bot

Windows-Desktop-App für datengetriebenen, abgesicherten Memecoin-Handel auf Solana.
Standardmodus ist **Paper Trading**. Live-Handel ist gesperrt, bis Profitabilitäts-Gates bestanden
sind und du ihn ausdrücklich freigibst.

> ⚠️ Memecoins sind hochspekulativ. Kein Filter erkennt jeden Rug-Pull, und ein Stop-Loss ist keine
> Garantie. Setze nur Geld ein, dessen Totalverlust du verkraftest.

## Status

| Meilenstein | Inhalt | Status |
|---|---|---|
| M1 | Grundsystem: Konfiguration mit festen Sicherheitsgrenzen, SQLite + Migrationen, JSON-Logging mit Secret-Maskierung, Betriebszustand/Notfall-Stopp, Health, CI | ✅ fertig |
| M2 | Datenanbindungen: Solana-RPC, Jupiter-Quotes, DexScreener, GeckoTerminal, PumpPortal, RugCheck, GoPlus, CoinGecko – mit Rate-Limit, Retry, Health; gegen echte APIs geprüft ([`docs/02_api_verification.md`](docs/02_api_verification.md)) | ✅ fertig (Helius folgt mit Key) |
| M3 | Marktscanner + Recorder: Entdeckung (PumpPortal, GeckoTerminal, DexScreener), lückenlose Snapshot-Aufzeichnung, Mindestfilter, Verkaufbarkeitstest über Jupiter-Quotes, Einbruch-Erkennung ([`docs/03_scanner.md`](docs/03_scanner.md)) | ✅ fertig |
| M4 | Security Engine: On-Chain + RugCheck + GoPlus, Token-2022-Allowlist, harte Ausschlüsse, Rug-Risk-Score 0–100, SAFE/WARNING/DANGEROUS/UNKNOWN ([`docs/04_security.md`](docs/04_security.md)) | ✅ fertig |
| M5 | Scoring 0–100 mit Datenqualität und Erklärung (Perzentile im Universum), Marktregime mit Hysterese ([`docs/05_scoring_regime.md`](docs/05_scoring_regime.md)) | ✅ fertig |
| M6 | Risk Engine (unabhängig), Portfolio/Kassenbuch, Order-Zustandsmaschine, realistische Paper-Fills, Exit Engine, Sitzungsende Option A, Recovery ([`docs/06_risk_portfolio_paper.md`](docs/06_risk_portfolio_paper.md)) | ✅ fertig |
| M7 | Strategien A/B/C (versioniert), ereignisgetriebener Backtester ohne Vorausschau, Walk-Forward, Profitabilitäts-Gate ([`docs/07_strategies_backtest.md`](docs/07_strategies_backtest.md)) | ✅ fertig |
| M8 | Sitzungsbetrieb (`run`), lokales Dashboard (8 Seiten, Token/CSRF), WARNING-Freigabe-Queue, Telegram (Long Polling), Steuer-CSV (FIFO) ([`docs/08_dashboard_telegram.md`](docs/08_dashboard_telegram.md)) | ✅ fertig (Fenster auf Windows zu prüfen) |
| M9 | Smart Money (GeckoTerminal-Trades), regelbasierte Trade-Analyse, Lernsystem mit Shadow, Freigabe und Rollback ([`docs/09_smart_money_learning.md`](docs/09_smart_money_learning.md)) | ✅ fertig |
| M10 | Live-Kette ohne Senden: Signer-Prozess (Keystore scrypt+AES-GCM, Allowlist, eigene Mainnet-Simulation, Grenzen), Jupiter `/order`→Signatur, gesperrtes `/execute`, Recovery, Wallet-Abgleich ([`docs/10_live_execution.md`](docs/10_live_execution.md)) | ✅ fertig, **nichts gesendet** |
| App | Handy-App (PWA) zum Überwachen: Kapital, Positionen, Trades, Vorfälle, WARNING-Freigaben, Pause/Notfall-Stopp. Zugriff nur über dein Tailscale-Netz ([`docs/11_mobile_app.md`](docs/11_mobile_app.md)) | ✅ fertig |
| M11 | Paper-Betrieb ≥ 100 Trades / mehrere Wochen (Sitzungen auf deinem PC) | ⏳ bei dir |
| M12 | Live-Freigabe – nur nach bestandenen Gates und deiner ausdrücklichen Zustimmung | 🔒 gesperrt |

Planung und Entscheidungen: [`docs/00_phase1_plan.md`](docs/00_phase1_plan.md), [`docs/01_decisions.md`](docs/01_decisions.md).

## Starten

```powershell
cd solana-memecoin-bot
python -m venv .venv
.venv\Scripts\activate
pip install -e ".[desktop]"
python -m memebot run            # App-Fenster mit Dashboard; der Bot läuft, solange es offen ist
python -m memebot run --headless # ohne Fenster, Dashboard im Browser
```

Details: [`docs/08_dashboard_telegram.md`](docs/08_dashboard_telegram.md). Handy-App einrichten: [`docs/11_mobile_app.md`](docs/11_mobile_app.md).

## Entwicklung

Voraussetzung: Python 3.12 oder 3.13.

```powershell
cd solana-memecoin-bot
python -m venv .venv
.venv\Scripts\activate          # Linux/macOS: source .venv/bin/activate
pip install -e ".[dev]"
python -m memebot check         # validiert Konfiguration, legt Datenbank an, prüft Zustand
python -m memebot scan --minutes 10   # Scanner mit echten Daten (nur lesend, keine Transaktionen)
python -m memebot security <MINT>     # Sicherheitsprüfung eines Tokens
python -m memebot score               # alle beobachteten Tokens bewerten, Regime messen
pytest                          # alle Tests (ohne echte API-Aufrufe)
$env:MEMEBOT_INTEGRATION=1; pytest tests/integration   # Contract-Tests gegen echte APIs (nur lesend)
ruff check src tests && mypy src
```

Daten (Datenbank, Logs) liegen unter `%LOCALAPPDATA%\memebot` (Windows) bzw.
`~/.local/share/memebot`. Mit `MEMEBOT_DATA_DIR` lässt sich das ändern.

## Konfiguration

- `config/trading.yaml`: Kapitalaufteilung (500 € = 400 Trading + 75 Reserve + 25 Gebühren), Sitzung, Paper-Simulation, Scanner, Schleifen-Takte, Telegram
- `config/risk.yaml`: Risiko-Limits, Ausführungsschutz, Sicherheitsschwellen
- `config/strategies.yaml`: Score-Gewichte (Summe 100), Strategien, Profitabilitäts-Gate

Die Werte dürfen nur **strenger** sein als die festen Grenzen in `src/memebot/config/hard_limits.py`.
Ein lockererer Wert, ein unbekannter Schlüssel oder eine falsche Summe verhindert den Start.

## Projektstruktur (wächst mit den Meilensteinen)

```
src/memebot/
  config/        Konfiguration, feste Sicherheitsgrenzen
  database/      Modelle, Migrationen (Alembic), Betriebszustand / Audit / Incidents
  monitoring/    Logging (Secret-Maskierung), Health
  market_data/   API-Adapter (HTTP-Client mit Rate-Limit/Retry/Health)
  scanner/       Entdeckung, Recorder, Filter, Verkaufbarkeitstest
  security/      Token-2022-Allowlist, Rug-Risk-Score, Klassifizierung
  scoring/       Score 0–100 mit Erklärung, Marktregime
  strategies/    Kerzen/Indikatoren, Strategien A/B/C, Versionierung
  smartmoney/    Wallet-Trades, Wallet-Bewertung, Smart-Money-Signal
  analysis/      regelbasierte Analyse abgeschlossener Trades
  learning/      Verschlechterungs-Erkennung, Varianten (OOS), Shadow, Freigabe/Rollback
  backtest/      ereignisgetriebener Backtest, Walk-Forward, Profitabilitäts-Gate, Berichte
  runtime/       Orchestrator (Sitzung), Freigabe-Queue, Steuerbefehle, Ereignisbus, Start (Fenster/headless)
  api/           lokales Dashboard-Backend (FastAPI, nur 127.0.0.1)
  web/           Dashboard (HTML/JS ohne Build)
  notify/        Telegram (Long Polling)
  tax/           Steuer-CSV (FIFO)
  signer/        Signer-Prozess: Keystore, Allowlist, Simulation, Signatur (sendet nie)
  risk/          unabhängige Risk Engine (letzte Instanz vor jeder Order)
  portfolio/     Kassenbuch, Equity, Verlust-Serien
  execution/     Order-Zustandsmaschine, Paper-Fills, Live-Executor (Senden gesperrt), Recovery, Wallet-Abgleich
  exits/         Stop, Teilgewinne, Trailing, Zwangsausstiege
  trading/       Handels-Engine (Signal -> Risk -> Fill -> Position -> Exit), Option A, Recovery
  app.py         Start-Ablauf
tests/
  unit/  risk/  security/  backtest/  execution/  integration/  fixtures/ (echte API-Antworten)
```
