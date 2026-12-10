import { PublicKey } from '@solana/web3.js';
import { connection } from '../wallet.js';
import { log } from '../log.js';
import { LAMPORTS, SOL_MINT, short } from '../util.js';

const IGNORE = new Set([
  SOL_MINT,
  'EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v', // USDC
  'Es9vMFrzaCERmJfrF4H2FYD4KCoNkY11McCe8BenwNYB', // USDT
]);

/**
 * Wertet eine geparste Transaktion aus Sicht einer Wallet aus.
 * Reine Funktion (testbar). Gibt [{ mint, side, tokenDelta, preAmount, solDelta }] zurück.
 */
export function analyzeTx(tx, wallet) {
  if (!tx?.meta || tx.meta.err) return [];
  const byMint = new Map();
  const add = (arr, key) => {
    for (const b of arr || []) {
      if (b.owner !== wallet || IGNORE.has(b.mint)) continue;
      const e = byMint.get(b.mint) || { pre: 0, post: 0 };
      e[key] += b.uiTokenAmount.uiAmount || 0;
      byMint.set(b.mint, e);
    }
  };
  add(tx.meta.preTokenBalances, 'pre');
  add(tx.meta.postTokenBalances, 'post');
  const keys = tx.transaction.message.accountKeys.map((k) => (k.pubkey?.toBase58 ? k.pubkey.toBase58() : String(k.pubkey ?? k)));
  const idx = keys.indexOf(wallet);
  let solDelta = idx >= 0 ? (tx.meta.postBalances[idx] - tx.meta.preBalances[idx]) / LAMPORTS : 0;
  // WSOL-Bewegung der Wallet mitzählen (Swaps über Jupiter etc.)
  for (const [arr, sign] of [[tx.meta.postTokenBalances, 1], [tx.meta.preTokenBalances, -1]]) {
    for (const b of arr || []) if (b.owner === wallet && b.mint === SOL_MINT) solDelta += sign * (b.uiTokenAmount.uiAmount || 0);
  }
  const out = [];
  for (const [mint, e] of byMint) {
    const d = e.post - e.pre;
    if (Math.abs(d) < 1e-9) continue;
    out.push({ mint, side: d > 0 ? 'buy' : 'sell', tokenDelta: d, preAmount: e.pre, solDelta });
  }
  return out;
}

/**
 * Copytrading: hört per RPC-WebSocket auf die Transaktionen ausgewählter Wallets
 * und kopiert deren Käufe (und optional Verkäufe).
 */
export function createCopytrade(engine) {
  const subs = new Map(); // address -> subscriptionId
  const seen = new Set();
  let stats = { signals: 0, copiedBuys: 0, copiedSells: 0 };
  const cfg = () => engine.settings.strategies.copytrade;

  async function onSignature(walletCfg, signature) {
    if (seen.has(signature)) return;
    seen.add(signature);
    if (seen.size > 5000) seen.delete(seen.values().next().value);
    let tx = null;
    for (let i = 0; i < 5 && !tx; i++) {
      tx = await connection.getParsedTransaction(signature, { maxSupportedTransactionVersion: 0, commitment: 'confirmed' }).catch(() => null);
      if (!tx) await new Promise((r) => setTimeout(r, 800));
    }
    const c = cfg();
    const label = walletCfg.label || short(walletCfg.address);
    for (const ev of analyzeTx(tx, walletCfg.address)) {
      stats.signals++;
      if (ev.side === 'buy') {
        const spent = -ev.solDelta;
        if (spent < c.minSourceBuySol) {
          log('debug', 'copytrade', `${label} kaufte ${short(ev.mint)} für ${spent.toFixed(3)} SOL – zu klein`);
          continue;
        }
        const pos = await engine.tryBuy({
          mint: ev.mint, source: 'copytrade', buySol: walletCfg.buySol || undefined,
          skipSafety: c.skipSafetyCheck,
          reason: `${label} kaufte für ${spent.toFixed(3)} SOL`,
        });
        if (pos) stats.copiedBuys++;
      } else if (c.copySells && engine.positions.some((p) => p.mint === ev.mint)) {
        const pct = ev.preAmount > 0 ? Math.min(100, Math.round((-ev.tokenDelta / ev.preAmount) * 100)) : 100;
        stats.copiedSells++;
        await engine.sellMint(ev.mint, pct >= 90 ? 100 : pct, `${label} verkaufte ${pct} %`);
      }
    }
  }

  function subscribeAll() {
    for (const w of cfg().wallets) {
      if (!w.address || subs.has(w.address)) continue;
      try {
        const id = connection.onLogs(new PublicKey(w.address), (l) => {
          if (!l.err) onSignature(w, l.signature).catch((e) => log('error', 'copytrade', e.message));
        }, 'confirmed');
        subs.set(w.address, id);
        log('info', 'copytrade', `Folge Wallet ${w.label || short(w.address)}`);
      } catch (e) {
        log('error', 'copytrade', `Ungültige Wallet ${w.address}: ${e.message}`);
      }
    }
  }

  function unsubscribe(address) {
    const id = subs.get(address);
    if (id !== undefined) connection.removeOnLogsListener(id).catch(() => {});
    subs.delete(address);
  }

  const copytrade = {
    active: false,
    start() {
      if (this.active) return;
      this.active = true;
      if (!cfg().wallets.length) log('warn', 'copytrade', 'Keine Wallets eingetragen');
      subscribeAll();
    },
    stop() {
      this.active = false;
      for (const a of [...subs.keys()]) unsubscribe(a);
      log('info', 'copytrade', 'Copytrading gestoppt');
    },
    reconfigure() {
      if (!this.active) return;
      const wanted = new Set(cfg().wallets.map((w) => w.address));
      for (const a of [...subs.keys()]) if (!wanted.has(a)) unsubscribe(a);
      subscribeAll();
    },
    status() { return { active: this.active, following: subs.size, ...stats }; },
  };
  return copytrade;
}
