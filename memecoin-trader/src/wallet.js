import { Connection, Keypair, PublicKey } from '@solana/web3.js';
import bs58 from 'bs58';
import { ENV } from './config.js';
import { LAMPORTS } from './util.js';

export const connection = new Connection(ENV.rpcUrl, {
  commitment: 'confirmed',
  wsEndpoint: ENV.rpcWsUrl,
});

function parseKey(raw) {
  if (!raw) return null;
  try {
    if (raw.startsWith('[')) return Keypair.fromSecretKey(Uint8Array.from(JSON.parse(raw)));
    return Keypair.fromSecretKey(bs58.decode(raw));
  } catch {
    throw new Error('PRIVATE_KEY in .env ist ungültig (erwartet Base58 oder JSON-Array).');
  }
}

export const keypair = parseKey(ENV.privateKey);
export const publicKey = keypair?.publicKey ?? null;

export async function getSolBalance() {
  if (!publicKey) return 0;
  return (await connection.getBalance(publicKey)) / LAMPORTS;
}

/** Rohmenge (Basiseinheiten) und Dezimalstellen eines Tokens in der eigenen Wallet. */
export async function getTokenBalance(mint) {
  if (!publicKey) return { raw: 0n, ui: 0, decimals: 0 };
  const res = await connection.getParsedTokenAccountsByOwner(publicKey, { mint: new PublicKey(mint) });
  let raw = 0n; let decimals = 0;
  for (const acc of res.value) {
    const ta = acc.account.data.parsed.info.tokenAmount;
    raw += BigInt(ta.amount);
    decimals = ta.decimals;
  }
  return { raw, ui: Number(raw) / 10 ** decimals, decimals };
}
