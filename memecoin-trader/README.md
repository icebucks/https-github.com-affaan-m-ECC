# 🪙 Memecoin-Trader (Solana)

Ein Trading-Bot für Solana-Memecoins. Du bedienst ihn über ein Web-Dashboard. Er hat drei Strategien, einen Rug-Schutz und automatische Ausstiege.

> ⚠️ **Risiko-Hinweis:** Memecoins sind hochspekulativ. Die meisten neuen Tokens fallen auf null, Rug-Pulls passieren ständig, und auch der beste Filter erkennt nicht jeden Scam. Setze nur Geld ein, dessen **Totalverlust** du verkraftest. Nutze eine **eigene Trading-Wallet** mit kleinem Guthaben und niemals deine Haupt-Wallet. Der Bot ist keine Anlageberatung und verspricht keine Gewinne.

## Was er kann

| Strategie | Funktionsweise | Datenquelle |
|---|---|---|
| 🎯 **Launch-Sniper** | Beobachtet jeden neuen pump.fun-Token einige Sekunden lang. Er kauft nur, wenn mehrere verschiedene Trader kaufen, der Dev nicht verkauft und Dev-Kauf und Market-Cap im Rahmen liegen. | PumpPortal-WebSocket |
| 🚀 **Momentum** | Scannt DexScreener-Trends nach frischem Volumen, Kursplus in 5 Min. und Kaufdruck. Er meidet senkrechte Kerzen. | DexScreener |
| 👥 **Copytrading** | Hört live auf die Transaktionen ausgewählter Wallets und kopiert deren Käufe. Verkäufe kopiert er auf Wunsch mit. | Solana-RPC (WebSocket) |

**Rug-Schutz** (vor jedem Kauf):
- Mint-Authority und Freeze-Authority müssen entfernt sein.
- Die Top-10-Holder dürfen nicht zu viel besitzen. Bonding-Curve und Pools werden dabei automatisch herausgerechnet.
- Der RugCheck.xyz-Score muss passen, und es darf keine „Gefahr“-Warnung geben.

**Risiko-Management:** Für alle Strategien gelten SOL pro Trade, die maximale Zahl offener Positionen, ein maximaler Gesamteinsatz, eine SOL-Reserve für Gebühren, ein **Tagesverlust-Limit** (der Bot stoppt automatisch) und eine Pause zwischen Käufen.

**Ausstieg pro Position:**
- Take-Profit, auf Wunsch nur die Hälfte. Der Rest läuft mit Trailing-Stop weiter.
- Stop-Loss
- Trailing-Stop
- Maximale Haltedauer
- Verkauf von Hand oder **„Alles verkaufen“** per Knopfdruck

**Ausführung:** pump.fun-Tokens werden über PumpPortal gehandelt, sowohl auf der Bonding-Curve als auch nach der Migration. Alle anderen Tokens laufen über Jupiter, mit PumpPortal als Fallback.

## Installation

Voraussetzung: [Node.js](https://nodejs.org) ab Version 20.

```bash
cd memecoin-trader
npm install
cp .env.example .env     # dann .env bearbeiten
npm run check            # testet RPC, DexScreener, Jupiter, RugCheck, PumpPortal
npm start                # Dashboard: http://127.0.0.1:8787
```

## Erst simulieren, dann live

1. **Simulation (Standard):** Mit `LIVE_TRADING=false` arbeitet der Bot mit echten Live-Kursen, aber virtuellem Geld. Gebühren und Slippage werden geschätzt. Lass ihn so ein paar Tage laufen und passe die Filter an, bis die Ergebnisse überzeugen.
2. **Live:**
   - Trage in `.env` den `PRIVATE_KEY` deiner Trading-Wallet ein (Base58, z. B. aus Phantom exportiert).
   - Setze `LIVE_TRADING=true`.
   - Starte den Bot neu.
   - Klicke im Dashboard auf **Live-Modus** und tippe zur Bestätigung `ECHTES GELD` ein.

Simulierte und echte Trades werden getrennt gezählt.

**Tipps für Live:**
- Nimm einen eigenen RPC, zum Beispiel [Helius](https://helius.dev) (kostenloser Tarif reicht für den Anfang). Der öffentliche Solana-RPC ist stark limitiert. Für Copytrading braucht es WebSockets: Trage `RPC_URL` und `RPC_WS_URL` ein.
- Fang mit `0.01–0.05` SOL pro Trade und einem kleinen Tagesverlust-Limit an.
- Gebühren: Ein Solana-Swap kostet ca. 0,000005 SOL plus Priority-Fee. PumpPortal nimmt 0,5 % pro Trade, pump.fun 1 % auf der Bonding-Curve. Bei sehr kleinen Trades fressen die Gebühren viel vom Gewinn.
- Rechner aus = Bot aus. Offene Positionen bleiben in der Wallet und werden beim nächsten Start weiter überwacht. Für Dauerbetrieb eignet sich ein kleiner VPS.

## Sicherheit

- `.env` steht in `.gitignore`. **Den privaten Schlüssel niemals committen, posten oder an jemanden weitergeben.**
- Das Dashboard ist standardmäßig nur lokal erreichbar (`HOST=127.0.0.1`). Falls du es aus dem Netz erreichen willst, setze `DASHBOARD_PASSWORD` und stelle es hinter HTTPS, etwa mit einem Reverse-Proxy.
- Der Bot schickt deinen Schlüssel nirgendwohin. Transaktionen werden lokal signiert, an Jupiter und PumpPortal geht nur die öffentliche Adresse.

## Projektstruktur

```
src/
  index.js          Start, registriert Strategien
  engine.js         Positionen, Risiko-Regeln, TP/SL/Trailing, Speicherung
  executor.js       Kauf/Verkauf (Jupiter, PumpPortal, Simulation)
  safety.js         Rug-Check (On-Chain + RugCheck.xyz)
  market.js         Kurse & Trends (DexScreener)
  pumpstream.js     pump.fun-Echtzeitdaten (PumpPortal-WebSocket)
  wallet.js         Wallet & RPC
  server.js         Dashboard-API + Live-Updates (SSE)
  strategies/       sniper.js, momentum.js, copytrade.js
public/index.html   Dashboard
data/               settings.json, state.json, trader.log (lokal, nicht im Git)
test/               Tests der Kernlogik (npm test)
```
