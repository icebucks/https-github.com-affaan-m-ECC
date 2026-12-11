"""Kommandozeile.

- ``python -m memebot check`` prüft Konfiguration, Datenbank und Zustand.
- ``python -m memebot scan --minutes N`` lässt den Marktscanner N Minuten mit echten Daten laufen
  (nur lesend, keine Transaktionen).
- ``python -m memebot security <MINT>`` prüft ein Token (Rug-Risk-Score, Klassifizierung).
- ``python -m memebot score`` bewertet alle beobachteten Tokens und misst das Marktregime.
- ``python -m memebot run`` startet die Sitzung: Desktop-Fenster mit Dashboard (pywebview). Mit ``--headless``
  ohne Fenster – die Dashboard-Adresse wird ausgegeben. Der Bot läuft, bis die Sitzung beendet wird.
- ``python -m memebot backtest [--out DIR] [--seed N]`` testet die Strategien auf der eigenen Aufzeichnung
  (Walk-Forward, Profitabilitäts-Gate) und schreibt einen Bericht.
- ``python -m memebot live-check <MINT> [--usdc N]`` Probelauf der Live-Kette mit deiner Wallet:
  Jupiter-Order → Signer (Allowlist, Mainnet-Simulation, Grenzen) → Signatur. Es wird NICHT gesendet.

"""

from __future__ import annotations

import argparse
import asyncio
import json
import sys

from memebot.app import bootstrap, health
from memebot.config import ConfigError


async def _check() -> int:
    try:
        ctx = await bootstrap()
    except ConfigError as e:
        print(f"KONFIGURATIONSFEHLER – Bot startet nicht.\n{e}", file=sys.stderr)
        return 2
    report = await health(ctx)
    await ctx.engine.dispose()
    print(json.dumps({
        "ok": report.ok,
        "checks": report.checks,
        "mode": ctx.state.mode,
        "kill_switch": ctx.state.kill_switch,
        "live_unlock_required": ctx.state.live_unlock_required,
        "data_dir": str(ctx.data_dir),
    }, indent=2, ensure_ascii=False))
    return 0 if report.ok else 1


async def _scan(minutes: float) -> int:
    from memebot.scanner.cli import run_scan

    try:
        ctx = await bootstrap()
    except ConfigError as e:
        print(f"KONFIGURATIONSFEHLER – Bot startet nicht.\n{e}", file=sys.stderr)
        return 2
    try:
        result = await run_scan(ctx, minutes)
    finally:
        await ctx.engine.dispose()
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


async def _security(mint: str) -> int:
    from memebot.market_data.goplus import GoPlus
    from memebot.market_data.rugcheck import RugCheck
    from memebot.market_data.solana_rpc import SolanaRpc
    from memebot.security.service import SecurityService

    try:
        ctx = await bootstrap()
    except ConfigError as e:
        print(f"KONFIGURATIONSFEHLER – Bot startet nicht.\n{e}", file=sys.stderr)
        return 2
    rpc, rc, gp = SolanaRpc(), RugCheck(), GoPlus()
    try:
        report = await SecurityService(ctx.config, ctx.sessions, rpc=rpc, rugcheck=rc, goplus=gp).check(mint)
    finally:
        for c in (rpc, rc, gp):
            await c.aclose()
        await ctx.engine.dispose()
    print(json.dumps(report.to_json(), indent=2, ensure_ascii=False))
    return 0


async def _score() -> int:
    from memebot.market_data.dexscreener import DexScreener
    from memebot.scoring.service import ScoringService

    try:
        ctx = await bootstrap()
    except ConfigError as e:
        print(f"KONFIGURATIONSFEHLER – Bot startet nicht.\n{e}", file=sys.stderr)
        return 2
    dex = DexScreener()
    try:
        svc = ScoringService(ctx.config, ctx.sessions, pairs=dex)
        scored = await svc.score_all()
        regime = await svc.update_regime(scored)
    finally:
        await dex.aclose()
        await ctx.engine.dispose()
    top = sorted(scored, key=lambda s: s.result.score, reverse=True)[:10]
    print(json.dumps({
        "regime": regime, "regime_reasons": svc.last_reading.reasons if svc.last_reading else [],
        "tokens_scored": len(scored),
        "top": [{"mint": s.mint, "status": s.status, **s.result.to_json()} for s in top],
    }, indent=2, ensure_ascii=False))
    return 0


async def _backtest(out: str | None, seed: int) -> int:
    from pathlib import Path

    from memebot.backtest.cli import run_backtest

    try:
        ctx = await bootstrap()
    except ConfigError as e:
        print(f"KONFIGURATIONSFEHLER – Bot startet nicht.\n{e}", file=sys.stderr)
        return 2
    try:
        result = await run_backtest(ctx, Path(out) if out else ctx.data_dir / "backtests", seed=seed)
    finally:
        await ctx.engine.dispose()
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


async def _run_headless() -> int:
    import signal

    from memebot.runtime.session import run_session

    try:
        ctx = await bootstrap()
    except ConfigError as e:
        print(f"KONFIGURATIONSFEHLER – Bot startet nicht.\n{e}", file=sys.stderr)
        return 2
    done = asyncio.Event()
    presses = 0

    def on_sigint() -> None:
        nonlocal presses
        presses += 1
        if presses == 1:
            print("\nBeenden bitte im Dashboard („App beenden“ unter Steuerung bzw. Fenster schließen), damit du "
                  "über offene Positionen entscheiden kannst. Nochmals Strg+C beendet sofort (Positionen bleiben "
                  "ungeschützt offen).", flush=True)
        else:
            done.set()

    loop = asyncio.get_running_loop()
    try:
        loop.add_signal_handler(signal.SIGINT, on_sigint)
    except NotImplementedError:   # Windows: Strg+C beendet sofort (KeyboardInterrupt)
        pass
    try:
        await run_session(ctx, on_ready=lambda url: print(f"Dashboard: {url}", flush=True), exit_event=done)
    except PermissionError as e:
        print(str(e), file=sys.stderr)
        return 2
    finally:
        await ctx.engine.dispose()
    return 0


async def _live_check(mint: str, usdc: float) -> int:
    import getpass

    from memebot.config import hard_limits as hl
    from memebot.market_data.jupiter import Jupiter, OrderRejected
    from memebot.signer.client import SignerClient, SignerUnavailable
    from memebot.signer.policy import SwapIntent

    ctx = await bootstrap()
    secrets = ctx.data_dir / "secrets"
    keystore_path = secrets / "wallet.json"
    await ctx.engine.dispose()
    if not keystore_path.exists():
        print(f"Kein Keystore unter {keystore_path}. Anlegen mit:\n"
              f"  python -m memebot.signer create-keystore --keystore \"{keystore_path}\"", file=sys.stderr)
        return 2
    amount = int(usdc * 1_000_000)
    if not 0 < amount <= hl.SIGNER_MAX_USDC_RAW_PER_TX:
        print("--usdc außerhalb der Signer-Grenze", file=sys.stderr)
        return 2
    try:
        signer = await SignerClient.start(keystore_path, secrets / "signer_rates.json",
                                          getpass.getpass("Keystore-Passphrase: "))
    except SignerUnavailable as e:
        print(f"Signer startet nicht: {e}", file=sys.stderr)
        return 2
    jup = Jupiter()
    try:
        try:
            order = await jup.order_tx(hl.USDC_MINT, mint, amount, signer.pubkey)
        except OrderRejected as e:
            print(f"Jupiter liefert keine Transaktion: {e} – Wallet {signer.pubkey} (nichts signiert, nichts gesendet)")
            return 1
        if order is None:
            print("Keine Route für diesen Token.")
            return 1
        res = await signer.sign_swap(order.transaction, SwapIntent("buy", mint, amount, order.min_out))
    finally:
        await jup.aclose()
        await signer.close()
    print(json.dumps({"wallet": signer.pubkey, "router": order.router, "signiert": res.ok,
                      "gruende": list(res.violations), "simulation": res.summary, "gesendet": False},
                     indent=2, ensure_ascii=False))
    return 0 if res.ok else 1


def _run_desktop() -> int:
    from memebot.runtime.session import run_desktop

    return run_desktop(bootstrap)


def main() -> None:
    parser = argparse.ArgumentParser(prog="memebot")
    parser.add_argument("command", choices=["check", "run", "scan", "security", "score", "backtest",
                                                  "live-check"])
    parser.add_argument("mint", nargs="?", help="Token-Adresse (für security)")
    parser.add_argument("--minutes", type=float, default=10.0, help="Laufzeit für scan (Minuten)")
    parser.add_argument("--headless", action="store_true", help="run ohne Fenster (Dashboard im Browser)")
    parser.add_argument("--out", help="Zielordner für den Backtest-Bericht")
    parser.add_argument("--seed", type=int, default=7, help="Zufalls-Seed (Backtest, reproduzierbar)")
    parser.add_argument("--usdc", type=float, default=1.0, help="Betrag für live-check (USDC)")
    args = parser.parse_args()
    if args.command == "check":
        sys.exit(asyncio.run(_check()))
    if args.command == "scan":
        if not 0 < args.minutes <= 24 * 60:
            parser.error("--minutes muss zwischen 0 und 1440 liegen")
        sys.exit(asyncio.run(_scan(args.minutes)))
    if args.command == "score":
        sys.exit(asyncio.run(_score()))
    if args.command == "run":
        if args.headless:
            try:
                sys.exit(asyncio.run(_run_headless()))
            except KeyboardInterrupt:
                sys.exit(130)
        sys.exit(_run_desktop())
    if args.command == "backtest":
        sys.exit(asyncio.run(_backtest(args.out, args.seed)))
    if args.command == "live-check":
        if not args.mint:
            parser.error("live-check braucht eine Token-Adresse")
        sys.exit(asyncio.run(_live_check(args.mint, args.usdc)))
    if args.command == "security":
        if not args.mint:
            parser.error("security braucht eine Token-Adresse")
        sys.exit(asyncio.run(_security(args.mint)))


if __name__ == "__main__":
    main()
