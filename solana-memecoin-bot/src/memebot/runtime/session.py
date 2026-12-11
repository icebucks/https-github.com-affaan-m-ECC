"""Startet eine Sitzung: Bot + Dashboard (+ Telegram). Desktop-Fenster (pywebview) oder ``--headless``.

Beenden (Option A, Entscheidung E10): Beim Schließen des Fensters erscheint der Dialog
„Alle verkaufen und beenden“ / „Ungeschützt offen lassen“ (mit Bestätigungstext) / „Abbrechen“.
Das Fenster schließt erst, wenn die Sitzung sauber beendet ist.
"""

from __future__ import annotations

import asyncio
import contextlib
import os
import threading
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

import structlog

from memebot.analysis.service import TradeAnalyzer
from memebot.api.mobile import MobileAuth, MobileServer
from memebot.api.server import DashboardServer
from memebot.app import AppContext
from memebot.database import state
from memebot.execution.paper import EurRates, PaperExecutor
from memebot.learning.service import LearningService
from memebot.market_data.coingecko import CoinGecko
from memebot.market_data.dexscreener import DexScreener
from memebot.market_data.geckoterminal import GeckoTerminal
from memebot.market_data.goplus import GoPlus
from memebot.market_data.jupiter import Jupiter
from memebot.market_data.pumpportal import stream
from memebot.market_data.rugcheck import RugCheck
from memebot.market_data.solana_rpc import SolanaRpc
from memebot.notify.telegram import COMMANDS, Telegram, TelegramNotifier, load_token
from memebot.runtime.control import Control
from memebot.runtime.events import Event
from memebot.runtime.orchestrator import Bot
from memebot.scanner.service import Scanner
from memebot.scoring.service import ScoringService
from memebot.security.service import SecurityService
from memebot.smartmoney.service import SmartMoneyService
from memebot.strategies.registry import active_strategies
from memebot.trading.engine import TradingEngine

log = structlog.get_logger(__name__)


@dataclass
class Clients:
    dex: DexScreener = field(default_factory=DexScreener)
    gecko: GeckoTerminal = field(default_factory=GeckoTerminal)
    jup: Jupiter = field(default_factory=lambda: Jupiter(api_key=os.environ.get("MEMEBOT_JUPITER_API_KEY")))
    cg: CoinGecko = field(default_factory=CoinGecko)
    rpc: SolanaRpc = field(default_factory=SolanaRpc)
    rc: RugCheck = field(default_factory=RugCheck)
    gp: GoPlus = field(default_factory=GoPlus)

    async def aclose(self) -> None:
        for c in (self.dex, self.gecko, self.jup, self.cg, self.rpc, self.rc, self.gp):
            with contextlib.suppress(Exception):
                await c.aclose()


async def build_bot(ctx: AppContext, clients: Clients) -> Bot:
    if ctx.state.mode != "paper" or ctx.config.trading.mode != "paper":
        # Live-Ausführung gibt es erst nach M10 + ausdrücklicher Freigabe (M12).
        raise PermissionError("Live-Modus ist nicht freigegeben – der Bot startet nur im Paper-Modus")
    cfg = ctx.config
    rates = EurRates(clients.cg)
    executor = PaperExecutor(cfg, clients.jup, rates)
    enabled: dict[str, bool] = {k: v.enabled for k, v in cfg.strategies.strategies.items()}
    strategies = await active_strategies(ctx.sessions, enabled)
    smart = SmartMoneyService(cfg, ctx.sessions, source=clients.gecko)
    await smart.recompute()
    events = stream(new_tokens=True, migrations=True) if cfg.trading.scanner.pumpportal_enabled else None
    return Bot(
        config=cfg, sessions=ctx.sessions,
        scanner=Scanner(cfg, ctx.sessions, pairs=clients.dex, pools=clients.gecko, quotes=clients.jup,
                        prices=clients.cg),
        security=SecurityService(cfg, ctx.sessions, rpc=clients.rpc, rugcheck=clients.rc, goplus=clients.gp),
        scoring=ScoringService(cfg, ctx.sessions, pairs=clients.dex, wallet_score=smart.token_value),
        engine=TradingEngine(cfg, ctx.sessions, executor=executor, rates=rates, pairs=clients.dex),
        strategies=strategies, pump_events=events, smart=smart,
        analyzer=TradeAnalyzer(cfg, ctx.sessions), learning=LearningService(cfg, ctx.sessions),
    )


async def status_text(bot: Bot) -> str:
    try:
        _, usdc = await bot.engine.rates.get()
    except Exception as e:  # noqa: BLE001 – wird dem Nutzer angezeigt
        return f"EUR-Kurs nicht verfügbar: {e}"
    async with bot.sessions() as s:
        st = await state.get_state(s)
        cash, value, equity = await bot.engine.portfolio.equity(s, usdc)
        pos = await bot.engine.portfolio.open_positions(s)
    mode = "NOTFALL-STOPP" if st.kill_switch else ("pausiert" if not st.trading_enabled else
                                                   "Käufe blockiert" if st.buys_blocked else "aktiv")
    lines = [f"Status: {mode} ({st.mode})", f"Kapital: {equity:.2f} € (frei {cash:.2f} €, Positionen {value:.2f} €)",
             f"Regime: {bot.engine.regime}", f"Offene Positionen: {len(pos)}"]
    lines += [f"• {p.symbol or p.mint[:6]}: Einstand {p.cost_remaining_eur:.2f} €, {p.strategy}" for p in pos]
    return "\n".join(lines)


def telegram_for(ctx: AppContext, bot: Bot) -> TelegramNotifier | None:
    n = ctx.config.trading.notify
    if not n.telegram_enabled or n.telegram_chat_id is None:
        return None
    token = load_token(ctx.data_dir)
    if not token:
        log.warning("telegram_token_missing")
        return None
    control = Control(bot)

    async def on_command(cmd: str) -> str:
        if cmd in ("/status", "/positionen"):
            return await status_text(bot)
        if cmd in COMMANDS:
            try:
                await control.act(COMMANDS[cmd], "telegram")
            except PermissionError as e:
                return str(e)
            return "OK: " + cmd
        return "Unbekannter Befehl. /hilfe"

    async def on_approval(req_id: int, approve: bool) -> str:
        try:
            r = await control.decide_approval(req_id, approve, "telegram")
        except ValueError as e:
            return str(e)
        return f"Anfrage {r['id']}: {r['status']}"

    tg = Telegram(token, n.telegram_chat_id, min_interval_sec=n.telegram_min_interval_sec)
    return TelegramNotifier(tg, bot.bus, on_command=on_command, on_approval=on_approval)


def mobile_for(ctx: AppContext, bot: Bot) -> MobileServer | None:
    """Handy-Server, falls aktiviert. Belegter Port: Meldung, Sitzung läuft ohne Handy-App weiter."""
    cfg = ctx.config.trading.mobile
    if not cfg.enabled:
        return None
    try:
        return MobileServer(bot, MobileAuth(cfg, ctx.sessions, bot.clock))
    except OSError as e:
        log.error("mobile_port_belegt", port=cfg.port, error=str(e))
        bot.bus.publish(Event("incident", f"Handy-App nicht gestartet: Port {cfg.port} belegt"))
        return None


async def run_session(ctx: AppContext, *, on_ready: Callable[[str], None] | None = None,
                      exit_event: asyncio.Event | None = None) -> dict[str, Any]:
    clients = Clients()
    bot = await build_bot(ctx, clients)
    done = exit_event or asyncio.Event()

    async def on_exit() -> None:
        done.set()

    mobile_server = mobile_for(ctx, bot)
    server = DashboardServer(bot, on_exit=on_exit, mobile=mobile_server.auth if mobile_server else None)
    notifier = telegram_for(ctx, bot)
    rec = await bot.start()
    tasks = [asyncio.create_task(bot.run(), name="bot"), asyncio.create_task(server.serve(), name="dashboard")]
    if mobile_server is not None:
        tasks.append(asyncio.create_task(mobile_server.serve(), name="mobile"))
    if notifier is not None:
        tasks.append(asyncio.create_task(notifier.run(), name="telegram"))
    if on_ready is not None:
        on_ready(server.url)
    try:
        await done.wait()
    finally:
        bot.stop()
        server.stop()
        if mobile_server is not None:
            mobile_server.stop()
        for t in tasks:
            if t.get_name() not in ("dashboard", "mobile"):
                t.cancel()
        for t in tasks:
            with contextlib.suppress(asyncio.CancelledError, Exception):
                await asyncio.wait_for(t, timeout=10)
        if notifier is not None:
            await notifier.tg.aclose()
        await clients.aclose()
    return {"recovery": rec}


def run_desktop(ctx_factory: Callable[[], Any]) -> int:
    """Desktop-Fenster (pywebview, Edge WebView2 unter Windows). Bot läuft in einem Hintergrund-Thread."""
    try:
        import webview  # type: ignore[import-not-found]
    except ImportError:
        print("pywebview ist nicht installiert: pip install \"memebot[desktop]\" – oder 'run --headless' nutzen.")
        return 2

    ready = threading.Event()
    url: list[str] = []
    allow_close = threading.Event()
    loop_holder: dict[str, Any] = {}
    window: Any = None

    def on_ready(u: str) -> None:
        url.append(u)
        ready.set()

    def bot_thread() -> None:
        async def main() -> None:
            ctx = await ctx_factory()
            ev = asyncio.Event()
            loop_holder["loop"], loop_holder["event"] = asyncio.get_running_loop(), ev
            try:
                await run_session(ctx, on_ready=on_ready, exit_event=ev)
            finally:
                await ctx.engine.dispose()
                allow_close.set()
                ready.set()
                if window is not None:
                    with contextlib.suppress(Exception):
                        window.destroy()
        asyncio.run(main())

    t = threading.Thread(target=bot_thread, name="memebot", daemon=False)
    t.start()
    ready.wait(timeout=120)
    if not url:
        print("Start fehlgeschlagen – siehe Log im Datenordner.")
        t.join(timeout=30)
        return 1

    def on_closing() -> bool:
        if allow_close.is_set():
            return True
        window.evaluate_js("window.showShutdownDialog && window.showShutdownDialog()")
        return False          # Schließen abbrechen, bis der Nutzer im Dialog entschieden hat

    window = webview.create_window("Memecoin-Bot (Paper)", url[0], width=1400, height=900, min_size=(900, 600))
    window.events.closing += on_closing
    webview.start(private_mode=True)
    if not allow_close.is_set() and "loop" in loop_holder:
        # Fenster ohne Dialog beendet (z. B. Windows-Abmeldung): Sitzung beenden. Offene Positionen bleiben
        # ungeschützt; beim nächsten Start übernimmt die Überwachung sie wieder (Recovery).
        loop_holder["loop"].call_soon_threadsafe(loop_holder["event"].set)
    t.join(timeout=60)
    return 0
