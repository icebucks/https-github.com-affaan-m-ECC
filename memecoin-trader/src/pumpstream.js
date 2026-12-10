import { EventEmitter } from 'node:events';
import WebSocket from 'ws';
import { ENV } from './config.js';
import { log } from './log.js';

/**
 * Eine gemeinsame WebSocket-Verbindung zu PumpPortal (pump.fun Echtzeitdaten).
 * Events: 'create' (neuer Token), 'trade' (Kauf/Verkauf), 'migration'.
 * Hält aktuelle Kurse (SOL pro Token) aller abonnierten pump.fun-Tokens.
 */
class PumpStream extends EventEmitter {
  constructor() {
    super();
    this.ws = null;
    this.wantNew = false;
    this.wantMigration = false;
    this.tokenRefs = new Map(); // mint -> Anzahl Abonnenten
    this.prices = new Map();    // mint -> { priceSol, marketCapSol, t }
    this.connected = false;
    this.setMaxListeners(100);
  }

  connect() {
    if (this.ws) return;
    const ws = new WebSocket(ENV.pumpPortalWs);
    this.ws = ws;
    ws.on('open', () => {
      this.connected = true;
      log('info', 'pumpstream', 'Verbunden mit PumpPortal');
      if (this.wantNew) this.send({ method: 'subscribeNewToken' });
      if (this.wantMigration) this.send({ method: 'subscribeMigration' });
      if (this.tokenRefs.size) this.send({ method: 'subscribeTokenTrade', keys: [...this.tokenRefs.keys()] });
    });
    ws.on('message', (buf) => {
      let m; try { m = JSON.parse(buf.toString()); } catch { return; }
      if (!m.mint) return;
      if (m.txType === 'create') {
        this.updatePrice(m);
        this.emit('create', m);
      } else if (m.txType === 'buy' || m.txType === 'sell') {
        this.updatePrice(m);
        this.emit('trade', m);
      } else if (m.txType === 'migrate' || m.pool === 'pump-amm' && m.signature && !m.txType) {
        this.emit('migration', m);
      }
    });
    ws.on('close', () => {
      this.connected = false; this.ws = null;
      log('warn', 'pumpstream', 'Verbindung getrennt, neuer Versuch in 3 s');
      setTimeout(() => this.connect(), 3000);
    });
    ws.on('error', (e) => log('error', 'pumpstream', e.message));
  }

  updatePrice(m) {
    let priceSol = 0;
    if (m.vSolInBondingCurve && m.vTokensInBondingCurve) priceSol = m.vSolInBondingCurve / m.vTokensInBondingCurve;
    else if (m.marketCapSol) priceSol = m.marketCapSol / 1e9; // pump.fun: 1 Mrd. Tokens
    if (priceSol > 0) this.prices.set(m.mint, { priceSol, marketCapSol: m.marketCapSol, t: Date.now() });
  }

  send(obj) {
    if (this.ws?.readyState === WebSocket.OPEN) this.ws.send(JSON.stringify(obj));
  }

  subscribeNew() { this.wantNew = true; this.connect(); this.send({ method: 'subscribeNewToken' }); }
  unsubscribeNew() { this.wantNew = false; this.send({ method: 'unsubscribeNewToken' }); }
  subscribeMigration() { this.wantMigration = true; this.connect(); this.send({ method: 'subscribeMigration' }); }

  watchToken(mint) {
    this.connect();
    const n = this.tokenRefs.get(mint) || 0;
    this.tokenRefs.set(mint, n + 1);
    if (n === 0) this.send({ method: 'subscribeTokenTrade', keys: [mint] });
  }

  unwatchToken(mint) {
    const n = (this.tokenRefs.get(mint) || 0) - 1;
    if (n > 0) { this.tokenRefs.set(mint, n); return; }
    this.tokenRefs.delete(mint);
    this.prices.delete(mint);
    this.send({ method: 'unsubscribeTokenTrade', keys: [mint] });
  }

  /** Kurs, wenn nicht älter als maxAgeMs */
  price(mint, maxAgeMs = 120_000) {
    const p = this.prices.get(mint);
    return p && Date.now() - p.t < maxAgeMs ? p.priceSol : 0;
  }
}

export const pumpStream = new PumpStream();
