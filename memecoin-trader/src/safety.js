import { PublicKey } from '@solana/web3.js';
import { connection } from './wallet.js';
import { ENV } from './config.js';
import { fetchJson } from './util.js';

const cache = new Map(); // mint -> { t, result }
const CACHE_MS = 5 * 60_000;

/**
 * Prüft einen Token auf typische Rug-Risiken.
 * Ergebnis: { ok, reasons: string[], info }
 */
export async function checkToken(mint, safety) {
  const hit = cache.get(mint);
  if (hit && Date.now() - hit.t < CACHE_MS) return hit.result;

  const reasons = [];
  const info = {};

  // 1) On-Chain: Mint- und Freeze-Authority
  try {
    const acc = await connection.getParsedAccountInfo(new PublicKey(mint));
    const parsed = acc.value?.data?.parsed?.info;
    if (!parsed) {
      reasons.push('Mint-Account nicht lesbar');
    } else {
      info.mintAuthority = parsed.mintAuthority;
      info.freezeAuthority = parsed.freezeAuthority;
      info.decimals = parsed.decimals;
      if (safety.requireMintRevoked && parsed.mintAuthority) reasons.push('Mint-Authority aktiv (Dev kann nachdrucken)');
      if (safety.requireFreezeRevoked && parsed.freezeAuthority) reasons.push('Freeze-Authority aktiv (Dev kann Wallets sperren)');
    }
  } catch (e) {
    reasons.push(`RPC-Fehler bei Mint-Prüfung: ${e.message}`);
  }

  // 2) Holder-Konzentration (Programm-Accounts wie Bonding-Curve/Pools ausgenommen)
  if (safety.maxTop10HolderPct > 0) {
    try {
      const pk = new PublicKey(mint);
      const [largest, supply] = await Promise.all([
        connection.getTokenLargestAccounts(pk),
        connection.getTokenSupply(pk),
      ]);
      const total = Number(supply.value.amount);
      const accounts = largest.value.slice(0, 20);
      const owners = await connection.getMultipleParsedAccounts(accounts.map((a) => a.address));
      let top = 0; let counted = 0;
      accounts.forEach((a, i) => {
        const owner = owners.value[i]?.data?.parsed?.info?.owner;
        // PDAs (nicht auf der Kurve) gehören Programmen: Bonding-Curve, AMM-Pools, Locker
        if (owner && !PublicKey.isOnCurve(new PublicKey(owner).toBytes())) return;
        if (counted < 10) { top += Number(a.amount); counted++; }
      });
      info.top10HolderPct = total ? (top / total) * 100 : 0;
      if (info.top10HolderPct > safety.maxTop10HolderPct) {
        reasons.push(`Top-10-Holder besitzen ${info.top10HolderPct.toFixed(1)} %`);
      }
    } catch (e) {
      info.holderCheckError = e.message; // bei sehr neuen Tokens normal; nicht blockieren
    }
  }

  // 3) RugCheck.xyz
  if (safety.maxRugcheckScore > 0 || safety.rejectOnRugcheckDanger) {
    try {
      const r = await fetchJson(`${ENV.rugcheckApi}/tokens/${mint}/report/summary`, {}, 8000);
      info.rugcheckScore = r.score;
      info.rugcheckRisks = (r.risks || []).map((x) => `${x.level}: ${x.name}`);
      if (safety.maxRugcheckScore > 0 && r.score > safety.maxRugcheckScore) {
        reasons.push(`RugCheck-Score ${r.score} > ${safety.maxRugcheckScore}`);
      }
      if (safety.rejectOnRugcheckDanger) {
        const danger = (r.risks || []).filter((x) => x.level === 'danger').map((x) => x.name);
        if (danger.length) reasons.push(`RugCheck-Gefahr: ${danger.join(', ')}`);
      }
    } catch (e) {
      info.rugcheckError = e.message;
      if (!safety.rugcheckFailOpen) reasons.push('RugCheck nicht erreichbar');
    }
  }

  const result = { ok: reasons.length === 0, reasons, info };
  cache.set(mint, { t: Date.now(), result });
  return result;
}
