"""``python -m memebot scan --minutes N``: Scanner für eine begrenzte Zeit mit echten Daten laufen lassen.

Es werden ausschließlich öffentliche Marktdaten gelesen und Jupiter-Quotes abgefragt. Es wird
keine Wallet geladen und keine Transaktion erzeugt.
"""

from __future__ import annotations

import os
from datetime import timedelta
from typing import Any

from sqlalchemy import func, select

from memebot.app import AppContext
from memebot.database.models import MarketSnapshot, RecorderCycle, Token
from memebot.market_data.coingecko import CoinGecko
from memebot.market_data.dexscreener import DexScreener
from memebot.market_data.geckoterminal import GeckoTerminal
from memebot.market_data.jupiter import Jupiter
from memebot.market_data.pumpportal import stream
from memebot.scanner.service import Scanner


async def run_scan(ctx: AppContext, minutes: float) -> dict[str, Any]:
    dex, gecko = DexScreener(), GeckoTerminal()
    jup, cg = Jupiter(api_key=os.environ.get("MEMEBOT_JUPITER_API_KEY")), CoinGecko()
    scanner = Scanner(ctx.config, ctx.sessions, pairs=dex, pools=gecko, quotes=jup, prices=cg)
    cfg = ctx.config.trading.scanner
    events = stream(new_tokens=True, migrations=True) if cfg.pumpportal_enabled else None
    try:
        await scanner.run(timedelta(minutes=minutes), pump_events=events)
    finally:
        for c in (dex, gecko, jup, cg):
            await c.aclose()
    return await summary(ctx)


async def summary(ctx: AppContext) -> dict[str, Any]:
    async with ctx.sessions() as s:
        by_status = dict((await s.execute(select(Token.status, func.count()).group_by(Token.status))).all())
        snaps = (await s.execute(select(func.count()).select_from(MarketSnapshot))).scalar_one()
        cyc = (await s.execute(select(
            func.count(), func.coalesce(func.sum(RecorderCycle.errors), 0),
            func.coalesce(func.avg(RecorderCycle.duration_ms), 0),
        ))).one()
        cands = (await s.execute(
            select(Token.mint, Token.symbol, Token.roundtrip_loss_pct).where(Token.status == "candidate")
        )).all()
    return {
        "tokens_by_status": by_status,
        "snapshots": snaps,
        "recorder_cycles": cyc[0],
        "recorder_errors": int(cyc[1]),
        "avg_cycle_ms": round(float(cyc[2])),
        "candidates": [{"mint": m, "symbol": sym, "roundtrip_loss_pct": rt} for m, sym, rt in cands],
    }
