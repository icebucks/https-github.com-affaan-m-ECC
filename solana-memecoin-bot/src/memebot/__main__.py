"""Kommandozeile.

- ``python -m memebot check`` prüft Konfiguration, Datenbank und Zustand.
- ``python -m memebot scan --minutes N`` lässt den Marktscanner N Minuten mit echten Daten laufen
  (nur lesend, keine Transaktionen).
- ``python -m memebot security <MINT>`` prüft ein Token (Rug-Risk-Score, Klassifizierung).
- ``python -m memebot score`` bewertet alle beobachteten Tokens und misst das Marktregime.
- ``python -m memebot backtest [--out DIR] [--seed N]`` testet die Strategien auf der eigenen Aufzeichnung
  (Walk-Forward, Profitabilitäts-Gate) und schreibt einen Bericht.

Die Desktop-Oberfläche folgt in Meilenstein M8.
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


def main() -> None:
    parser = argparse.ArgumentParser(prog="memebot")
    parser.add_argument("command", choices=["check", "scan", "security", "score", "backtest"])
    parser.add_argument("mint", nargs="?", help="Token-Adresse (für security)")
    parser.add_argument("--minutes", type=float, default=10.0, help="Laufzeit für scan (Minuten)")
    parser.add_argument("--out", help="Zielordner für den Backtest-Bericht")
    parser.add_argument("--seed", type=int, default=7, help="Zufalls-Seed (Backtest, reproduzierbar)")
    args = parser.parse_args()
    if args.command == "check":
        sys.exit(asyncio.run(_check()))
    if args.command == "scan":
        if not 0 < args.minutes <= 24 * 60:
            parser.error("--minutes muss zwischen 0 und 1440 liegen")
        sys.exit(asyncio.run(_scan(args.minutes)))
    if args.command == "score":
        sys.exit(asyncio.run(_score()))
    if args.command == "backtest":
        sys.exit(asyncio.run(_backtest(args.out, args.seed)))
    if args.command == "security":
        if not args.mint:
            parser.error("security braucht eine Token-Adresse")
        sys.exit(asyncio.run(_security(args.mint)))


if __name__ == "__main__":
    main()
