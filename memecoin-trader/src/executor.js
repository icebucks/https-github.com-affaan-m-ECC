import { VersionedTransaction } from '@solana/web3.js';
import { connection, keypair, publicKey, getTokenBalance } from './wallet.js';
import { ENV } from './config.js';
import { fetchJson, isPumpMint, sleep, SOL_MINT, LAMPORTS } from './util.js';
import { log } from './log.js';

const PAPER_FEE = 0.01; // angenommene DEX-/Plattformgebühr im Simulationsmodus

/**
 * Kauft `solAmount` SOL des Tokens.
 * Gibt { tokens, solSpent, priceSol, signature } zurück.
 */
export async function buy({ mint, solAmount, priceSol, live, risk }) {
  if (!live) {
    if (!(priceSol > 0)) throw new Error('Kein Kurs für Simulation');
    const fill = priceSol * (1 + Math.min(risk.slippagePct, 10) / 200); // halbe Slippage als Annahme
    const tokens = (solAmount * (1 - PAPER_FEE)) / fill;
    return { tokens, solSpent: solAmount + risk.priorityFeeSol, priceSol: solAmount / tokens, signature: 'paper' };
  }
  requireWallet();
  const signature = isPumpMint(mint)
    ? await pumpPortalTrade({ mint, action: 'buy', amount: solAmount, denominatedInSol: true, risk })
    : await jupiterSwap({ inputMint: SOL_MINT, outputMint: mint, amountRaw: BigInt(Math.floor(solAmount * LAMPORTS)), risk })
      .catch(async (e) => {
        log('warn', 'executor', `Jupiter-Kauf fehlgeschlagen (${e.message}), versuche PumpPortal`);
        return pumpPortalTrade({ mint, action: 'buy', amount: solAmount, denominatedInSol: true, risk });
      });
  const { tokenDelta, solDelta } = await readFill(signature, mint);
  if (!(tokenDelta > 0)) throw new Error(`Kauf ohne Token-Eingang (Tx ${signature})`);
  return { tokens: tokenDelta, solSpent: -solDelta, priceSol: -solDelta / tokenDelta, signature };
}

/**
 * Verkauft `pct` Prozent der Position (live: des Wallet-Bestands).
 * Gibt { tokensSold, solReceived, signature } zurück.
 */
export async function sell({ mint, pct, tokensHeld, priceSol, live, risk }) {
  if (!live) {
    if (!(priceSol > 0)) throw new Error('Kein Kurs für Simulation');
    const tokensSold = tokensHeld * (pct / 100);
    const fill = priceSol * (1 - Math.min(risk.slippagePct, 10) / 200);
    return { tokensSold, solReceived: tokensSold * fill * (1 - PAPER_FEE) - risk.priorityFeeSol, signature: 'paper' };
  }
  requireWallet();
  const bal = await getTokenBalance(mint);
  if (bal.raw === 0n) throw new Error('Kein Token-Bestand in der Wallet');
  const amountRaw = pct >= 100 ? bal.raw : (bal.raw * BigInt(Math.round(pct * 100))) / 10000n;
  const signature = isPumpMint(mint)
    ? await pumpPortalTrade({ mint, action: 'sell', amount: pct >= 100 ? '100%' : `${pct}%`, denominatedInSol: false, risk })
    : await jupiterSwap({ inputMint: mint, outputMint: SOL_MINT, amountRaw, risk })
      .catch(async (e) => {
        log('warn', 'executor', `Jupiter-Verkauf fehlgeschlagen (${e.message}), versuche PumpPortal`);
        return pumpPortalTrade({ mint, action: 'sell', amount: `${pct}%`, denominatedInSol: false, risk });
      });
  const { tokenDelta, solDelta } = await readFill(signature, mint);
  return { tokensSold: -tokenDelta, solReceived: solDelta, signature };
}

function requireWallet() {
  if (!keypair) throw new Error('Kein PRIVATE_KEY in .env – Live-Handel nicht möglich');
}

async function jupiterSwap({ inputMint, outputMint, amountRaw, risk }) {
  const qs = new URLSearchParams({
    inputMint, outputMint,
    amount: amountRaw.toString(),
    slippageBps: String(Math.round(risk.slippagePct * 100)),
    restrictIntermediateTokens: 'true',
  });
  const quote = await fetchJson(`${ENV.jupiterApi}/quote?${qs}`);
  if (!quote?.outAmount) throw new Error('Keine Jupiter-Route');
  const swap = await fetchJson(`${ENV.jupiterApi}/swap`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      quoteResponse: quote,
      userPublicKey: publicKey.toBase58(),
      wrapAndUnwrapSol: true,
      dynamicComputeUnitLimit: true,
      dynamicSlippage: true,
      prioritizationFeeLamports: {
        priorityLevelWithMaxLamports: { maxLamports: Math.round(risk.priorityFeeSol * LAMPORTS), priorityLevel: 'veryHigh' },
      },
    }),
  });
  const tx = VersionedTransaction.deserialize(Buffer.from(swap.swapTransaction, 'base64'));
  return signAndSend(tx);
}

async function pumpPortalTrade({ mint, action, amount, denominatedInSol, risk }) {
  const res = await fetch(ENV.pumpPortalTrade, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      publicKey: publicKey.toBase58(),
      action, mint, amount,
      denominatedInSol: String(denominatedInSol),
      slippage: risk.slippagePct,
      priorityFee: risk.priorityFeeSol,
      pool: 'auto',
    }),
  });
  if (res.status !== 200) throw new Error(`PumpPortal ${res.status}: ${(await res.text()).slice(0, 200)}`);
  const tx = VersionedTransaction.deserialize(new Uint8Array(await res.arrayBuffer()));
  return signAndSend(tx);
}

async function signAndSend(tx) {
  tx.sign([keypair]);
  const raw = tx.serialize();
  const signature = await connection.sendRawTransaction(raw, { skipPreflight: true, maxRetries: 0 });
  log('info', 'executor', `Tx gesendet ${signature}`);
  // Selbst erneut senden, bis bestätigt oder Timeout (~60 s)
  const start = Date.now();
  while (Date.now() - start < 60_000) {
    const { value } = await connection.getSignatureStatuses([signature]);
    const st = value[0];
    if (st?.err) throw new Error(`Tx fehlgeschlagen: ${JSON.stringify(st.err)} (${signature})`);
    if (st?.confirmationStatus === 'confirmed' || st?.confirmationStatus === 'finalized') return signature;
    connection.sendRawTransaction(raw, { skipPreflight: true, maxRetries: 0 }).catch(() => {});
    await sleep(2000);
  }
  throw new Error(`Tx nicht bestätigt (Timeout): ${signature}`);
}

/** Liest aus der bestätigten Transaktion, wie viele Tokens/SOL sich bewegt haben. */
async function readFill(signature, mint) {
  const me = publicKey.toBase58();
  for (let i = 0; i < 10; i++) {
    const tx = await connection.getParsedTransaction(signature, { maxSupportedTransactionVersion: 0, commitment: 'confirmed' });
    if (tx?.meta) {
      const sum = (arr) => (arr || [])
        .filter((b) => b.owner === me && b.mint === mint)
        .reduce((s, b) => s + (b.uiTokenAmount.uiAmount || 0), 0);
      const tokenDelta = sum(tx.meta.postTokenBalances) - sum(tx.meta.preTokenBalances);
      const idx = tx.transaction.message.accountKeys.findIndex((k) => k.pubkey.toBase58() === me);
      const solDelta = (tx.meta.postBalances[idx] - tx.meta.preBalances[idx]) / LAMPORTS;
      return { tokenDelta, solDelta };
    }
    await sleep(1500);
  }
  throw new Error(`Transaktion nicht lesbar: ${signature}`);
}
