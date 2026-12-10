import { test } from 'node:test';
import assert from 'node:assert/strict';
import { exitDecision } from '../src/engine.js';
import { analyzeTx } from '../src/strategies/copytrade.js';
import { createMomentum } from '../src/strategies/momentum.js';
import { DEFAULT_SETTINGS, mergeSettings } from '../src/config.js';

const exit = DEFAULT_SETTINGS.exit;
const pos = (priceSol, highPriceSol = priceSol, extra = {}) => ({
  entryPriceSol: 1, priceSol, highPriceSol: Math.max(highPriceSol, priceSol), openedAt: Date.now(), tpHit: false, ...extra,
});

test('Stop-Loss greift bei -30 %', () => {
  assert.equal(exitDecision(pos(0.69), exit).pct, 100);
  assert.equal(exitDecision(pos(0.75), exit), null);
});

test('Take-Profit verkauft Hälfte, danach nicht erneut', () => {
  const d = exitDecision(pos(2.1), exit);
  assert.equal(d.pct, 50); assert.ok(d.markTp);
  assert.equal(exitDecision(pos(2.1, 2.1, { tpHit: true }), exit), null);
});

test('Trailing-Stop nach Aktivierung', () => {
  // Hoch bei +80 %, jetzt 30 % darunter
  assert.match(exitDecision(pos(1.26, 1.8), exit).reason, /Trailing/);
  // Hoch nur +30 % (unter Aktivierung) -> kein Trailing
  assert.equal(exitDecision(pos(0.95, 1.3), exit), null);
});

test('Max. Haltedauer', () => {
  const old = pos(1.05, 1.05, { openedAt: Date.now() - 61 * 60_000 });
  assert.match(exitDecision(old, exit).reason, /Haltedauer/);
});

test('Einstellungen zusammenführen behält Standardwerte', () => {
  const s = mergeSettings(DEFAULT_SETTINGS, { risk: { buySol: 0.1 }, strategies: { copytrade: { wallets: [{ address: 'x' }] } } });
  assert.equal(s.risk.buySol, 0.1);
  assert.equal(s.risk.maxOpenPositions, DEFAULT_SETTINGS.risk.maxOpenPositions);
  assert.equal(s.strategies.copytrade.wallets.length, 1);
  assert.equal(DEFAULT_SETTINGS.strategies.copytrade.wallets.length, 0);
});

test('Copytrade erkennt Kauf und Verkauf', () => {
  const W = 'Wallet111';
  const bal = (mint, ui) => ({ owner: W, mint, uiTokenAmount: { uiAmount: ui } });
  const tx = (pre, post, solPre, solPost) => ({
    meta: { err: null, preTokenBalances: pre, postTokenBalances: post, preBalances: [solPre], postBalances: [solPost] },
    transaction: { message: { accountKeys: [{ pubkey: { toBase58: () => W } }] } },
  });
  const buy = analyzeTx(tx([], [bal('MEME', 1000)], 2e9, 1.5e9), W);
  assert.deepEqual(buy.map((e) => [e.mint, e.side]), [['MEME', 'buy']]);
  assert.equal(buy[0].solDelta, -0.5);
  const sell = analyzeTx(tx([bal('MEME', 1000)], [bal('MEME', 250)], 1e9, 1.4e9), W);
  assert.equal(sell[0].side, 'sell');
  assert.equal(sell[0].tokenDelta, -750);
  assert.equal(sell[0].preAmount, 1000);
});

test('Momentum-Filter', () => {
  const m = createMomentum({ settings: DEFAULT_SETTINGS });
  const c = DEFAULT_SETTINGS.strategies.momentum;
  const good = { liquidityUsd: 50000, marketCapUsd: 400000, volume5mUsd: 30000, priceChange5m: 15, buys5m: 120, sells5m: 60, pairCreatedAt: Date.now() - 3600_000 };
  assert.equal(m.filter(good, c), '');
  assert.equal(m.filter({ ...good, priceChange5m: 90 }, c), 'Kursänderung');
  assert.equal(m.filter({ ...good, liquidityUsd: 1000 }, c), 'Liquidität');
  assert.equal(m.filter({ ...good, sells5m: 110 }, c), 'Kauf/Verkauf-Verhältnis');
});
