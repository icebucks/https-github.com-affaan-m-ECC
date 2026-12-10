import { pumpStream } from '../pumpstream.js';
import { log } from '../log.js';
import { short } from '../util.js';

/**
 * Sniper: beobachtet neue pump.fun-Launches für einige Sekunden und kauft nur,
 * wenn echte Nachfrage entsteht (mehrere verschiedene Käufer, Dev verkauft nicht).
 */
export function createSniper(engine) {
  const watching = new Map(); // mint -> Beobachtungsdaten
  const MAX_WATCH = 40;
  let stats = { seen: 0, filtered: 0, watched: 0, bought: 0 };
  const cfg = () => engine.settings.strategies.sniper;

  function onCreate(m) {
    stats.seen++;
    const c = cfg();
    const devSol = Number(m.solAmount || 0);
    const devPct = (Number(m.initialBuy || 0) / 1e9) * 100;
    const name = `${m.name || ''} ${m.symbol || ''}`.toLowerCase();
    let reject = '';
    if (devSol < c.minInitialBuySol) reject = `Dev-Kauf ${devSol.toFixed(2)} SOL zu klein`;
    else if (devSol > c.maxInitialBuySol) reject = `Dev-Kauf ${devSol.toFixed(2)} SOL zu groß`;
    else if (devPct > c.maxDevSupplyPct) reject = `Dev hält ${devPct.toFixed(1)} %`;
    else if (c.nameBlacklist.some((w) => w && name.includes(w.toLowerCase()))) reject = 'Name auf Blacklist';
    else if (watching.size >= MAX_WATCH) reject = 'zu viele Beobachtungen';
    if (reject) { stats.filtered++; return; }

    stats.watched++;
    watching.set(m.mint, {
      mint: m.mint, symbol: m.symbol, dev: m.traderPublicKey,
      buyers: new Set(), buys: 0, sells: 0, devSold: false,
      timer: setTimeout(() => evaluate(m.mint), c.waitSec * 1000),
    });
    pumpStream.watchToken(m.mint);
  }

  function onTrade(t) {
    const w = watching.get(t.mint);
    if (!w) return;
    if (t.traderPublicKey === w.dev) {
      if (t.txType === 'sell') w.devSold = true;
      return;
    }
    if (t.txType === 'buy') { w.buys++; w.buyers.add(t.traderPublicKey); } else w.sells++;
  }

  async function evaluate(mint) {
    const w = watching.get(mint);
    watching.delete(mint);
    if (!w) return;
    const c = cfg();
    const mcap = pumpStream.prices.get(mint)?.marketCapSol || 0;
    let reject = '';
    if (w.devSold) reject = 'Dev hat verkauft';
    else if (w.buys < c.minBuysInWindow) reject = `nur ${w.buys} Käufe`;
    else if (w.buyers.size < c.minUniqueBuyers) reject = `nur ${w.buyers.size} Käufer`;
    else if (w.sells > w.buys) reject = 'mehr Verkäufe als Käufe';
    else if (mcap > c.maxMarketCapSol) reject = `Market-Cap ${mcap.toFixed(0)} SOL zu hoch`;

    if (!reject && sniper.active) {
      const pos = await engine.tryBuy({
        mint, symbol: w.symbol, source: 'sniper',
        reason: `${w.buys} Käufe von ${w.buyers.size} Tradern in ${c.waitSec}s, MC ${mcap.toFixed(0)} SOL`,
      });
      if (pos) stats.bought++;
    } else if (reject) {
      log('debug', 'sniper', `${w.symbol || short(mint)} verworfen: ${reject}`);
    }
    pumpStream.unwatchToken(mint); // Position hält ihr eigenes Abo
  }

  const sniper = {
    active: false,
    start() {
      if (this.active) return;
      this.active = true;
      pumpStream.on('create', onCreate);
      pumpStream.on('trade', onTrade);
      pumpStream.subscribeNew();
      log('info', 'sniper', 'Sniper aktiv – beobachte neue pump.fun-Launches');
    },
    stop() {
      if (!this.active) return;
      this.active = false;
      pumpStream.off('create', onCreate);
      pumpStream.off('trade', onTrade);
      pumpStream.unsubscribeNew();
      for (const [mint, w] of watching) { clearTimeout(w.timer); pumpStream.unwatchToken(mint); }
      watching.clear();
      log('info', 'sniper', 'Sniper gestoppt');
    },
    status() { return { active: this.active, watching: watching.size, ...stats }; },
  };
  return sniper;
}
