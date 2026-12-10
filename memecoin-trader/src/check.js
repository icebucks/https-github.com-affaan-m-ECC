// Verbindungstest: node src/check.js
import { ENV } from './config.js';
import { publicKey, getSolBalance, connection } from './wallet.js';
import { fetchJson, SOL_MINT } from './util.js';

const ok = (m) => console.log('  ✅', m);
const bad = (m) => console.log('  ❌', m);

console.log('Memecoin-Trader – Verbindungstest\n');
console.log(publicKey ? `Wallet: ${publicKey.toBase58()}` : 'Keine Wallet (PRIVATE_KEY leer) – nur Simulation möglich');
console.log(`Live-Handel: ${ENV.liveAllowed ? 'erlaubt' : 'gesperrt'}\n`);

const tests = [
  ['Solana-RPC', async () => `Slot ${await connection.getSlot()}${publicKey ? `, Guthaben ${(await getSolBalance()).toFixed(4)} SOL` : ''}`],
  ['DexScreener', async () => `${(await fetchJson(`${ENV.dexscreenerApi}/token-boosts/latest/v1`)).length} Trend-Tokens`],
  ['Jupiter', async () => {
    const q = await fetchJson(`${ENV.jupiterApi}/quote?inputMint=${SOL_MINT}&outputMint=EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v&amount=100000000&slippageBps=50`);
    return `0.1 SOL = ${(Number(q.outAmount) / 1e6).toFixed(2)} USDC`;
  }],
  ['RugCheck', async () => `Score USDC: ${(await fetchJson(`${ENV.rugcheckApi}/tokens/EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v/report/summary`)).score}`],
  ['PumpPortal', async () => {
    const { default: WebSocket } = await import('ws');
    return new Promise((resolve, reject) => {
      const ws = new WebSocket(ENV.pumpPortalWs);
      const t = setTimeout(() => { ws.terminate(); reject(new Error('Timeout')); }, 15000);
      ws.on('open', () => ws.send(JSON.stringify({ method: 'subscribeNewToken' })));
      ws.on('message', (b) => {
        const m = JSON.parse(b.toString());
        if (m.mint) { clearTimeout(t); ws.close(); resolve(`neuer Token empfangen: ${m.symbol}`); }
      });
      ws.on('error', (e) => { clearTimeout(t); reject(e); });
    });
  }],
];

for (const [name, fn] of tests) {
  try { ok(`${name}: ${await fn()}`); } catch (e) { bad(`${name}: ${e.message}`); }
}
process.exit(0);
