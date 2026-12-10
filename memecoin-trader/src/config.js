import 'dotenv/config';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
export const DATA_DIR = path.join(root, 'data');
export const PUBLIC_DIR = path.join(root, 'public');
const SETTINGS_FILE = path.join(DATA_DIR, 'settings.json');

const env = process.env;

/** Feste Einstellungen aus .env (nicht im Dashboard änderbar). */
export const ENV = {
  privateKey: env.PRIVATE_KEY?.trim() || '',
  liveAllowed: env.LIVE_TRADING === 'true',
  rpcUrl: env.RPC_URL || 'https://api.mainnet-beta.solana.com',
  rpcWsUrl: env.RPC_WS_URL || undefined,
  port: Number(env.PORT || 8787),
  host: env.HOST || '127.0.0.1',
  dashboardPassword: env.DASHBOARD_PASSWORD || '',
  jupiterApi: env.JUPITER_API || 'https://lite-api.jup.ag/swap/v1',
  pumpPortalWs: env.PUMPPORTAL_WS || 'wss://pumpportal.fun/api/data',
  pumpPortalTrade: env.PUMPPORTAL_TRADE || 'https://pumpportal.fun/api/trade-local',
  dexscreenerApi: env.DEXSCREENER_API || 'https://api.dexscreener.com',
  rugcheckApi: env.RUGCHECK_API || 'https://api.rugcheck.xyz/v1',
};

/** Einstellungen, die im Dashboard geändert werden können. */
export const DEFAULT_SETTINGS = {
  // Risiko-Management (gilt für alle Strategien)
  risk: {
    buySol: 0.05,            // SOL pro Trade
    maxOpenPositions: 5,
    maxExposureSol: 0.3,     // Summe aller offenen Positionen
    minSolReserve: 0.05,     // bleibt immer für Gebühren in der Wallet
    dailyLossLimitSol: 0.2,  // Bot stoppt, wenn der Tagesverlust das erreicht
    slippagePct: 15,
    priorityFeeSol: 0.0005,
    cooldownSec: 20,         // Mindestabstand zwischen zwei Käufen
  },
  // Ausstieg pro Position
  exit: {
    takeProfitPct: 100,      // verkauft bei +100 %
    partialTakeProfit: true, // bei TP nur Hälfte verkaufen, Rest läuft mit Trailing-Stop
    stopLossPct: 30,         // verkauft bei -30 %
    trailingStopPct: 25,     // verkauft, wenn Kurs 25 % unter das Hoch fällt (nach Aktivierung)
    trailingActivatePct: 40, // Trailing-Stop wird ab +40 % aktiv
    maxHoldMinutes: 60,      // spätestens dann verkaufen
  },
  // Rug-Schutz
  safety: {
    requireMintRevoked: true,
    requireFreezeRevoked: true,
    maxTop10HolderPct: 40,   // ohne Bonding-Curve/Pool
    maxRugcheckScore: 5000,  // RugCheck "score" (höher = riskanter); 0 = aus
    rejectOnRugcheckDanger: true,
    rugcheckFailOpen: false, // wenn RugCheck nicht erreichbar: false = nicht kaufen
  },
  strategies: {
    sniper: {
      enabled: false,
      minInitialBuySol: 0.5,   // Dev muss mindestens so viel selbst gekauft haben
      maxInitialBuySol: 5,     // ... aber nicht mehr (sonst Dump-Gefahr)
      maxDevSupplyPct: 15,
      waitSec: 15,             // erst so lange beobachten, dann prüfen
      minBuysInWindow: 5,      // Mindestanzahl Käufe anderer Trader im Fenster
      minUniqueBuyers: 4,
      maxMarketCapSol: 80,
      nameBlacklist: ['test', 'rug', 'scam'],
    },
    momentum: {
      enabled: false,
      pollSec: 30,
      minLiquidityUsd: 15000,
      minMarketCapUsd: 50000,
      maxMarketCapUsd: 5000000,
      minVolume5mUsd: 10000,
      minPriceChange5mPct: 8,
      maxPriceChange5mPct: 60,   // nicht in senkrechte Kerzen kaufen
      minBuySellRatio5m: 1.3,
      maxPairAgeHours: 72,
    },
    copytrade: {
      enabled: false,
      wallets: [],               // [{ address, label, buySol? }]
      copySells: true,           // wenn die Wallet verkauft, auch verkaufen
      minSourceBuySol: 0.2,      // kleine Käufe der Quelle ignorieren
      skipSafetyCheck: false,
    },
  },
};

function deepMerge(base, over) {
  if (Array.isArray(base) || typeof base !== 'object' || base === null) return over ?? base;
  const out = { ...base };
  for (const [k, v] of Object.entries(over || {})) {
    out[k] = k in base && typeof base[k] === 'object' && !Array.isArray(base[k]) && base[k] !== null
      ? deepMerge(base[k], v)
      : v;
  }
  return out;
}

export function loadSettings() {
  try {
    const saved = JSON.parse(fs.readFileSync(SETTINGS_FILE, 'utf8'));
    return deepMerge(DEFAULT_SETTINGS, saved);
  } catch {
    return structuredClone(DEFAULT_SETTINGS);
  }
}

export function saveSettings(settings) {
  fs.mkdirSync(DATA_DIR, { recursive: true });
  fs.writeFileSync(SETTINGS_FILE, JSON.stringify(settings, null, 2));
}

export function mergeSettings(current, patch) {
  return deepMerge(current, patch);
}
