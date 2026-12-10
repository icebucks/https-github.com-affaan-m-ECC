import { ENV } from './config.js';
import { fetchJson, SOL_MINT } from './util.js';

let solUsd = 0;
export const getSolUsd = () => solUsd;

function bestPair(pairs, mint) {
  const own = pairs.filter((p) => p.chainId === 'solana' && p.baseToken?.address === mint);
  own.sort((a, b) => (b.liquidity?.usd || 0) - (a.liquidity?.usd || 0));
  return own[0] || null;
}

function updateSolUsd(pairs) {
  for (const p of pairs) {
    if (p.quoteToken?.address === SOL_MINT && Number(p.priceNative) > 0 && Number(p.priceUsd) > 0) {
      solUsd = Number(p.priceUsd) / Number(p.priceNative);
      return;
    }
  }
}

/** Normalisierte Marktdaten des liquidesten Pools eines Tokens. */
export function normalizePair(p) {
  if (!p) return null;
  const priceUsd = Number(p.priceUsd) || 0;
  const priceSol = p.quoteToken?.address === SOL_MINT
    ? Number(p.priceNative)
    : (solUsd ? priceUsd / solUsd : 0);
  const m5 = p.txns?.m5 || { buys: 0, sells: 0 };
  return {
    mint: p.baseToken.address,
    symbol: p.baseToken.symbol,
    name: p.baseToken.name,
    dex: p.dexId,
    pairAddress: p.pairAddress,
    url: p.url,
    priceUsd,
    priceSol,
    liquidityUsd: p.liquidity?.usd || 0,
    marketCapUsd: p.marketCap || p.fdv || 0,
    volume5mUsd: p.volume?.m5 || 0,
    volume1hUsd: p.volume?.h1 || 0,
    priceChange5m: p.priceChange?.m5 ?? 0,
    priceChange1h: p.priceChange?.h1 ?? 0,
    buys5m: m5.buys,
    sells5m: m5.sells,
    pairCreatedAt: p.pairCreatedAt || 0,
  };
}

/** Marktdaten für bis zu 30 Tokens auf einmal. Gibt Map mint -> Daten zurück. */
export async function getTokens(mints) {
  const out = new Map();
  for (let i = 0; i < mints.length; i += 30) {
    const chunk = mints.slice(i, i + 30);
    const pairs = await fetchJson(`${ENV.dexscreenerApi}/tokens/v1/solana/${chunk.join(',')}`);
    if (!Array.isArray(pairs)) continue;
    updateSolUsd(pairs);
    for (const mint of chunk) {
      const n = normalizePair(bestPair(pairs, mint));
      if (n) out.set(mint, n);
    }
  }
  return out;
}

export async function getToken(mint) {
  return (await getTokens([mint])).get(mint) || null;
}

/** Kandidaten für Momentum: neueste Profile + Boosts von DexScreener. */
export async function getTrendingCandidates() {
  const urls = [
    `${ENV.dexscreenerApi}/token-profiles/latest/v1`,
    `${ENV.dexscreenerApi}/token-boosts/latest/v1`,
    `${ENV.dexscreenerApi}/token-boosts/top/v1`,
  ];
  const results = await Promise.allSettled(urls.map((u) => fetchJson(u)));
  const mints = new Set();
  for (const r of results) {
    if (r.status !== 'fulfilled' || !Array.isArray(r.value)) continue;
    for (const t of r.value) if (t.chainId === 'solana' && t.tokenAddress) mints.add(t.tokenAddress);
  }
  return [...mints];
}

/** SOL-Kurs regelmäßig aktualisieren (über den liquidesten SOL/USDC-Pool). */
export async function refreshSolUsd() {
  try {
    const pairs = await fetchJson(`${ENV.dexscreenerApi}/tokens/v1/solana/${SOL_MINT}`);
    const usdc = (pairs || []).filter((p) => ['USDC', 'USDT'].includes(p.quoteToken?.symbol) && p.baseToken?.address === SOL_MINT)
      .sort((a, b) => (b.liquidity?.usd || 0) - (a.liquidity?.usd || 0))[0];
    if (usdc) solUsd = Number(usdc.priceUsd);
  } catch { /* nächster Versuch */ }
  return solUsd;
}
