import express from 'express';
import crypto from 'node:crypto';
import { ENV, PUBLIC_DIR } from './config.js';
import { engine } from './engine.js';
import { bus, recentLogs, log } from './log.js';
import { checkToken } from './safety.js';
import { PublicKey } from '@solana/web3.js';

function safeEqual(a, b) {
  const x = Buffer.from(a); const y = Buffer.from(b);
  return x.length === y.length && crypto.timingSafeEqual(x, y);
}

export function startServer() {
  const local = ['127.0.0.1', 'localhost', '::1'].includes(ENV.host);
  if (!local && !ENV.dashboardPassword) {
    throw new Error('HOST ist nicht lokal: DASHBOARD_PASSWORD in .env setzen!');
  }

  const app = express();
  app.disable('x-powered-by');

  if (ENV.dashboardPassword) {
    app.use((req, res, next) => {
      const [type, value] = (req.headers.authorization || '').split(' ');
      if (type === 'Basic' && value) {
        const [, pass] = Buffer.from(value, 'base64').toString().split(':');
        if (pass && safeEqual(pass, ENV.dashboardPassword)) return next();
      }
      res.set('WWW-Authenticate', 'Basic realm="Memecoin-Trader"').status(401).send('Login erforderlich');
    });
  }

  app.use(express.json({ limit: '200kb' }));
  // Schreibende Anfragen nur als JSON (schützt vor Formular-Angriffen anderer Webseiten)
  app.use('/api', (req, res, next) => {
    if (req.method === 'POST' && !req.is('application/json')) return res.status(415).json({ error: 'JSON erwartet' });
    next();
  });
  app.use(express.static(PUBLIC_DIR));

  const wrap = (fn) => async (req, res) => {
    try { res.json((await fn(req)) ?? { ok: true }); } catch (e) { res.status(400).json({ error: e.message }); }
  };
  const validMint = (m) => { try { new PublicKey(m); return true; } catch { return false; } };

  app.get('/api/state', (req, res) => res.json(engine.snapshot()));
  app.get('/api/logs', (req, res) => res.json(recentLogs()));
  app.post('/api/start', wrap(() => engine.start()));
  app.post('/api/stop', wrap(() => engine.stop('manuell')));
  app.post('/api/live', wrap((req) => {
    if (req.body.on && req.body.confirm !== 'ECHTES GELD') throw new Error('Bestätigung fehlt');
    engine.setLive(!!req.body.on);
  }));
  app.post('/api/settings', wrap((req) => engine.updateSettings(req.body || {})));
  app.post('/api/positions/:id/sell', wrap(async (req) => {
    const pct = Math.min(100, Math.max(1, Number(req.body.pct) || 100));
    const ok = await engine.sellPosition(req.params.id, pct, 'manuell');
    if (!ok) throw new Error('Verkauf fehlgeschlagen – siehe Log');
  }));
  app.post('/api/sell-all', wrap(async () => { engine.stop('Panik-Verkauf'); await engine.sellAll(); }));
  app.post('/api/buy', wrap(async (req) => {
    const { mint, sol } = req.body;
    if (!validMint(mint)) throw new Error('Ungültige Token-Adresse');
    if (!engine.running) throw new Error('Bot ist gestoppt – erst starten');
    const pos = await engine.tryBuy({ mint, source: 'manuell', reason: 'manueller Kauf', buySol: Number(sol) || undefined });
    if (!pos) throw new Error('Kauf nicht ausgeführt – siehe Log');
    return pos;
  }));
  app.get('/api/check/:mint', wrap(async (req) => {
    if (!validMint(req.params.mint)) throw new Error('Ungültige Token-Adresse');
    return checkToken(req.params.mint, engine.settings.safety);
  }));

  // Server-Sent Events: Live-Updates fürs Dashboard
  app.get('/api/stream', (req, res) => {
    res.set({ 'Content-Type': 'text/event-stream', 'Cache-Control': 'no-cache', Connection: 'keep-alive' });
    res.flushHeaders();
    const send = (type, data) => res.write(`event: ${type}\ndata: ${JSON.stringify(data)}\n\n`);
    send('state', engine.snapshot());
    send('logs', recentLogs());
    let pending = false;
    const onState = () => {
      if (pending) return; pending = true;
      setTimeout(() => { pending = false; send('state', engine.snapshot()); }, 500);
    };
    const onLog = (e) => { if (e.level !== 'debug') send('log', e); };
    bus.on('state', onState); bus.on('log', onLog);
    const ping = setInterval(() => res.write(': ping\n\n'), 20_000);
    req.on('close', () => { bus.off('state', onState); bus.off('log', onLog); clearInterval(ping); });
  });

  app.listen(ENV.port, ENV.host, () => {
    log('info', 'server', `Dashboard: http://${ENV.host === '0.0.0.0' ? 'localhost' : ENV.host}:${ENV.port}`);
  });
}
