"""Kommandozeile: ``python -m memebot check`` prüft Konfiguration, Datenbank und Zustand.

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


def main() -> None:
    parser = argparse.ArgumentParser(prog="memebot")
    parser.add_argument("command", choices=["check"])
    args = parser.parse_args()
    if args.command == "check":
        sys.exit(asyncio.run(_check()))


if __name__ == "__main__":
    main()
