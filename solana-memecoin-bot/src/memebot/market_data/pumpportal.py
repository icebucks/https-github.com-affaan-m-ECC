"""PumpPortal Data-WebSocket (kostenlos): neue pump.fun-Tokens, Migrationen, Trades.

Verifiziert am 10.12.2026: ``wss://pumpportal.fun/api/data``; nach ``subscribeNewToken`` kommt
eine Bestätigung, danach Ereignisse mit ``txType: "create"``. Hinweis: Nicht alle pump.fun-Mints
enden auf „pump“.
"""

from __future__ import annotations

import asyncio
import json
from collections.abc import AsyncIterator
from dataclasses import dataclass
from typing import Any

import websockets

from memebot.market_data._parse import to_float
from memebot.monitoring.logging import get_logger

URL = "wss://pumpportal.fun/api/data"
log = get_logger("pumpportal")


@dataclass(frozen=True)
class PumpEvent:
    kind: str                      # create | buy | sell | migrate
    mint: str
    symbol: str | None
    trader: str | None
    sol_amount: float | None
    token_amount: float | None
    market_cap_sol: float | None
    v_sol_in_curve: float | None
    v_tokens_in_curve: float | None
    pool: str | None
    signature: str | None
    raw: dict[str, Any]

    @property
    def price_sol(self) -> float | None:
        if self.v_sol_in_curve and self.v_tokens_in_curve:
            return self.v_sol_in_curve / self.v_tokens_in_curve
        return None


def parse_event(m: dict[str, Any]) -> PumpEvent | None:
    mint = m.get("mint")
    kind = m.get("txType")
    if not mint or kind not in ("create", "buy", "sell", "migrate"):
        return None
    return PumpEvent(
        kind=kind,
        mint=mint,
        symbol=m.get("symbol"),
        trader=m.get("traderPublicKey"),
        sol_amount=to_float(m.get("solAmount")),
        token_amount=to_float(m.get("tokenAmount") if kind != "create" else m.get("initialBuy")),
        market_cap_sol=to_float(m.get("marketCapSol")),
        v_sol_in_curve=to_float(m.get("vSolInBondingCurve")),
        v_tokens_in_curve=to_float(m.get("vTokensInBondingCurve")),
        pool=m.get("pool"),
        signature=m.get("signature"),
        raw=m,
    )


async def stream(
    *, new_tokens: bool = True, migrations: bool = False, token_trades: list[str] | None = None,
    url: str = URL, max_backoff: float = 30.0,
) -> AsyncIterator[PumpEvent]:
    """Endloser Ereignisstrom mit automatischem Wiederverbinden (exponentieller Backoff)."""
    backoff = 1.0
    while True:
        try:
            async with websockets.connect(url, open_timeout=15, ping_interval=20) as ws:
                if new_tokens:
                    await ws.send(json.dumps({"method": "subscribeNewToken"}))
                if migrations:
                    await ws.send(json.dumps({"method": "subscribeMigration"}))
                if token_trades:
                    await ws.send(json.dumps({"method": "subscribeTokenTrade", "keys": token_trades}))
                backoff = 1.0
                async for raw in ws:
                    try:
                        msg = json.loads(raw)
                    except ValueError:
                        continue
                    ev = parse_event(msg) if isinstance(msg, dict) else None
                    if ev:
                        yield ev
        except (TimeoutError, OSError, websockets.WebSocketException) as e:
            log.warning("pumpportal_reconnect", error=str(e), backoff_s=backoff)
            await asyncio.sleep(backoff)
            backoff = min(max_backoff, backoff * 2)
