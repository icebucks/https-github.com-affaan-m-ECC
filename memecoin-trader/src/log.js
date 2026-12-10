import { EventEmitter } from 'node:events';
import fs from 'node:fs';
import path from 'node:path';
import { DATA_DIR } from './config.js';

export const bus = new EventEmitter();
bus.setMaxListeners(50);

const recent = [];
const LOG_FILE = path.join(DATA_DIR, 'trader.log');

export function log(level, source, msg, extra) {
  const entry = { t: Date.now(), level, source, msg, ...(extra ? { extra } : {}) };
  recent.push(entry);
  if (recent.length > 300) recent.shift();
  const line = `${new Date(entry.t).toISOString()} [${level}] ${source}: ${msg}${extra ? ' ' + JSON.stringify(extra) : ''}`;
  (level === 'error' ? console.error : console.log)(line);
  try { fs.appendFileSync(LOG_FILE, line + '\n'); } catch { /* data dir fehlt evtl. noch */ }
  bus.emit('log', entry);
}

export const recentLogs = () => recent.slice(-150);
