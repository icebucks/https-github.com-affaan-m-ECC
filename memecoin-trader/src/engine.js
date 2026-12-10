import fs from 'node:fs';
import path from 'node:path';
import { randomUUID } from 'node:crypto';
import { DATA_DIR, ENV, loadSettings, saveSettings, mergeSettings } from './config.js';
import { log, bus } from './log.js';
import { buy, sell } from './executor.js';
import { checkToken } from './safety.js';
import { getTokens, getToken, getSolUsd, refreshSolUsd } from './market.js';
import { pumpStream } from './pumpstream.js';
import { getSolBalance, publicKey } from './wallet.js';
import { isPumpMint, short } from './util.js';

const STATE_FILE = path.join(DATA_DIR, 'state.json');

function startOfDay() {
  const d = new Date(); d.setHours(0, 0, 0, 0); return d.getTime();
}

/**
 * Kurs einer Position prüfen und entscheiden, ob verkauft wird.
 * Reine Funktion (testbar). Gibt null oder { pct, reason } zurück.
 */
export function exitDecision(pos, exit, now = Date.now()) {
  if (!(pos.priceSol > 0) || !(pos.entryPriceSol > 0)) return null;
  const pnlPct = (pos.priceSol / pos.entryPriceSol - 1) * 100;
  const fromHighPct = (1 - pos.priceSol / pos.highPriceSol) * 100;
  const highPct = (pos.highPriceSol / pos.entryPriceSol - 1) * 100;

  if (pnlPct <= -exit.stopLossPct) return { pct: 100, reason: `Stop-Loss ${pnlPct.toFixed(1)} %` };
  if (!pos.tpHit && pnlPct >= exit.takeProfitPct) {
    return exit.partialTakeProfit
      ? { pct: 50, reason: `Take-Profit (Hälfte) +${pnlPct.toFixed(1)} %`, markTp: true }
      : { pct: 100, reason: `Take-Profit +${pnlPct.toFixed(1)} %` };
  }
  if (exit.trailingStopPct > 0 && highPct >= exit.trailingActivatePct && fromHighPct >= exit.trailingStopPct) {
    return { pct: 100, reason: `Trailing-Stop (${fromHighPct.toFixed(1)} % unter Hoch, PnL ${pnlPct.toFixed(1)} %)` };
  }
  if (exit.maxHoldMinutes > 0 && now - pos.openedAt > exit.maxHoldMinutes * 60_000) {
    return { pct: 100, reason: `Max. Haltedauer erreicht (PnL ${pnlPct.toFixed(1)} %)` };
  }
  return null;
}

class Engine {
  constructor() {
    this.settings = loadSettings();
    this.running = false;
    this.live = false;
    this.positions = [];     // offene Positionen
    this.history = [];       // abgeschlossene Verkäufe
    this.pending = new Set(); // Mints mit laufendem Kauf
    this.selling = new Set(); // Positions-IDs mit laufendem Verkauf
    this.recentMints = new Map(); // mint -> Zeit letzter Kauf (keine Doppelkäufe)
    this.lastBuyAt = 0;
    this.solBalance = 0;
    this.stoppedReason = '';
    this.strategies = {};
    this.load();
  }

  load() {
    try {
      const s = JSON.parse(fs.readFileSync(STATE_FILE, 'utf8'));
      this.positions = s.positions || [];
      this.history = s.history || [];
      for (const p of this.positions) if (isPumpMint(p.mint)) pumpStream.watchToken(p.mint);
    } catch { /* erster Start */ }
  }

  persist() {
    fs.mkdirSync(DATA_DIR, { recursive: true });
    fs.writeFileSync(STATE_FILE, JSON.stringify({ positions: this.positions, history: this.history.slice(-500) }, null, 2));
  }

  registerStrategy(name, strategy) { this.strategies[name] = strategy; }

  // ---------- Steuerung ----------
  start() {
    if (this.running) return;
    if (this.dailyPnl() <= -this.settings.risk.dailyLossLimitSol) {
      throw new Error('Tagesverlust-Limit erreicht – Start erst morgen oder Limit erhöhen');
    }
    this.running = true; this.stoppedReason = '';
    for (const [name, s] of Object.entries(this.strategies)) {
      if (this.settings.strategies[name]?.enabled) s.start();
    }
    log('info', 'engine', `Gestartet (${this.live ? 'LIVE – echtes Geld' : 'Simulation'})`);
    this.emitState();
  }

  stop(reason = 'manuell') {
    this.running = false; this.stoppedReason = reason;
    for (const s of Object.values(this.strategies)) s.stop();
    log('warn', 'engine', `Gestoppt: ${reason} (offene Positionen werden weiter überwacht)`);
    this.emitState();
  }

  setLive(on) {
    if (on && !ENV.liveAllowed) throw new Error('LIVE_TRADING=true fehlt in .env');
    if (on && !publicKey) throw new Error('PRIVATE_KEY fehlt in .env');
    this.live = !!on;
    log('warn', 'engine', on ? 'LIVE-Modus aktiviert – ab jetzt echte Trades!' : 'Simulationsmodus aktiviert');
    this.emitState();
  }

  updateSettings(patch) {
    this.settings = mergeSettings(this.settings, patch);
    saveSettings(this.settings);
    if (this.running) {
      for (const [name, s] of Object.entries(this.strategies)) {
        const on = this.settings.strategies[name]?.enabled;
        if (on && !s.active) s.start();
        if (!on && s.active) s.stop();
        s.reconfigure?.();
      }
    }
    log('info', 'engine', 'Einstellungen gespeichert');
    this.emitState();
  }

  // ---------- Kennzahlen ----------
  dailyPnl() {
    const since = startOfDay();
    return this.history.filter((h) => h.t >= since && h.live === this.live).reduce((s, h) => s + h.pnlSol, 0);
  }

  exposure() {
    return this.positions.filter((p) => p.live === this.live).reduce((s, p) => s + p.costSol, 0);
  }

  // ---------- Kauf ----------
  /**
   * Zentrale Kauffunktion für alle Strategien. Prüft alle Risiko-Regeln.
   * @returns Position oder null
   */
  async tryBuy({ mint, symbol = '', source, reason = '', buySol, skipSafety = false, priceHint = 0 }) {
    const r = this.settings.risk;
    const amount = buySol || r.buySol;
    const why = (m) => { log('info', source, `${symbol || short(mint)} übersprungen: ${m}`); return null; };

    if (!this.running) return null;
    if (this.positions.some((p) => p.mint === mint)) return null;
    if (this.pending.has(mint)) return null;
    const last = this.recentMints.get(mint);
    if (last && Date.now() - last < 6 * 3600_000) return null;
    if (Date.now() - this.lastBuyAt < r.cooldownSec * 1000) return why('Cooldown');
    if (this.positions.filter((p) => p.live === this.live).length + this.pending.size >= r.maxOpenPositions) return why('max. Positionen erreicht');
    if (this.exposure() + amount > r.maxExposureSol) return why('max. Einsatz erreicht');
    if (this.dailyPnl() <= -r.dailyLossLimitSol) { this.stop('Tagesverlust-Limit erreicht'); return null; }

    this.pending.add(mint);
    try {
      if (this.live) {
        this.solBalance = await getSolBalance();
        if (this.solBalance - amount - r.priorityFeeSol < r.minSolReserve) return why(`zu wenig SOL (${this.solBalance.toFixed(3)})`);
      }
      if (!skipSafety) {
        const chk = await checkToken(mint, this.settings.safety);
        if (!chk.ok) return why(`Rug-Check: ${chk.reasons.join('; ')}`);
      }
      // Kurs bestimmen (für Simulation und Anzeige)
      let priceSol = pumpStream.price(mint) || priceHint;
      let meta = null;
      if (!priceSol || !symbol) {
        meta = await getToken(mint).catch(() => null);
        priceSol ||= meta?.priceSol || 0;
        symbol ||= meta?.symbol || '';
      }
      if (!this.live && !priceSol) return why('kein Kurs verfügbar');

      this.lastBuyAt = Date.now();
      const fill = await buy({ mint, solAmount: amount, priceSol, live: this.live, risk: r });
      const pos = {
        id: randomUUID(), mint, symbol, source, reason, live: this.live,
        openedAt: Date.now(),
        tokens: fill.tokens,
        costSol: fill.solSpent,
        entryPriceSol: fill.priceSol,
        priceSol: fill.priceSol,
        highPriceSol: fill.priceSol,
        realizedSol: 0,
        tpHit: false,
        buyTx: fill.signature,
      };
      this.positions.push(pos);
      this.recentMints.set(mint, Date.now());
      if (isPumpMint(mint)) pumpStream.watchToken(mint);
      this.persist();
      log('trade', source, `KAUF ${symbol || short(mint)} für ${fill.solSpent.toFixed(4)} SOL – ${reason}`, { mint, tx: fill.signature });
      this.emitState();
      return pos;
    } catch (e) {
      log('error', source, `Kauf ${symbol || short(mint)} fehlgeschlagen: ${e.message}`);
      return null;
    } finally {
      this.pending.delete(mint);
    }
  }

  // ---------- Verkauf ----------
  async sellPosition(id, pct, reason) {
    const pos = this.positions.find((p) => p.id === id);
    if (!pos || this.selling.has(id)) return;
    this.selling.add(id);
    try {
      const fill = await sell({ mint: pos.mint, pct, tokensHeld: pos.tokens, priceSol: pos.priceSol, live: pos.live, risk: this.settings.risk });
      const share = Math.min(1, fill.tokensSold / pos.tokens || pct / 100);
      const costPart = pos.costSol * share;
      const pnlSol = fill.solReceived - costPart;
      pos.tokens -= fill.tokensSold;
      pos.costSol -= costPart;
      pos.realizedSol += fill.solReceived;
      this.history.push({
        t: Date.now(), mint: pos.mint, symbol: pos.symbol, source: pos.source, live: pos.live,
        pct, reason, solReceived: fill.solReceived, costSol: costPart, pnlSol,
        pnlPct: costPart ? (pnlSol / costPart) * 100 : 0, tx: fill.signature,
      });
      log('trade', pos.source, `VERKAUF ${pct} % ${pos.symbol || short(pos.mint)}: ${fill.solReceived.toFixed(4)} SOL (PnL ${pnlSol >= 0 ? '+' : ''}${pnlSol.toFixed(4)}) – ${reason}`, { tx: fill.signature });
      if (pct >= 100 || pos.tokens <= 1e-9 || pos.costSol < 1e-6) {
        this.positions = this.positions.filter((p) => p.id !== id);
        if (isPumpMint(pos.mint)) pumpStream.unwatchToken(pos.mint);
      }
      this.persist();
      if (this.running && this.dailyPnl() <= -this.settings.risk.dailyLossLimitSol) this.stop('Tagesverlust-Limit erreicht');
      this.emitState();
      return true;
    } catch (e) {
      log('error', 'engine', `Verkauf ${pos.symbol || short(pos.mint)} fehlgeschlagen: ${e.message}`);
      return false;
    } finally {
      this.selling.delete(id);
    }
  }

  async sellAll(reason = 'Panik-Verkauf') {
    await Promise.all(this.positions.map((p) => this.sellPosition(p.id, 100, reason)));
  }

  /** Verkauf durch eine Strategie (z. B. Copytrading), nach Mint. */
  async sellMint(mint, pct, reason) {
    const pos = this.positions.find((p) => p.mint === mint);
    if (pos) await this.sellPosition(pos.id, pct, reason);
  }

  // ---------- Überwachung ----------
  async refreshPrices() {
    const others = this.positions.filter((p) => !pumpStream.price(p.mint, 30_000)).map((p) => p.mint);
    let market = new Map();
    if (others.length) market = await getTokens([...new Set(others)]).catch(() => new Map());
    for (const p of this.positions) {
      const price = pumpStream.price(p.mint, 30_000) || market.get(p.mint)?.priceSol;
      if (price > 0) {
        p.priceSol = price;
        p.highPriceSol = Math.max(p.highPriceSol, price);
      }
    }
  }

  async tick() {
    await this.refreshPrices();
    for (const pos of [...this.positions]) {
      const d = exitDecision(pos, this.settings.exit);
      if (!d) continue;
      if (this.selling.has(pos.id)) continue;
      this.sellPosition(pos.id, d.pct, d.reason).then((ok) => {
        if (ok && d.markTp) { pos.tpHit = true; this.persist(); }
      });
    }
    this.emitState();
  }

  loop() {
    const run = async () => {
      try { await this.tick(); } catch (e) { log('error', 'engine', `Monitor: ${e.message}`); }
      setTimeout(run, 3000);
    };
    run();
    const bal = async () => {
      if (publicKey) this.solBalance = await getSolBalance().catch(() => this.solBalance);
      await refreshSolUsd();
    };
    bal(); setInterval(bal, 30_000);
  }

  snapshot() {
    const solUsd = getSolUsd();
    const positions = this.positions.map((p) => {
      const valueSol = p.tokens * p.priceSol;
      return {
        ...p,
        valueSol,
        pnlSol: valueSol - p.costSol, // unrealisiert auf die Restposition
        pnlPct: p.entryPriceSol ? (p.priceSol / p.entryPriceSol - 1) * 100 : 0,
      };
    });
    const closed = this.history.filter((h) => h.live === this.live);
    const wins = closed.filter((h) => h.pnlSol > 0).length;
    return {
      running: this.running,
      live: this.live,
      liveAllowed: ENV.liveAllowed && !!publicKey,
      stoppedReason: this.stoppedReason,
      wallet: publicKey?.toBase58() || null,
      solBalance: this.solBalance,
      solUsd,
      dailyPnl: this.dailyPnl(),
      totalPnl: closed.reduce((s, h) => s + h.pnlSol, 0),
      winRate: closed.length ? (wins / closed.length) * 100 : 0,
      trades: closed.length,
      exposure: this.exposure(),
      positions,
      history: this.history.slice(-100).reverse(),
      strategies: Object.fromEntries(Object.entries(this.strategies).map(([k, s]) => [k, s.status?.() || {}])),
      settings: this.settings,
      pumpConnected: pumpStream.connected,
    };
  }

  emitState() { bus.emit('state'); }
}

export const engine = new Engine();
