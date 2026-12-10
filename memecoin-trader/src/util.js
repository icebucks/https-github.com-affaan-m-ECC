export const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
export const SOL_MINT = 'So11111111111111111111111111111111111111112';
export const LAMPORTS = 1_000_000_000;

export async function fetchJson(url, opts = {}, timeoutMs = 10_000) {
  const ctrl = new AbortController();
  const timer = setTimeout(() => ctrl.abort(), timeoutMs);
  try {
    const res = await fetch(url, { ...opts, signal: ctrl.signal });
    if (!res.ok) {
      const body = await res.text().catch(() => '');
      throw new Error(`HTTP ${res.status} ${url.split('?')[0]} ${body.slice(0, 200)}`);
    }
    return await res.json();
  } finally {
    clearTimeout(timer);
  }
}

export const isPumpMint = (mint) => mint.endsWith('pump');
export const short = (s) => (s ? `${s.slice(0, 4)}…${s.slice(-4)}` : '');
