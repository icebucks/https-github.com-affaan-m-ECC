# Phase 1: Research, Architektur und Entwicklungsplan

**Projekt:** Solana AI Memecoin Trading Bot · Version 1.0 „Balanced“
**Stand:** 10.12.2026 · **Status:** Freigegeben mit Änderungen. **Getroffene Entscheidungen und das neue Betriebsmodell (Windows-App, Sitzungsbetrieb, 0 € Kosten) stehen in [`01_decisions.md`](01_decisions.md). Sie gelten vor diesem Dokument.**

> Kennzeichnung in diesem Dokument
> - ✅ **verifiziert**: per Recherche in der aktuellen Anbieter-Dokumentation bestätigt (Quellen in Abschnitt 17).
> - ⚠️ **zu verifizieren**: plausibel, aber nur aus Sekundärquellen oder ohne Live-Test. Ich prüfe es beim ersten Integrationsschritt gegen die echte API. Vorher wird nichts davon als „fertig“ ausgegeben.

---

## 0. Kurzfassung

1. **Technisch machbar** sind Scanner, mehrstufige Sicherheitsprüfung, nachvollziehbares Scoring, drei regelbasierte Strategien, ein unabhängiger Risk Manager, Paper Trading mit echten Jupiter-Quotes, eine abgesicherte Ausführung, Dashboard, Telegram und Steuer-Export.
2. **Nicht garantierbar** ist Profitabilität. Die meisten automatisierten Memecoin-Strategien verlieren nach Kosten Geld. Das System ist deshalb so gebaut, dass es *nachweisen muss*, dass eine Strategie funktioniert (Paper Trading und Out-of-Sample-Tests), bevor überhaupt Live-Kapital eingesetzt werden darf. Ein mögliches Ergebnis der Testphase ist auch: „Keine Strategie besteht die Gates, Live-Handel bleibt aus.“ Das wäre ein Erfolg des Systems, kein Fehler.
3. **Drei Befunde, die du vor dem Start kennen musst:**
   - **Datenkosten im Verhältnis zum Kapital.** Ein sinnvoller Daten-Stack kostet ca. 55–140 € pro Monat. Bei 500 € Kapital müsste der Bot also **11–28 % netto pro Monat** verdienen, nur um die laufenden Kosten zu decken (Abschnitt 12). Ich schlage einen schlanken Stack vor und die Entscheidung über teurere Daten erst nach der Paper-Phase.
   - **Konflikt zwischen den Risiko-Limits.** Mit 2,50 € maximalem Verlust pro Trade und Positionen von 25–40 € läge der Stop-Loss inkl. Kosten bei nur 6–10 %. Bei Memecoins ist das in Minuten Rauschen. Die realistische Folge: Positionen von ca. **8–15 €** mit Stops von 15–25 % (Abschnitt 1, K1).
   - **Der Prototyp `memecoin-trader/` ist veraltet.** Er nutzt `lite-api.jup.ag`, das laut Jupiter-Doku Anfang 2026 abgeschaltet werden sollte. Er hat außerdem keine Transaktions-Allowlist und keinen Abgleich mit der Wallet. Er darf **nicht** live verwendet werden. Das neue System ersetzt ihn vollständig.
4. **Empfohlener Stack:**
   - Backend: Python 3.12, FastAPI, asyncio, Pydantic v2, `solana-py`/`solders`.
   - Datenbank: PostgreSQL 16.
   - Frontend: React, TypeScript, Vite.
   - Betrieb: Docker Compose.
   - Der Signer läuft als **separater, isolierter Prozess**.
   - Redis und Next.js schlage ich bewusst **nicht** vor (Begründung in Abschnitt 3).

---

## 1. Anforderungsanalyse: Konflikte und Lücken

Die drei Auftragsdokumente widersprechen sich an einigen Stellen. Wo ich auflöse, gilt: **Master Prompt > Addendum > erster Auftrag**, und immer die strengere Regel.

| # | Konflikt / Lücke | Auflösung (Vorschlag) |
|---|---|---|
| **K1** | 2,50 € Maximalrisiko pro Trade, aber Positionen von 25–40 €. Das ergibt einen Stop-Abstand inkl. Kosten von 6–10 %. Memecoins schwanken innerhalb von 5 Minuten oft um mehr als 10 %. Zusätzlich kostet ein kompletter Kauf und Verkauf (Pool-Gebühren, Slippage, Priority-Fee) typischerweise 1–3 %. | Die Positionsgröße wird **aus dem Stop berechnet**, wie im Master gefordert: `Größe = 2,50 € / (Stop % + Kosten % + Slippage-Puffer %)`. Bei 20 % Stop und 3 % Kosten sind das ≈ 10,90 €. Die 25–40 € bleiben Obergrenzen. Effektiv entstehen Positionen von ~8–15 €, und dadurch werden die 60 % Maximalinvestition praktisch nie erreicht. **Entscheidung nötig (E1).** |
| K2 | 1 % Risiko pro Trade (Auftrag 1) gegen 0,5 % (Master). 5 offene Positionen gegen 3. | Es gilt der Master: 0,5 %, max. 2,50 €, 3 Positionen. |
| K3 | Neue Coins früh erkennen gegen „UNKNOWN = kein Kauf“ und „Risk Score ≤ 10“. | pump.fun-Tokens in ihren ersten Minuten sind fast immer UNKNOWN: keine Holder-Historie, keine Daten zum Entwickler, Bonding Curve statt Pool. **Konsequenz:** Der Bot *beobachtet* Coins ab dem Launch, *kauft* aber realistisch erst nach der Migration in einen echten Pool, mit ausreichend Daten (Stunden statt Sekunden alt). „Früh“ bedeutet hier: früh in der Momentum-Phase, nicht im ersten Block. Sniping im Stil des Prototyps fällt weg. |
| K4 | Social-Media-Signale mit 10 % Gewichtung und Erwähnungen auf X. | Die X API ist seit Februar 2026 pay-per-use. Laut Sekundärquellen kostet das Lesen eines Posts etwa $0,005, eine Suchseite mit 100 Posts etwa $0,50 ⚠️. Breit für alle Kandidaten ist das zu teuer. Vorschlag: X wird nur für Kandidaten abgefragt, die schon ohne Social-Score ≥ 70 Punkte haben, mit hartem Monatsbudget (z. B. 10 $). Ohne X-Daten zählt das Kriterium als „fehlend“: Es gibt 0 Punkte und die Datenqualität sinkt, aber es gibt keine Neuverteilung der Gewichte. **Entscheidung nötig (E2).** |
| K5 | Historisches Backtesting mit Liquidität, Holdern und nicht ausführbaren Orders. | Für tote Memecoins gibt es **keine** frei verfügbare historische Liquiditäts-, Holder- oder Orderflow-Historie. Viele Datensätze enthalten nur überlebende Tokens (Survivorship Bias). Lösung: Ein **eigener Daten-Recorder ab Tag 1** zeichnet alle beobachteten Tokens auf, auch die, die sterben. Backtests laufen auf diesen selbst erhobenen Daten. Historische OHLCV-Daten von externen Anbietern nutze ich nur ergänzend für die preisbasierten Strategien B und C, mit dokumentiertem Bias. |
| K6 | 24/7 autonom, aber WARNING-Coins nur nach manueller Freigabe. | WARNING-Coins kommen in eine **Freigabe-Queue** (Dashboard und Telegram) mit Ablaufzeit (z. B. 10 Min.). Ohne Freigabe verfällt das Signal. Der autonome Betrieb handelt ausschließlich SAFE-Coins. |
| K7 | Notfall-Stopp darf nicht automatisch alles verkaufen, gleichzeitig soll bei Sicherheitsrisiken ein Ausstieg versucht werden. | Zwei Mechanismen: (a) **Globaler Notfall-Stopp**: keine neuen Orders, keine automatische Liquidation, Live-Modus gesperrt bis zur manuellen Freigabe. (b) **Token-Sicherheitsvorfall**: nur die *betroffene* Position wird verkauft, sofern sie verkaufbar ist. |
| K8 | Basiswährung EUR, Handel in SOL. | Wer freies Kapital in SOL hält, trägt das SOL-Kursrisiko auf alles. Vorschlag: Das freie Kapital liegt in **USDC**, nur die Gebührenreserve in SOL. Jupiter routet USDC → Token direkt. EUR-Werte kommen aus einem SOL/EUR- und USDC/EUR-Kurs. Alternative wäre EURC (weniger Liquidität auf Solana). **Entscheidung nötig (E3).** |
| K9 | „Self-Learning“ / „KI“. | Lernen heißt hier: statistische Auswertung, regelbasierte Fehlerklassifizierung und Walk-Forward-Parametersuche. Ein Sprachmodell (optional Claude) erzeugt **nur Erklärungen und Zusammenfassungen**. Es sitzt nie im Orderpfad. Neue Parameter landen als *Kandidatenversion* im Paper-Shadow-Betrieb und gehen erst nach deiner Freigabe live. |
| K10 | 30 Tage Paper Trading und 100 Trades. | Das muss auf **deinem Server/VPS** laufen. Diese Cloud-Session ist kurzlebig und hat außerdem keinen Netzwerkzugriff auf die Krypto-APIs (siehe Abschnitt 14). Ich liefere System, Auswertung und Bericht. Die 30 Tage selbst laufen bei dir. |
| K11 | Holder-Wachstum. | Es gibt keine kostenlose zuverlässige Quelle für die Holder-Anzahl. Die Holder-Anzahl kommt aus Birdeye ⚠️ oder wird per Helius DAS (`getTokenAccounts`, paginiert) gezählt. Letzteres ist bei großen Tokens teuer. Das Wachstum ergibt sich aus eigenen Snapshots in festen Abständen. |
| K12 | Intervalle 1 m / 5 m / 15 m / 1 h / 4 h / 24 h. | DexScreener liefert 5 m / 1 h / 6 h / 24 h. 1 m und 15 m kommen aus OHLCV-Kerzen (GeckoTerminal oder Birdeye) oder werden aus eigenen Snapshots berechnet. 4 h ist aus 1-h-Kerzen ableitbar. |

---

## 2. Ehrliche Machbarkeitsbewertung pro Anforderung

| Anforderung | Machbar? | Anmerkung |
|---|---|---|
| Scanner für neue Tokens und Pools | ✅ ja | PumpPortal-WebSocket (Launches, Migrationen), DexScreener, GeckoTerminal |
| Mint-/Freeze-Authority, Token-2022-Extensions (Transfer Fee, Permanent Delegate, Transfer Hook, Default Frozen, Mint Close Authority) | ✅ ja, zuverlässig | Direkt on-chain, keine Fremdabhängigkeit |
| Holder-Konzentration, Creator-Bestand | ✅ ja | On-chain plus Pool- und Bonding-Curve-Accounts herausrechnen |
| Liquidity Burn/Lock | ⚠️ teilweise | Bei pump.fun-migrierten Pools ist die LP per Design verbrannt. Bei anderen Pools hängt es vom Pool-Typ ab: Raydium CPMM/AMM v4 sind prüfbar, CLMM-Positionen schwer. Unbekannte Pool-Typen gelten als WARNING. |
| Honeypot / Verkaufbarkeit | ⚠️ teilweise | Auf Solana entstehen Honeypots v. a. durch Freeze Authority, Transfer Hooks, Transfer Fees und Permanent Delegate. Das ist on-chain prüfbar. Zusätzlich prüfe ich Kauf- und Verkaufs-Quote für die konkrete Positionsgröße. Nach dem Kauf wird sofort eine Verkaufstransaktion **simuliert** (`simulateTransaction`, ohne Senden). Eine 100%ige Garantie gibt es nicht. |
| Insider-Verkäufe, Liquiditätsabzug, Entwickleraktivität | ✅ ja (laufend) | Überwachung von Dev- und Top-Holder-Wallets und der Pool-Reserven |
| Verdächtige Wallet-Netzwerke, Bundles | ⚠️ heuristisch | Gemeinsame Funding-Quelle (wer hat die Wallets mit SOL befüllt), Käufe im selben Slot. Liefert Indizien, keine Beweise. |
| Wash Trading / manipuliertes Volumen | ⚠️ heuristisch | Kennzahlen wie Volumen pro eindeutiger Wallet, Hin-und-her-Trades derselben Wallets, Verteilung der Trade-Größen. Es gibt Fehlalarme in beide Richtungen. |
| Social-/X-Trend | ⚠️ teuer und verrauscht | Siehe K4 |
| Smart-Money-Bewertung | ✅ machbar, aufwendig | Helius Enhanced Transactions parsen, eigene PnL-Rekonstruktion pro Wallet |
| MEV-Schutz | ✅ teilweise | Enge Slippage, Jito „DontFront“ (offiziell „hilft, aber keine Garantie“), Messung der tatsächlichen Preiswirkung |
| Echte Liquidität für die konkrete Positionsgröße | ✅ ja | Kauf- und Verkaufs-Quote über Jupiter `/order` ohne `taker` (reine Quote) |
| Crash-Erkennung / Marktregime | ✅ ja | SOL-Trend, Breite des Memecoin-Universums, Rug-Rate, Volumen-Trend |
| Steuer-CSV | ✅ ja | Jeder Swap ist ein Tausch. FIFO-Lots, EUR-Kurs zum Zeitpunkt der Transaktion. Keine Steuerberatung. |
| Profitabilität | ❓ unbekannt | Nur durch Tests zu klären |

---

## 3. Technologie-Stack und Begründung

| Bereich | Wahl | Begründung |
|---|---|---|
| Sprache Backend | **Python 3.12** | Von dir bevorzugt. Stark bei Datenanalyse und Backtesting (pandas/polars, numpy, scipy). |
| Solana | **`solana` (solana-py) + `solders`** | Aktuelles Release benötigt Python ≥ 3.11 und hat nur einen `AsyncClient` ✅, das passt zu asyncio. `VersionedTransaction` kommt aus `solders` ✅. |
| API | **FastAPI** + Pydantic v2 | Asynchron, typisiert, OpenAPI-Doku automatisch |
| Echtzeit zum Dashboard | WebSocket (FastAPI) | Live-Positionen, Scanner, Alerts |
| Datenbank | **PostgreSQL 16** | Transaktionssicher und konsistent. Eignet sich für Zeitreihen-Snapshots (Partitionierung nach Tag). TimescaleDB ist optional, falls die Datenmenge wächst. |
| Migrationen / ORM | SQLAlchemy 2 (async) + Alembic | Versionierte, nachvollziehbare Schemaänderungen |
| Jobs / Queues | **asyncio-Tasks + PostgreSQL** | Siehe unten zu Redis |
| Frontend | **React + TypeScript + Vite**, Tailwind, Recharts/Lightweight-Charts | Siehe unten zu Next.js |
| Config | YAML (`trading.yaml`, `strategies.yaml`, `risk.yaml`) + Pydantic-Validierung | Fehlerhafte Konfiguration verhindert den Start |
| Logs | structlog (JSON) | Strukturiert, filterbar. Secrets werden zentral maskiert. |
| Tests | pytest, pytest-asyncio, hypothesis (Property-Tests für Risiko-Invarianten), respx (HTTP-Mocks) | |
| Deployment | Docker Compose: `db`, `bot`, `signer`, `api`, `web` | Health Checks, `restart: unless-stopped` |
| Secrets | Verschlüsselte Keystore-Datei (Docker Secret), Passphrase beim Start | Der Key liegt nie in Code, `.env`, Logs oder Frontend |

**Warum kein Redis (vorerst):** Single-User, 3 Positionen, wenige Dutzend Events pro Sekunde. PostgreSQL und In-Process-Queues reichen dafür. Redis wäre ein weiterer Dienst, der ausfallen kann und abgesichert werden muss, ohne Mehrwert. Falls der Bedarf später entsteht (mehrere Worker), lässt es sich nachrüsten.

**Warum Vite statt Next.js:** Das Dashboard ist eine private Single-Page-App hinter Login, ohne SEO und ohne Server-Rendering. Next.js brächte einen zusätzlichen Node-Server mit. Vite baut statische Dateien, die FastAPI direkt ausliefert. Das ist weniger Angriffsfläche und weniger Betrieb.

→ **Entscheidung nötig (E4):** Darf ich von deiner Präferenz (Redis, Next.js) abweichen?

---

## 4. API-Entscheidungen

### 4.1 Übersicht

| Anbieter | Zweck | Verifizierte Fakten | Kosten | Rolle |
|---|---|---|---|---|
| **Jupiter Swap V2** | Quotes (echte Liquidität), Swaps | ✅ Basis-URL `https://api.jup.ag/swap/v2`, Header `x-api-key`. ✅ `GET /order` liefert Quote und Transaktion, ohne `taker` nur die Quote. ✅ `POST /execute` nimmt die signierte Transaktion plus `requestId`. ✅ `GET /build` liefert rohe Instruktionen. ✅ Ultra API wird nicht mehr gepflegt. ⚠️ Laut Sekundärquelle ist `/execute` mit derselben Transaktion und `requestId` ca. 2 Minuten idempotent. | ✅ Free: 1 RPS · Developer: 25 $/Monat, 10 RPS · Launch: 100 $ · Pro: 500 $. `/execute` hat ein eigenes Kontingent. | **Primär** |
| **Helius** | RPC, WebSockets (`accountSubscribe`, `logsSubscribe`), Enhanced Transactions (Wallet-Historie), DAS | ✅ Free ~1 Mio. Credits, 10 RPS · Developer 49 $/Monat, 10 Mio. Credits, 50 RPS · Business 499 $. LaserStream (gRPC) im Mainnet erst ab Business. WebSocket-Daten werden pro MB abgerechnet (~20 Credits/MB). | 49 $/Monat empfohlen | **Primär** (RPC) |
| Öffentlicher Solana-RPC / 2. Anbieter | Fallback und Plausibilitätsabgleich | — | 0 € (Fallback) | Fallback |
| **DexScreener** | Kandidaten, Pair-Kennzahlen (5 m/1 h/6 h/24 h: Preis, Volumen, Käufe/Verkäufe, Liquidität, FDV, Market Cap) | ✅ Rate-Limits pro Endpunkt laut offizieller Referenz (Profile/Boosts: 60/min). ⚠️ Pairs/Tokens 300/min nur laut Sekundärquelle. Kein bezahlter Tarif. | 0 € | Primär (Discovery) |
| **GeckoTerminal** | OHLCV-Kerzen (1 m–1 d), neue Pools | ✅ Laut FAQ kostenlos, ca. 30 Aufrufe/min ⚠️ (Angabe evtl. veraltet), max. ~1000 Kerzen pro Abruf ⚠️. CoinGecko meldet Launchpad-Daten (pump.fun) und Honeypot-Infos. | 0 € (Demo-Key optional) | OHLCV + 2. Datenquelle |
| **PumpPortal** (nur Data-WebSocket) | Neue Launches, Trades, Migrationen in Echtzeit | ✅ `wss://pumpportal.fun/api/data`, `subscribeNewToken`. Data-API kostenlos mit Rate-Limits (Sekundärquelle). Die Trading-API nutze ich nicht: 0,5 % Gebühr, und Jupiter ist primär. | 0 € | Discovery (früh) |
| **RugCheck** | Unabhängige Risikobewertung | ⚠️ `GET /v1/tokens/{mint}/report/summary` ohne Key, `score_normalised` 0–100 (Sekundärquellen, bereits im Prototyp benutzt). Rate-Limit unbekannt (≈ 2 RPS laut Drittquelle). | 0 € | Sicherheitsquelle 2 |
| **GoPlus** | Unabhängige Token-Sicherheit (Solana, Beta) | ✅ Offizielle Doku listet die Solana Token Security API (SPL + Token-2022, Beta). ⚠️ Limits des Free-Tarifs unklar. | 0 € (Free) | Sicherheitsquelle 3 |
| **Birdeye** | Holder-Anzahl, Token-Übersicht, Security, Trades, Wallet-Daten, OHLCV | ✅ Lite 39 $/Monat (2,5 Mio. CU, 15 RPS), Starter 99 $, Premium 199 $ (WebSocket). Alternativ x402 pay-per-request ~0,003 $/Request. ⚠️ Konkrete Security-/Holder-Endpunkte noch zu prüfen. | 0–39 $ (optional) | Optional, Entscheidung nach Paper-Phase |
| **Jito Block Engine** | MEV-Schutz beim Senden | ✅ „DontFront“: Ein Account mit dem Präfix `jitodontfront` erzwingt Index 0 im Bundle. Offiziell keine Garantie gegen Sandwiches. Tip mind. 1000 Lamports. Nur geschützt, wenn über Jito gesendet. | nur Tips pro Tx | Ausführungsoption |
| **X API** | Social-Signal | ✅ pay-per-use seit Februar 2026. ⚠️ ~0,005 $ pro gelesenem Post. | Budget-Cap (E2) | Optional |
| **Telegram Bot API** | Benachrichtigungen | Standard, kostenlos | 0 € | Primär |
| **CoinGecko** (Demo-Key) | SOL/EUR- und USDC/EUR-Kurs | ⚠️ Demo: ~100 Aufrufe/min, 10.000 pro Monat | 0 € | Primär (EUR) |
| **Claude API** | Optional: Trade-Erklärungen, Wochenberichte | Nicht im Orderpfad | ~2–10 €/Monat | Optional (E5) |

### 4.2 Ausführungspfad (Jupiter)

Es gibt zwei Varianten. Meine Empfehlung ist **Variante A**, mit Variante B als Option.

- **A, `/order` + eigene Validierung + `/execute`:** Jupiter baut die Transaktion. **Vor dem Signieren** dekodiert und prüft mein Signer sie gegen eine Allowlist (Abschnitt 8) und simuliert sie gegen den aktuellen Mainnet-Zustand. Erst dann wird signiert und an `/execute` übergeben. Jupiter übernimmt Priority-Fees und das Landen der Transaktion.
- **B, `/build` + eigenes Senden über Jito mit DontFront:** Volle Kontrolle über den MEV-Schutz, aber mehr Eigenlogik für Fees, Blockhash und erneutes Senden.

Die Pipeline wird so gebaut, dass beide Varianten austauschbar sind. In der Paper-Phase wird **nichts gesendet**. Es gibt nur `/order` ohne `taker` (reine Quote) und `simulateTransaction`.

### 4.3 Ausfallverhalten

Jeder Anbieter hat einen Health-Status (ok / degraded / down) in der Datenbank. Entscheidungsregel: **Eine Kaufentscheidung braucht alle Pflichtquellen dieser Entscheidung.**

- Pflicht sind: On-Chain-RPC, Jupiter-Quote, mindestens eine Marktdatenquelle und mindestens zwei Sicherheitsquellen, davon eine on-chain.
- Fällt eine Pflichtquelle aus, gibt es **keine neuen Käufe**.
- Verkäufe und Stops laufen weiter, solange RPC und Jupiter erreichbar sind.
- Fällt Jupiter aus, gibt es einen Alarm. Ein direkter Pool-Swap als Notausgang ist für v1 *nicht* geplant: zu viel Angriffsfläche.

---

## 5. Systemarchitektur

### 5.1 Prozesse (Docker Compose)

```
┌────────────────────────── bot (Python, asyncio) ───────────────────────────┐
│ Scanner → Market Data → Security Analyzer → Scoring → Strategy Engine      │
│                                                    │                        │
│                Regime Detector ───────────────────►│                        │
│                                                    ▼                        │
│                     ┌──────────── RISK ENGINE (letzte Instanz) ──────────┐  │
│                     │ Limits · Sizing · Kapital-Reservierung · Kill-Switch│ │
│                     └───────────────────┬────────────────────────────────┘  │
│                                         ▼                                   │
│  Execution Engine (Order-State-Machine, Quote, Liquiditäts-Sim, Validierung)│
│        │   Paper: Fill-Simulator          Live: ─────► signer (Unix-Socket) │
│        ▼                                                                    │
│  Portfolio Manager ◄── Reconciler (Wallet-Abgleich on-chain, alle 60 s)     │
│  Position Monitor (Exits, laufende Security) · Trade Analyzer · Recorder    │
│  Notifier (Telegram) · Health/Watchdog                                      │
└─────────────────────────────────────────────────────────────────────────────┘
   signer  – eigener Container, hält als EINZIGER den Key, kein Netzwerk nach
             außen, prüft jede Tx erneut gegen die Allowlist, signiert nur Swaps
   api     – FastAPI (REST + WebSocket) fürs Dashboard, Login
   web     – statisches React-Dashboard (von api ausgeliefert)
   db      – PostgreSQL 16 (Volume, tägliches Backup)
```

**Warum ein separater Signer:** Selbst wenn Bot-Logik, eine Abhängigkeit oder das Dashboard kompromittiert sind, kann der Signer nur Transaktionen signieren, die (1) ausschließlich erlaubte Programme aufrufen, (2) in der Simulation nur erwartete Saldenänderungen der eigenen Wallet zeigen und (3) innerhalb harter Betragsgrenzen liegen. Er hat **keine** Funktion für Transfers und gibt den Key nie heraus.

### 5.2 Entscheidungspipeline (Kauf)

1. **Discovery:** Ein Token taucht auf (neuer Pool, Migration, Trend, Smart-Money-Kauf).
2. **Mindestfilter:** Es gibt einen handelbaren Markt, die Liquidität liegt über der Mindestgrenze, eine Verkaufs-Quote existiert und die Daten sind plausibel. Sonst bleibt der Token im Status „beobachten“.
3. **Security Gate (hart):** Klassifizierung SAFE / WARNING / DANGEROUS / UNKNOWN plus Risk Score 0–100. Nur SAFE mit Risk ≤ 10 geht weiter, WARNING kommt in die Freigabe-Queue.
4. **Scoring:** 0–100 mit Datenqualität und Erklärung. Ein Score ≥ 80 bedeutet nur „Kandidat“.
5. **Strategie-Signal:** A, B oder C muss ein Einstiegssignal liefern, ihre Bedingungen müssen erfüllt sein und die Strategie muss *aktiviert* sein (Profitabilitäts-Gate).
6. **Regime-Filter:** Bei RISK_OFF oder CRASH gibt es keine Käufe.
7. **Liquiditäts-Simulation:** Jupiter-Quote Kauf → Menge → Verkaufs-Quote für genau diese Menge. Daraus folgen Round-Trip-Verlust, Preiswirkung und erwarteter Nettoerlös.
8. **Mindest-Profitabilität:** Netto-Chance-Risiko-Verhältnis ≥ 2,0 nach allen Kosten (konfigurierbar).
9. **Risk Engine:** Prüft alle Limits und reserviert das Kapital **atomar** (DB-Transaktion mit Sperre). Nur sie kann eine Order freigeben.
10. **Execution:**
    - Paper: Fill-Simulation.
    - Live: Order-State-Machine → Validierung → Signer → Senden → Bestätigung → Saldo verifizieren.
11. **Portfolio:** Position anlegen mit den *tatsächlichen* Werten aus der On-Chain-Transaktion.

---

## 6. Datenbankdesign (PostgreSQL)

Zentrale Tabellen (vereinfacht, alle mit `created_at`; Geldbeträge als `NUMERIC`, Token-Mengen als Rohwert in Basiseinheiten `NUMERIC(40,0)` plus `decimals`):

| Tabelle | Inhalt / wichtige Spalten |
|---|---|
| `tokens` | mint (PK), symbol, name, decimals, program (spl/token2022), created_at_chain, launch_source, first_seen |
| `pools` | address (PK), mint, dex, pool_type, quote_mint, created_at_chain, lp_status (burned/locked/unknown) |
| `market_snapshots` | mint, ts, price_usd, price_sol, liquidity_usd, mcap, fdv, vol_{5m,1h,6h,24h}, buys/sells_{5m,1h}, unique_buyers, holder_count, source · **partitioniert nach Tag** |
| `ohlcv` | mint, interval, ts, o/h/l/c, volume, source |
| `security_reports` | id, mint, ts, classification, risk_score, data_quality, flags (JSONB pro Quelle), sources_ok[], hard_fail_reasons[] |
| `scores` | id, mint, ts, score, data_quality, components (JSONB: Teilscore, Rohwerte, Gewicht), explanation (Text), scoring_version |
| `signals` | id, mint, strategy, strategy_version, ts, decision (buy/watch/skip), reasons (JSONB), regime |
| `approvals` | signal_id, status (pending/approved/rejected/expired), expires_at, decided_by |
| `orders` | id, **idempotency_key (UNIQUE)**, position_id, side, intent, state, quote (JSONB), expected_out, max_slippage_bps, created/updated |
| `transactions` | signature (PK), order_id, state, blockhash, last_valid_block_height, fee_lamports, priority_fee, jito_tip, raw_meta (JSONB), error |
| `fills` | order_id, signature, in_amount, out_amount, price, price_impact_bps, realized_slippage_bps, fees_eur |
| `positions` | id, mint, strategy, strategy_version, status (open/closing/closed/stuck), qty_raw, avg_entry, cost_basis_eur, stop_price, trail_state (JSONB), tp_stages_done, security_status, opened/closed |
| `position_events` | position_id, ts, type (stop_moved, tp_partial, security_alert, …), data |
| `trade_journal` | position_id (PK), Einstiegs-/Ausstiegssignale, Score, Security beim Einstieg, Bruttoergebnis/Netto, Gebühren, Slippage, Haltedauer, Regime, Coin-Alter, Liquiditätsklasse, **error_categories[]**, analysis (Text), MAE/MFE (größter Buchverlust und größter Buchgewinn während der Haltedauer) |
| `portfolio_snapshots` | ts, equity_eur, free_eur, invested_eur, sol_reserve, realized/unrealized, fees_cum, drawdown |
| `tax_lots` / `tax_events` | FIFO-Lots pro Token: Anschaffungszeitpunkt, Menge, EUR-Kosten · Veräußerungen mit Zuordnung zu Lots, EUR-Erlös, Gebühren, Haltedauer |
| `tracked_wallets` / `wallet_trades` / `wallet_scores` | Adresse, Label, Quelle · rekonstruierte Trades · Score mit Komponenten und Zeitraum |
| `regime_states` | ts, regime, Kennzahlen (JSONB) |
| `strategy_versions` | strategy, version, params (JSONB), status (candidate/paper/approved/live/retired), parent, created_by, Validierungsergebnisse |
| `config_versions` | Hash und Inhalt jeder geladenen Konfiguration |
| `system_state` | mode (paper/live), trading_enabled, buys_blocked, kill_switch, kill_reason, live_unlock_required |
| `incidents` / `alerts` | Typ, Schwere, Daten, Bestätigung |
| `api_health` | Anbieter, Status, Latenz, Fehlerquote, letzte Prüfung |
| `audit_log` | Wer/was hat wann welche Einstellung, welchen Modus, welche Freigabe geändert (unveränderlich, nur INSERT) |

**Konsistenzregeln:**
- Kapital-Reservierungen und Order-Erzeugung laufen in *einer* DB-Transaktion mit `SELECT … FOR UPDATE` auf `system_state`. Dadurch können parallele Kaufentscheidungen nie mehr Kapital reservieren, als vorhanden ist.
- Ein UNIQUE-Index auf `orders.idempotency_key` verhindert doppelte Orders.

---

## 7. Fachlogik im Detail

### 7.1 AI Scoring Engine (0–100)

Jedes der 8 Kriterien liefert einen Teilscore von 0–100. Er wird über **Perzentile im rollierenden Universum** der zuletzt beobachteten Tokens normalisiert und dann gewichtet (Gewichte in `strategies.yaml`).

| Kriterium | Gewicht | Kennzahlen (bewusst nicht überlappend) |
|---|---|---|
| Momentum | 20 | Nur Preis: Rendite 5 m / 15 m / 1 h, Steigung, Konsistenz (Anteil positiver 1-m-Kerzen). Volumen fließt hier *nicht* ein. |
| Handelsvolumen | 15 | Volumen-Beschleunigung (5 m gegen Ø 1 h), Volumen/Liquidität. Gedeckelt, damit gepumptes Volumen nicht dominiert. |
| Liquidität | 15 | Absolute Liquidität, Liquiditätstrend, **Round-Trip-Verlust für die Positionsgröße** |
| Käufer/Verkäufer | 10 | Kauf/Verkauf-Verhältnis nach Anzahl *und* Volumen, eindeutige Käufer |
| Holder-Wachstum | 10 | Δ Holder über 1 h / 4 h, neue Holder pro Volumen |
| Wallet-Analyse | 10 | Smart-Money-Beteiligung (gewichtet nach Wallet-Score), keine Insider-Muster |
| Marktstruktur | 10 | Höhere Hochs/Tiefs, Abstand zum lokalen Hoch (Überdehnung), Volatilität |
| Social | 10 | Siehe K4 |

- **Fehlende Daten:** Der Teilscore ist 0, das Gewicht zählt als „fehlend“. **Datenqualität = Summe der vorhandenen Gewichte.** Für einen Kauf ist eine Datenqualität ≥ 80 % Pflicht (konfigurierbar).
- **Manipulationsverdacht:** Steigt z. B. das Volumen pro eindeutiger Wallet stark an, wird der Volumen-Teilscore halbiert und ein Flag gesetzt.
- **Erklärung:** Pro Coin wird eine Liste der Teilscores mit Rohwerten und Begründung gespeichert, z. B. „Volumen +340 % ggü. 1-h-Schnitt (Perzentil 92)“.
- **Kategorien:** 90–100 / 80–89 / 70–79 / 50–69 / < 50, wie vorgegeben. Kein Score löst allein einen Kauf aus.

### 7.2 Token Security Engine und Rug-Risk-Score

**Harte Ausschlüsse** (sofort DANGEROUS, Risk = 100):
- Mint Authority aktiv
- Freeze Authority aktiv
- Token-2022 mit Permanent Delegate, Transfer Hook, Default-Frozen-State oder Transfer Fee > 0
- Verkaufs-Quote nicht vorhanden
- Round-Trip-Verlust über dem Limit (z. B. > 8 %)
- Liquiditätsabzug > X % in Y Minuten
- Dev-/Insider-Abverkauf über der Schwelle
- Eine externe Quelle meldet kritisch, und der Befund lässt sich nicht widerlegen

**Weiche Faktoren** (gewichtet zum Risk Score):
- Top-10-Holder-Anteil (ohne Pool und Bonding Curve) und Creator-Bestand
- Wallet-Cluster mit gemeinsamer Funding-Quelle
- Käufe im selben Slot (Bundles)
- Metadaten änderbar (Update Authority vorhanden)
- Unbekannter Pool-Typ oder LP nicht verbrannt
- Indizien für Wash Trading
- Sehr junges Alter
- Abweichungen zwischen den Quellen

**Klassifizierung:**
- **UNKNOWN**, wenn On-Chain-Kernprüfungen fehlen oder weniger als 2 unabhängige Quellen erfolgreich waren.
- **DANGEROUS** bei harten Ausschlüssen oder Risk ≥ 50.
- **WARNING** bei Risk 11–49 oder unvollständigen Daten.
- **SAFE** nur bei Risk ≤ 10, vollständigen Daten und ohne kritische Flags.

Bei abweichenden Quellen gilt immer die strengere Bewertung.

**Laufende Überwachung offener Positionen:**
- Pool-Reserven, Dev- und Top-Holder-Wallets per WebSocket
- Authorities alle N Minuten
- Verkaufs-Quote bei jedem Monitor-Tick

Bei einem kritischen Befund läuft das 6-Schritte-Protokoll aus dem Addendum (Abschnitt 4E).

### 7.3 Strategien (konkretisiert, alle Parameter in `strategies.yaml`)

- **A, Early Momentum:**
  - Volumen 15 m ≥ k × Ø-Volumen 1 h
  - Eindeutige Käufer steigen in 3 aufeinanderfolgenden 5-m-Fenstern
  - Liquidität steigt über 1 h
  - Kein einzelner Trade > z % des 15-m-Volumens (Schutz vor Signalen aus einer einzigen großen Transaktion)
  - Preis höchstens +x % über VWAP (keine überdehnten Einstiege)
- **B, Breakout:**
  - Konsolidierung: Spanne von N Kerzen ≤ r % bei sinkender Volatilität
  - Schluss über dem Spannen-Hoch plus Puffer
  - Volumen der Ausbruchskerze ≥ m × Durchschnitt
  - Einstieg nur, wenn die Kerze nicht mehr als u % über dem Ausbruchsniveau liegt (Anti-FOMO)
  - Stop unter dem Spannen-Tief
- **C, Trend Following:**
  - Höhere Hochs und Tiefs auf 5-m-/15-m-Swing-Punkten
  - EMA-Fast > EMA-Slow, beide steigend
  - Pullback-Einstieg an EMA/VWAP
  - Ausstieg bei Bruch des letzten höheren Tiefs (Trendbruch)

**Gemeinsamer Ausstieg (Exit Engine):**
- Initialer Stop über die ATR (Volatilität), innerhalb der Spanne [min, max]
- Teilverkauf von 25 % bei +20 % und weitere 25 % bei +40 %
- Der Rest läuft mit ATR-basiertem Trailing Stop
- Weitere Verkaufsgründe: Momentum-Verfall (Score-Abfall, Käufer/Verkäufer kippt), Liquiditätsabzug, Sicherheitsalarm, maximale Haltedauer
- Nachkäufe in verlierende Positionen sind **deaktiviert** (hart im Code, nicht konfigurierbar).

**Strategievergleich:**
- Alle Kennzahlen werden pro Strategie und Version gespeichert.
- **Profitabilitäts-Gate:** Eine Strategie ist für Live erst aktivierbar, wenn alle Bedingungen erfüllt sind:
  - Netto-Erwartungswert > 0 im Out-of-Sample-Test
  - Profit Factor > 1,2 (Vorschlag)
  - Maximaler Drawdown < 15 %
  - Mindestens 50 Trades (Vorschlag)
  - Stabil über mindestens 2 Marktregime
- **Degradations-Monitor:** Ist der rollierende Erwartungswert über die letzten 20 Trades negativ und das statistisch belastbar (Bootstrap-Konfidenz), wird die Strategie automatisch pausiert und es gibt einen Alarm.

### 7.4 Marktregime und Crash-Erkennung

Eingangsgrößen:
- SOL-Rendite über 1 h / 4 h / 24 h und SOL-Volatilität
- Breite: Anteil der Top-N-Memecoins mit positiver 1-h-Rendite
- Gesamtvolumen der Memecoins gegen den 7-Tage-Schnitt
- **Rug-Rate:** Anteil der gescannten Tokens mit Liquiditätsabzug oder DANGEROUS-Status in den letzten 24 h
- Rate neuer Tokens

Daraus ergeben sich vier Regime:

| Regime | Positionsgröße | Max. Positionen | Käufe |
|---|---|---|---|
| RISK_ON | 100 % | 3 | normal |
| NEUTRAL | 60 % | 2 | normal |
| RISK_OFF | — | — | keine neuen Käufe |
| CRASH / SCAM_WAVE | — | — | keine Käufe, Alarm, engere Überwachung der offenen Positionen |

Ein Wechsel nach oben erfordert eine Bestätigung über mindestens 2 Messintervalle (Hysterese).

### 7.5 Risk Engine (unabhängig, letzte Instanz)

- **Eigenes Modul ohne Abhängigkeiten zu Scoring und Strategien.** Es bekommt eine `OrderIntent` und liefert `Approve(size)` oder `Reject(reason)`. Strategien erzeugen nur Intents und können selbst nicht ausführen. Das wird durch eine Architektur-Testregel abgesichert (Import-Verbot).
- **Positionsgröße** ist das Minimum aus:
  - Risikobudget / (Stop % + Round-Trip-Kosten % + Slippage-Puffer %)
  - 40 € Maximum
  - Liquiditätsgrenze (Preiswirkung ≤ 1 %)
  - freies Kapital
  - verbleibender Spielraum bis 60 % Investitionsquote
  - Faktor des aktuellen Regimes
- **Limits:**
  - Tag −2 % und Woche −5 %, gemessen am Equity-Wert zu Beginn des Tages bzw. der Woche, **realisiert + unrealisiert**
  - 3 Positionen
  - 10 % pro Coin
  - Cooldown: 2 Verluste in Folge → 60 Min. Pause, 3 in Folge → Rest des Tages
- **Kill-Switch-Auslöser:**
  - Verlustlimit erreicht
  - Wallet-Abweichung (der Reconciler findet Bestände oder Transaktionen, die nicht vom Bot stammen)
  - Datenfeed weg > N Sek.
  - Inkonsistente Preise (Quellen weichen > x % ab)
  - Fehlerquote der Ausführung > y %
  - Kritischer Sicherheitsvorfall
- **Nach einem Kill:**
  - `live_unlock_required = true`
  - Neustart nur im Paper-Modus
  - Live erst nach manueller Freigabe mit Bestätigungstext

### 7.6 Order Execution (Idempotenz und Replay-Schutz)

Die Order durchläuft diese Zustände:

```
CREATED → RISK_APPROVED → QUOTED → VALIDATED → SIGNED → SUBMITTED → CONFIRMED → RECONCILED
                                   ↘ REJECTED              ↘ FAILED / EXPIRED
```

- Jede Order hat einen `idempotency_key` (Position + Absicht + Stufe).
- **Erneut gesendet wird nur dieselbe signierte Transaktion.** Eine *neue* Transaktion für dieselbe Absicht gibt es erst, wenn feststeht, dass die alte nicht gelandet ist: Die aktuelle Blockhöhe liegt über `last_valid_block_height`, und `getSignatureStatuses` bestätigt nicht. Eine verspätete Bestätigung führt damit nie zu einem Doppelkauf.
- Retries sind begrenzt (max. 2 neue Transaktionen pro Absicht), danach Alarm und Status `stuck`.
- **Nach dem Landen** liest das System das tatsächliche Ergebnis aus `meta.pre/postTokenBalances` und den Lamport-Änderungen und verbucht es so. Erwartete Werte werden nie verbucht.
- **Preisprüfung:** Keine Ausführung, wenn die Quote mehr als x % vom unabhängigen Marktpreis abweicht oder die Quote älter als t Sekunden ist.
- **Nach jedem Verkauf** wird der leere Token-Account geschlossen. Die Miete (~0,00204 SOL pro Account) fließt dabei an die eigene Wallet zurück. Bei 10–15-€-Positionen ist das relevant.

### 7.7 Portfolio Manager und Recovery

- **Reconciler** (alle 60 s und nach jedem Neustart):
  - Liest SOL, USDC und alle Token-Accounts der Wallet sowie die letzten Signaturen.
  - Gleicht sie mit DB-Positionen und Orders ab.
  - Bei Abweichung: Käufe blockieren und Alarm auslösen.
- **Recovery beim Start:**
  1. Offene Orders im Zustand SUBMITTED oder SIGNED anhand der Signatur und Blockhöhe auflösen.
  2. Positionen aus den On-Chain-Beständen rekonstruieren.
  3. Unbekannte Bestände als „fremd“ markieren. Sie werden nie automatisch gehandelt.
  4. Erst danach den Handel freigeben.

### 7.8 Paper Trading (realistische Simulation)

- **Kauf:**
  1. Jupiter `/order`-Quote ohne `taker` zum Entscheidungszeitpunkt holen.
  2. Konfigurierbare Latenz simulieren (z. B. 2–6 s).
  3. **Erneute Quote** holen. Der Fill erfolgt zur zweiten Quote, abzüglich eines Slippage-Zuschlags und geschätzter Netzwerk- und Priority-Fees.
- **Fehlgeschlagene Transaktionen:** Mit einstellbarer Wahrscheinlichkeit (Startwert 5 %, später aus Live-Daten kalibriert) wird ein Fehlschlag simuliert, inklusive verlorener Fee.
- **Verkauf:** Quote für die tatsächlich gehaltene Menge. Gibt es keine Route oder liegt der Round-Trip-Verlust über dem Limit, wird die Position als „nicht verkaufbar“ markiert und das als Verlust weitergeführt, nicht beschönigt.
- Es gibt **keine Fills zum zuletzt angezeigten Preis.**

### 7.9 Backtesting

- **Event-getriebene Engine:** Dieselben Strategie-, Risk- und Exit-Module wie live, mit einer simulierten Uhr.
- Kein Zugriff auf zukünftige Daten: Der Datenzugriff erfolgt nur über einen Zeitstempel-Cursor, abgesichert durch einen Test.
- **Kostenmodell:** Pool-Gebühr, Preiswirkung aus der Liquiditätskurve (Constant-Product-Näherung), Priority-Fee, Fehlschläge, Verzögerung, nicht ausführbare Verkäufe bei Liquiditätsverlust.
- **Walk-Forward:** zeitlich getrennte Train-, Validierungs- und Test-Fenster. Ergebnisse als Bericht pro Lauf in `docs/backtests/`.
- **Datenbasis:** eigener Recorder (inkl. toter Tokens, siehe K5) plus externe OHLCV-Daten als Ergänzung mit Bias-Hinweis.

### 7.10 Trade-Analyse und Lernsystem

- **Trade-Analyse:** Jeder geschlossene Trade bekommt automatisch Fehlerkategorien, die aus Daten *berechenbar* sind. Beispiele:
  - „Spät eingestiegen“: Einstieg nach > x % des Anstiegs der letzten 1 h
  - „Lokales Hoch gekauft“: MFE (größter Buchgewinn) < 2 % und MAE (größter Buchverlust) erreicht Stop
  - „Stop zu eng“: Stop ausgelöst und der Preis lag innerhalb von 30 Min. > Stop-Abstand über dem Einstieg
  - „Slippage unterschätzt“: realisiert > erwartet + Toleranz
  - „Insider-Verkauf“: Dev-/Top-Holder-Verkäufe während der Haltedauer

  Kategorien, die nicht berechenbar sind, werden nicht erfunden.
- **Lernzyklus (wöchentlich oder manuell):**
  1. Auswertung pro Kategorie, Strategie, Regime, Coin-Alter und Liquiditätsklasse.
  2. Walk-Forward-Parametersuche mit Regularisierung (kleine Parametergitter, Mindest-Tradezahl).
  3. Ergebnis ist eine **Kandidatenversion** in `strategy_versions`, die im Paper-Shadow-Betrieb parallel zur aktiven Version läuft.
  4. Dashboard-Bericht.
  5. Übernahme nur nach deiner Freigabe. Rollback auf jede frühere Version ist möglich.
- **Hart im Code:** Weder das Lernsystem noch ein LLM können Sicherheitsregeln, Risiko-Limits oder die Allowlist ändern. Diese Werte liegen in einem eigenen, schreibgeschützten Konfigurationsbereich und sind durch Tests abgesichert.

### 7.11 Steuer-Export (Deutschland)

- Jeder Swap wird als Tausch erfasst: Zeitstempel (UTC und lokal), Token-Adresse, Menge, Gegenwert in EUR, Gebühren in EUR, Signatur und FIFO-Lot-Zuordnung mit Haltedauer.
- Der CSV-Export ist für Steuerberater oder Steuer-Tools gedacht.
- Hinweis, keine Beratung: Private Veräußerungsgeschäfte mit Haltedauer < 1 Jahr sind nach § 23 EStG steuerpflichtig (Freigrenze 1.000 € pro Jahr seit 2024). Bitte von einem Steuerberater bestätigen lassen.

---

## 8. Wallet- und Transaktionssicherheit

- **Separate Trading-Wallet**, befüllt nur mit dem Trading-Kapital. Der Bot hat **keinen Code-Pfad für Auszahlungen oder Transfers** an fremde Adressen.
- **Key-Speicherung:** Verschlüsselter Keystore als Docker Secret, nur im `signer`-Container geladen. Die Passphrase wird beim Start interaktiv eingegeben oder kommt aus einem Secret-Manager. Der Key liegt nie im Code, in der `.env`, in Logs oder im Frontend. Ein Log-Filter maskiert Base58-Strings der Länge eines Schlüssels.
- **Allowlist im Signer** (konfiguriert, aber nur per Deployment änderbar):
  - Erlaubte Top-Level-Programme: Jupiter-Aggregator ⚠️ (Program-ID wird bei der Integration gegen die Doku verifiziert), ComputeBudget, Token, Token-2022, Associated Token Account, System (nur `CreateAccount`/`Transfer` für das eigene WSOL-Konto und den Jito-Tip an bekannte Tip-Accounts).
  - Verboten: `SetAuthority`, `Approve`/Delegation, `CloseAccount` mit fremdem Ziel, System-Transfers an andere Adressen.
  - Address Lookup Tables werden aufgelöst. Aufgerufene Programme müssen ohnehin in den statischen Keys stehen.
- **Simulation vor dem Signieren:** `simulateTransaction` mit Abruf der eigenen Accounts. Die SOL-/USDC-Abnahme muss ≤ geplant + max. Fees sein, und es darf nur der erwartete Token zunehmen. Sonst gibt es keine Signatur und einen Alarm.
- **Betragsgrenzen im Signer:** max. 40 € pro Transaktion (in Lamports/USDC umgerechnet, mit Sicherheitsaufschlag) und max. N Transaktionen pro Stunde. Diese Grenzen gelten unabhängig vom Bot.
- **Erkennung fremder Aktivität:** Jede Signatur der Wallet, die nicht in `transactions` steht, löst einen Kill-Switch aus.
- **Dashboard:** Login (Passwort plus optional TOTP), standardmäßig nur auf `127.0.0.1` erreichbar. Fernzugriff nur über einen VPN- oder SSH-Tunnel. Schreibende API-Aufrufe brauchen CSRF-Schutz, und es gibt ein Audit-Log.
- **Live-Aktivierung:** Alle drei Bedingungen müssen erfüllt sein:
  1. `LIVE_TRADING_ALLOWED=true` im Deployment
  2. Mindestens eine Strategie hat das Profitabilitäts-Gate bestanden
  3. Manuelle Bestätigung mit Freitext im Dashboard

---

## 9. Dashboard (React)

Die Seiten setzen deine Vorgaben vollständig um:

| Seite | Inhalt |
|---|---|
| **Overview** | Startkapital, Equity, frei/investiert, Tag/Woche/Monat/gesamt (netto), Gebühren, Bot-Status, Regime |
| **Live Scanner** | Tabelle mit Score, Datenqualität, Security-Badge, Signal. Klick öffnet eine Detailansicht mit Score-Erklärung und Security-Bericht. |
| **Active Trades** | Einstieg, aktueller Kurs, Größe, PnL, Stop, Trailing, TP-Stufen, Haltedauer, Kaufgrund, Security-Status |
| **Analytics / Profitability Center** | Kennzahlen aus dem Addendum, Equity-Kurve, Drawdown, Aufschlüsselung nach Strategie, Regime, Coin-Alter und Liquiditätsklasse |
| **Trade Analysis** | Jeder Trade einzeln: Chart mit Ein- und Ausstieg, Signale, Kosten, Fehlerkategorien, Erklärung |
| **AI Learning Center** | Fehlermuster, Verlustursachen, Kandidatenversionen, Validierungsergebnisse, Freigabe-Buttons |
| **Security Center** | Ausgeschlossene Coins mit Gründen, Rug-Ereignisse, verdächtige Wallets, Status offener Positionen |
| **Smart Money** | Beobachtete Wallets mit Score und Historie |
| **Bot Control** | Start/Pause, Käufe blockieren, Paper/Live, Notfall-Stopp, Limits, Freigabe-Queue, Steuer-Export |

Das Dashboard ist responsiv (Desktop und Smartphone), hat ein dunkles Theme und wird per WebSocket live aktualisiert.

## 10. Telegram

Nachrichten gibt es für alle Ereignisse aus Master-Abschnitt 13, jeweils mit Token, Kurs, Größe, Grund, Score/Risk und Link (Solscan/DexScreener). Für WARNING-Freigaben gibt es optional Inline-Buttons „Freigeben/Ablehnen“, nur für deine Chat-ID. Ein Rate-Limit sorgt dafür, dass Spam zu Sammelmeldungen zusammengefasst wird. Telegram ist nur ein zusätzlicher Kanal, die Sicherheitskontrolle hängt nicht davon ab.

## 11. Monitoring

- JSON-Logs (structlog)
- `/health` (liveness) und `/ready` (DB, RPC und Pflicht-APIs ok)
- Docker Health Checks mit `restart: unless-stopped`
- Watchdog: Bleibt der Monitor-Loop > 30 s ohne Takt, gibt es einen Alarm, und Käufe werden blockiert.
- API-Health-Tabelle
- Tägliches DB-Backup
- Optional: Uptime Kuma oder Healthchecks.io für einen externen Heartbeat

---

## 12. Kostenplanung

### 12.1 Laufende Kosten pro Monat (Stand der Recherche, ⚠️ vor Buchung prüfen)

| Posten | Paper-Phase (schlank) | Live (empfohlen) | Live (komfortabel) |
|---|---|---|---|
| VPS (z. B. 4 vCPU / 8 GB) | ~8 € | ~8 € | ~15 € |
| Helius | 0 € (Free, knapp) → 49 $ | 49 $ | 49 $ |
| Jupiter | 0 $ (Free, 1 RPS) | 0–25 $ | 25 $ |
| Birdeye | 0 $ | 0–39 $ | 99 $ |
| DexScreener, GeckoTerminal, PumpPortal-Data, RugCheck, GoPlus, Telegram, CoinGecko Demo | 0 € | 0 € | 0 € |
| X API (Budget-Cap) | 0 $ | 0–10 $ | 20 $ |
| Claude API (Erklärungen, optional) | 0–5 € | 0–5 € | 10 € |
| **Summe ca.** | **~8–55 €** | **~55–115 €** | **~200 €** |

### 12.2 Kosten pro Trade

- Netzwerk-Grundgebühr (minimal), Priority-Fee und eventuell Jito-Tip: ca. 0,0001–0,001 SOL pro Transaktion, je nach Netzlast.
- Pool-Gebühren je nach DEX und Pool ca. 0,25–1 % pro Swap ⚠️. Sie werden pro Quote exakt ermittelt.
- Miete für den Token-Account: ~0,00204 SOL, beim Schließen erstattet.

### 12.3 Break-even

| Monatliche Kosten | Nötige Netto-Monatsrendite auf 500 € |
|---|---|
| 55 € | 11 % |
| 115 € | 23 % |

Diese Rendite muss *nach* den Handelskosten verdient werden. Das ist ambitioniert. Meine Empfehlung:
1. Paper-Phase mit dem schlanken Stack.
2. Die Auswertung zeigt dann, welche Daten wirklich einen Mehrwert bringen.
3. Danach bewusst entscheiden: Kapital erhöhen, Kosten senken oder das Projekt als Lern- und Analysesystem betreiben.

**Entscheidung nötig (E6).**

---

## 13. Risikoregister

| ID | Risiko | W | A | Maßnahme |
|---|---|---|---|---|
| R1 | Strategien sind nach Kosten nicht profitabel | hoch | hoch | Profitabilitäts-Gates, Live bleibt aus, ehrlicher Bericht |
| R2 | Rug-Pull trotz Prüfung (neue Methoden) | mittel | hoch | Mehrquellen-Prüfung, kleine Positionen, laufende Überwachung, max. 10 % pro Coin |
| R3 | Totalverlust einzelner Positionen (Liquidität weg, Verkauf blockiert) | mittel | mittel | Größenbegrenzung, Stuck-Status, Verlust wird ehrlich verbucht |
| R4 | Key-Kompromittierung | niedrig | sehr hoch | Separater Signer, Allowlist, Betragsgrenzen, separate Wallet mit begrenztem Kapital |
| R5 | Doppelte Transaktionen (Retry, Neustart) | mittel | hoch | Order-State-Machine, Idempotenz, Blockhash-Ablauf-Regel, Tests |
| R6 | API-Änderung oder Abschaltung (Beispiel: Jupiter lite-api) | hoch | mittel | Adapter-Schicht, Contract-Tests gegen echte APIs, Health-Monitoring, Fallbacks |
| R7 | Falsche oder veraltete Marktdaten | mittel | hoch | Abgleich mehrerer Quellen, Prüfung des Datenalters, Käufe bei Inkonsistenz blockieren |
| R8 | Rate-Limits und Credit-Verbrauch höher als geplant | mittel | mittel | Budget-Zähler pro Anbieter, Drosselung, Caching, Alarm bei 80 % |
| R9 | MEV/Sandwich verschlechtert die Fills | mittel | mittel | Enge Slippage, DontFront/Jupiter-Landing, Messung der Fill-Qualität |
| R10 | Overfitting im Lernsystem | hoch | hoch | Walk-Forward, Out-of-Sample, Mindest-Tradezahl, Shadow-Betrieb, manuelle Freigabe |
| R11 | Zu wenig Trades für Statistik (strenge Filter) | hoch | mittel | Testphase verlängern, keine künstlichen Trades, Kennzahlen mit Konfidenzintervallen |
| R12 | SOL- oder USDC-Kursrisiko auf das freie Kapital | mittel | mittel | Freies Kapital in USDC (E3), Bewertung in EUR |
| R13 | Systemausfall bei offener Position | mittel | hoch | Recovery, Watchdog, Restart-Policy, Telegram-Alarm |
| R14 | Dashboard von außen erreichbar | niedrig | hoch | Nur localhost plus Tunnel, Login, CSRF, Audit-Log |
| R15 | Rechtliche/steuerliche Fehler | mittel | mittel | Vollständiges Journal und CSV, Hinweis auf Steuerberatung |
| R16 | Abhängigkeit von Gratis-APIs ohne SLA (DexScreener, RugCheck, GoPlus, PumpPortal) | hoch | mittel | Mehrere Quellen, kontrollierter Ausfall (keine Käufe statt blinder Käufe) |

W = Wahrscheinlichkeit, A = Auswirkung

---

## 14. Teststrategie

| Ebene | Inhalt |
|---|---|
| **Unit** (`tests/unit`) | Scoring (Gewichte, fehlende Daten, Erklärung), Security-Klassifizierung (jede harte Regel), Exit-Logik, Indikatoren, FIFO-Steuer-Lots |
| **Risk** (`tests/risk`) | Property-Tests (hypothesis) für Invarianten, unter anderem: Kapital nie überbucht, auch bei 100 parallelen Intents · keine Order ohne Approve · Limits Tag/Woche · Cooldown · Kill-Switch sperrt Live dauerhaft · kein Nachkauf in Verlustpositionen |
| **Execution** (`tests/execution`) | State-Machine inkl. verspäteter Bestätigung (kein zweiter Kauf), Blockhash-Ablauf, Teil-Fills, Recovery nach simuliertem Absturz in jedem Zustand, Abgleich mit Wallet-Abweichung |
| **Security** (`tests/security`) | Signer lehnt ab: fremden System-Transfer, `SetAuthority`, `Approve`, nicht erlaubtes Programm, Betrag über der Grenze, unerwartete Saldoänderung in der Simulation · Secrets erscheinen nie in Logs · Architekturtest: Strategien importieren keine Execution |
| **Integration** (`tests/integration`) | Contract-Tests gegen die echten APIs (Jupiter-Quote, DexScreener, GeckoTerminal, RugCheck, GoPlus, Helius-RPC). **`simulateTransaction` gegen Mainnet ohne Senden** prüft die gesamte Pipeline bis zur Signatur mit einem leeren Test-Keypair. |
| **Backtest-Integrität** | Look-ahead-Test (Daten-Cursor), Determinismus (gleicher Seed, gleiches Ergebnis) |
| **Phase-9-Nachweise** | Ein Testfall pro Anforderung A–J, Zuordnung in `docs/requirements_traceability.md` |

CI: GitHub Actions mit Lint (ruff), Typprüfung (mypy), Unit-, Risk-, Security- und Execution-Tests bei jedem Push. Integrationstests laufen manuell oder nächtlich auf dem VPS, weil sie API-Keys brauchen.

**Hinweis zur Entwicklungsumgebung:** Diese Cloud-Session hat aktuell **keinen Netzwerkzugriff** auf die Krypto-APIs (Proxy blockiert sie). Unit-Tests laufen hier. Für Integrationstests gibt es zwei Wege: Du erlaubst die Hosts für diese Umgebung (ich kann das beantragen), oder sie laufen auf deinem VPS. **Entscheidung nötig (E7).**

---

## 15. Roadmap und Meilensteine

Jeder Meilenstein endet mit grünen Tests, aktualisierter Doku, einem Security-Review des Diffs und einem Commit. Danach folgt eine kurze Abnahme durch dich.

| M | Inhalt | Abnahmekriterium |
|---|---|---|
| **M0** | Freigabe dieses Plans, Entscheidungen E1–E7 | Dein OK |
| **M1 Grundsystem** | Repo-Struktur wie vorgegeben, Docker Compose, PostgreSQL + Alembic-Schema, Config-Laden und -Validierung, Logging, Health, CI | `docker compose up` startet, Migrationen laufen, CI grün |
| **M2 Datenanbindung** | Adapter für Helius-RPC, Jupiter-Quote, DexScreener, GeckoTerminal, PumpPortal-WS, RugCheck, GoPlus, CoinGecko-EUR, jeweils mit Rate-Limiter, Health und Contract-Test | Alle Contract-Tests grün gegen die echten APIs. Abweichungen von der Doku sind dokumentiert. |
| **M3 Scanner + Recorder** | Discovery, Mindestfilter, Snapshots und OHLCV in der DB, Datenqualitätsprüfung | 24 h Lauf: Tokens werden erkannt und vollständig aufgezeichnet, keine Lücken > 5 Min. |
| **M4 Security Engine** | On-Chain-Prüfungen, Token-2022, Holder/Cluster, Mehrquellen-Abgleich, Klassifizierung und Risk Score | Testkorpus aus bekannten sicheren und Rug-Tokens korrekt klassifiziert, alle harten Regeln getestet |
| **M5 Scoring + Regime** | Scoring mit Erklärung, Regime-Detektor | Nachvollziehbare Erklärung pro Coin im API-Output |
| **M6 Risk + Portfolio + Paper** | Risk Engine, Portfolio Manager, Order-State-Machine, Paper-Fill-Simulator, Exit Engine | Alle Risk- und Execution-Tests grün, Paper-Trades laufen end-to-end |
| **M7 Strategien A/B/C + Backtester** | Strategiemodule, Versionierung, Backtest-Engine, Walk-Forward | Backtest-Bericht pro Strategie mit Kostenmodell |
| **M8 Dashboard + Telegram** | Alle Seiten, Login, Live-Updates, Steuer-CSV | Manuelle Abnahme durch dich |
| **M9 Smart Money + Trade-Analyse + Lernsystem** | Wallet-Tracker/-Score, Fehlerklassifizierung, Kandidatenversionen, Degradations-Monitor | Analyse pro Trade sichtbar, Kandidatenversion durchläuft Shadow → Freigabe |
| **M10 Live-Execution (ohne Senden)** | Signer-Container, Allowlist, Simulationsprüfung, Jupiter `/order` + `/execute`, Jito-Option, Reconciler, Recovery | Security-Tests grün, Mainnet-`simulateTransaction` erfolgreich, **keine echte Transaktion** |
| **M11 Paper-Betrieb ≥ 30 Tage** | Läuft auf deinem VPS. Wöchentliche Berichte. | ≥ 30 Tage, Ziel ≥ 100 Trades, Gate-Auswertung pro Strategie |
| **M12 Live-Freigabe** | Nur nach bestandenen Gates und deiner ausdrücklichen Zustimmung. Start mit reduziertem Kapital (Vorschlag: 100 €). | Deine schriftliche Freigabe |

---

## 16. Offene Entscheidungen

| # | Frage | Mein Vorschlag |
|---|---|---|
| **E1** | Positionsgröße aus dem Stop berechnen, sodass bei 2,50 € Risiko effektiv ~8–15 € pro Position entstehen? Oder das Risiko pro Trade erhöhen? | Aus dem Stop berechnen und 2,50 € beibehalten (Kapitalerhalt hat Priorität) |
| **E2** | X/Twitter-Daten: aus, mit Budget-Cap (z. B. 10 $/Monat) oder später? | Später (nach M11). Bis dahin fehlt das Social-Kriterium transparent, eine Kaufentscheidung braucht dann die übrigen 90 %. |
| **E3** | Freies Kapital in USDC, EURC oder SOL? | USDC plus SOL-Gebührenreserve |
| **E4** | Abweichung vom bevorzugten Stack: ohne Redis, Vite statt Next.js? | Ja |
| **E5** | Claude API für Erklärungen und Wochenberichte (optional, außerhalb des Orderpfads)? | Ja, mit Kostenlimit, ab M9 |
| **E6** | Kostenrahmen pro Monat für Daten und Server? | Paper ≤ 60 €, Live-Entscheidung nach M11 |
| **E7** | Integrationstests: API-Hosts für diese Cloud-Umgebung freigeben oder nur auf deinem VPS? | Freigeben, damit ich M2 vollständig selbst prüfen kann. Live-Transaktionen sind ohnehin ausgeschlossen. |
| E8 | Hast du schon einen VPS oder Server, auf dem der Bot 24/7 laufen kann? | z. B. Hetzner CX32 oder vergleichbar in der EU |
| E9 | Prototyp `memecoin-trader/` löschen oder als Referenz behalten? | Nach M6 löschen |

---

## 17. Quellen der Recherche

- Jupiter: [Pricing](https://developers.jup.ag/pricing) · [Swap API](https://developers.jup.ag/docs/swap) · [Order & Execute](https://developers.jup.ag/docs/swap/order-and-execute) · [Get Order Referenz](https://developers.jup.ag/docs/api-reference/swap/order) · [Ultra Overview](https://developers.jup.ag/docs/ultra) · [Rate Limit](https://developers.jup.ag/docs/ultra/rate-limit) · [Docs-Index (llms.txt)](https://developers.jup.ag/docs/llms.txt) · [Docs-Mirror (lite-api-Abschaltung)](https://docingest.com/markdown/jupiter.mintlify.app.md) · [GitHub jup-ag/docs](https://github.com/jup-ag/docs/blob/main/swap/order-and-execute.mdx)
- Helius: [Chainstack-Überblick 2026](https://chainstack.com/helius-rpc-provider-a-practical-overview/) · [Helius Review](https://jumpbit.io/en/resources/tools/helius) · [Vergleich](https://web3infraguide.com/helius-vs-quicknode-vs-triton/)
- Birdeye: [Pricing](https://bds.birdeye.so/pricing) · [x402](https://birdeye.so/data-api/blog/detail/introducing-x402-on-birdeye-data-pay-per-request-api-access) · [Vergleich Datenanbieter 2026](https://madeonsol.com/compare-data-apis)
- DexScreener: [API-Referenz](https://docs.dexscreener.com/api/reference) · [API-Bedingungen](https://docs.dexscreener.com/api/api-terms-and-conditions) · [MCP-Doku (Limits)](https://glama.ai/mcp/servers/@openSVM/dexscreener-mcp-server/tree/main/docs)
- GeckoTerminal/CoinGecko: [FAQ](https://apiguide.geckoterminal.com/faq) · [Keyless API](https://docs.coingecko.com/docs/keyless-public-api) · [Launchpad- und Honeypot-Daten](https://docs.coingecko.com/changelog/launchpad-data-support-honeypot-improvement)
- GoPlus: [Docs](https://docs.gopluslabs.io) · [API-Referenz](https://docs.gopluslabs.io/reference) · [Security API](https://gopluslabs.io/en/security-api)
- RugCheck: [cyhole-Doku](https://zazza123.github.io/cyhole/interactions/rugcheck/interaction.html) · [Drittanbieter-Doku](https://oanor.com/api/rugcheck-api)
- PumpPortal: [README-Mirror](https://uithub.com/thetateman/Pump-Fun-API) · [Go-Wrapper](https://github.com/codingsandmore/pumpfun-portal)
- Jito / MEV: [Solana Cookbook MEV-Schutz](https://solana.com/developers/cookbook/transactions/mev-protection) · [DontFront-Guide](https://solana.com/de/developers/guides/advanced/mev-protection) · [MEV-Schutz 2026 (Meinung)](https://dev.to/gerus_team/mev-protection-on-solana-in-2026-jito-bundles-astralane-and-what-actually-works-3gbc)
- Python SDK: [Solana Python SDK](https://solana.com/ar/developers/docs/clients/community/python) · [solana-py](https://github.com/michaelhly/solana-py) · [PyPI](https://pypi.org/pypi/solana) · [solders Transactions](https://github.com/kevinheavey/solders/blob/main/docs/tutorials/transactions.rst)
- X API: [Pay-per-use-Preise 2026](https://social-api.ai/blog/x-api-pricing-2026-pay-per-use) · [Tier-Übersicht](https://postproxy.dev/blog/x-api-pricing-2026/) · [Kostenaufstellung](https://www.lobstr.io/blog/x-api-pricing)
