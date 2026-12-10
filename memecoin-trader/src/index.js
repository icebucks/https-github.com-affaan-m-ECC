import { engine } from './engine.js';
import { startServer } from './server.js';
import { createSniper } from './strategies/sniper.js';
import { createMomentum } from './strategies/momentum.js';
import { createCopytrade } from './strategies/copytrade.js';
import { ENV } from './config.js';
import { publicKey } from './wallet.js';
import { log } from './log.js';

engine.registerStrategy('sniper', createSniper(engine));
engine.registerStrategy('momentum', createMomentum(engine));
engine.registerStrategy('copytrade', createCopytrade(engine));

log('info', 'main', `Wallet: ${publicKey ? publicKey.toBase58() : 'keine (nur Simulation)'}`);
log('info', 'main', `Live-Handel ${ENV.liveAllowed ? 'erlaubt (im Dashboard aktivieren)' : 'gesperrt (LIVE_TRADING=false)'}`);

engine.loop();
startServer();

let shuttingDown = false;
for (const sig of ['SIGINT', 'SIGTERM']) {
  process.on(sig, () => {
    if (shuttingDown) process.exit(1);
    shuttingDown = true;
    engine.stop('Programm beendet');
    engine.persist();
    log('warn', 'main', 'Beendet. Offene Positionen bleiben in der Wallet und werden beim nächsten Start weiter überwacht.');
    process.exit(0);
  });
}
process.on('unhandledRejection', (e) => log('error', 'main', `Unbehandelt: ${e?.message || e}`));
