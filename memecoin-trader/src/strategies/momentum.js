import { getTrendingCandidates, getTokens } from '../market.js';
import { log } from '../log.js';

/**
 * Momentum: scannt DexScreener-Trends und kauft Tokens mit frischem Volumen- und Kursanstieg.
 */
export function createMomentum(engine) {
  let timer = null;
  let stats = { scans: 0, candidates: 0, matches: 0, bought: 0, lastScan: 0 };
  const cfg = () => engine.settings.strategies.momentum;

  /** Reine Filterfunktion – gibt '' (passt) oder einen Ablehnungsgrund zurück. */
  function filter(t, c) {
    const ageH = t.pairCreatedAt ? (Date.now() - t.pairCreatedAt) / 3600_000 : 0;
    const ratio = t.sells5m ? t.buys5m / t.sells5m : t.buys5m;
    if (t.liquidityUsd < c.minLiquidityUsd) return 'Liquidität';
    if (t.marketCapUsd < c.minMarketCapUsd || t.marketCapUsd > c.maxMarketCapUsd) return 'Market-Cap';
    if (t.volume5mUsd < c.minVolume5mUsd) return 'Volumen';
    if (t.priceChange5m < c.minPriceChange5mPct || t.priceChange5m > c.maxPriceChange5mPct) return 'Kursänderung';
    if (ratio < c.minBuySellRatio5m) return 'Kauf/Verkauf-Verhältnis';
    if (c.maxPairAgeHours > 0 && ageH > c.maxPairAgeHours) return 'zu alt';
    return '';
  }

  async function scan() {
    const c = cfg();
    try {
      const mints = await getTrendingCandidates();
      const data = await getTokens(mints);
      stats.scans++; stats.candidates = data.size; stats.lastScan = Date.now();
      const hits = [...data.values()].filter((t) => !filter(t, c))
        .sort((a, b) => b.volume5mUsd - a.volume5mUsd);
      stats.matches += hits.length;
      for (const t of hits) {
        if (!momentum.active) break;
        const pos = await engine.tryBuy({
          mint: t.mint, symbol: t.symbol, source: 'momentum', priceHint: t.priceSol,
          reason: `5m: +${t.priceChange5m}% · Vol $${Math.round(t.volume5mUsd)} · ${t.buys5m}/${t.sells5m} Käufe/Verk.`,
        });
        if (pos) stats.bought++;
      }
    } catch (e) {
      log('error', 'momentum', `Scan fehlgeschlagen: ${e.message}`);
    }
    if (momentum.active) timer = setTimeout(scan, Math.max(10, c.pollSec) * 1000);
  }

  const momentum = {
    active: false,
    filter,
    start() {
      if (this.active) return;
      this.active = true;
      log('info', 'momentum', 'Momentum-Scanner aktiv');
      scan();
    },
    stop() {
      this.active = false;
      clearTimeout(timer);
      log('info', 'momentum', 'Momentum-Scanner gestoppt');
    },
    status() { return { active: this.active, ...stats }; },
  };
  return momentum;
}
