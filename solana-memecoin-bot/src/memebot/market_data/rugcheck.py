"""RugCheck.xyz – öffentliche Zusammenfassung (ohne Key). Eine von mehreren Sicherheitsquellen.

Verifiziert am 10.12.2026: ``GET /v1/tokens/{mint}/report/summary`` liefert ``score``,
``score_normalised``, ``risks``, ``lpLockedPct``, ``tokenProgram``. Für unbekannte Mints: HTTP 400.
Beobachtung: Ein wenige Minuten alter pump.fun-Token erhielt Score 1 ohne Risiken – eine
niedrige RugCheck-Bewertung allein ist daher KEIN Sicherheitsnachweis.
"""

from __future__ import annotations

from typing import Any

import httpx

from memebot.market_data._parse import to_float, to_int
from memebot.market_data.http import ApiClient, ApiError, RateLimiter
from memebot.market_data.models import RugcheckSummary

BASE_URL = "https://api.rugcheck.xyz/v1"


class RugCheck:
    def __init__(self, transport: httpx.AsyncBaseTransport | None = None) -> None:
        self.api = ApiClient(
            "rugcheck", BASE_URL, limits={"default": RateLimiter(1.0, 2)}, transport=transport
        )

    async def aclose(self) -> None:
        await self.api.aclose()

    async def summary(self, mint: str) -> RugcheckSummary | None:
        """``None`` = RugCheck kann keinen Bericht erzeugen (gilt als „unbekannt“, nicht „sicher“)."""
        try:
            _, data = await self.api.request_json("GET", f"/tokens/{mint}/report/summary")
        except ApiError as e:
            if e.status in (400, 404):
                return None
            raise
        return parse_summary(mint, data)


def parse_summary(mint: str, d: dict[str, Any]) -> RugcheckSummary:
    return RugcheckSummary(
        mint=mint,
        score=to_int(d.get("score")),
        score_normalised=to_int(d.get("score_normalised")),
        risks=tuple((str(r.get("level", "?")), str(r.get("name", "?"))) for r in d.get("risks") or []),
        lp_locked_pct=to_float(d.get("lpLockedPct")),
        token_program=d.get("tokenProgram"),
    )
