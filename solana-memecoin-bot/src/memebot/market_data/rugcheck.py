"""RugCheck.xyz – öffentliche Berichte (ohne Key). Eine von mehreren Sicherheitsquellen.

Verifiziert am 11.12.2026: ``GET /v1/tokens/{mint}/report`` liefert u. a. ``topHolders`` (mit
``owner``, ``pct``, ``insider``), ``knownAccounts`` (Pools/Locker/Creator), ``totalHolders``,
``risks``, ``token_extensions``, ``transferFee``, ``markets`` (LP-Sperre), ``rugged``,
``graphInsidersDetected``. Der öffentliche Solana-RPC lehnt ``getTokenLargestAccounts`` mit
HTTP 429 ab – die Holder-Verteilung kommt daher aus diesem Bericht.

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
from memebot.market_data.models import Holder, RugcheckReport, RugcheckSummary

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

    async def report(self, mint: str) -> RugcheckReport | None:
        try:
            _, data = await self.api.request_json("GET", f"/tokens/{mint}/report")
        except ApiError as e:
            if e.status in (400, 404):
                return None
            raise
        return parse_report(mint, data) if isinstance(data, dict) else None


def parse_summary(mint: str, d: dict[str, Any]) -> RugcheckSummary:
    return RugcheckSummary(
        mint=mint,
        score=to_int(d.get("score")),
        score_normalised=to_int(d.get("score_normalised")),
        risks=tuple((str(r.get("level", "?")), str(r.get("name", "?"))) for r in d.get("risks") or []),
        lp_locked_pct=to_float(d.get("lpLockedPct")),
        token_program=d.get("tokenProgram"),
    )


def parse_report(mint: str, d: dict[str, Any]) -> RugcheckReport:
    token = d.get("token") or {}
    meta = d.get("tokenMeta") or {}
    fee = d.get("transferFee") or {}
    known = {k: str((v or {}).get("type", "?")) for k, v in (d.get("knownAccounts") or {}).items()}
    holders = tuple(
        Holder(
            token_account=str(h.get("address", "")), owner=h.get("owner"),
            pct=to_float(h.get("pct")) or 0.0, insider=bool(h.get("insider")),
        )
        for h in d.get("topHolders") or []
    )
    markets = tuple(
        (
            str(m.get("marketType", "?")), str(m.get("pubkey", "")),
            to_float((m.get("lp") or {}).get("lpLockedPct")),
        )
        for m in d.get("markets") or []
    )
    mutable = meta.get("mutable")
    return RugcheckReport(
        mint=mint,
        score_normalised=to_int(d.get("score_normalised")),
        rugged=d.get("rugged") if isinstance(d.get("rugged"), bool) else None,
        mint_authority=token.get("mintAuthority") or d.get("mintAuthority"),
        freeze_authority=token.get("freezeAuthority") or d.get("freezeAuthority"),
        total_holders=to_int(d.get("totalHolders")),
        top_holders=holders,
        known_accounts=known,
        risks=tuple((str(r.get("level", "?")), str(r.get("name", "?"))) for r in d.get("risks") or []),
        extensions=d.get("token_extensions") if isinstance(d.get("token_extensions"), dict) else None,
        transfer_fee_pct=to_float(fee.get("pct")),
        creator_balance_raw=to_int(d.get("creatorBalance")),
        supply_raw=to_int(token.get("supply")),
        insiders_detected=to_int(d.get("graphInsidersDetected")),
        metadata_mutable=mutable if isinstance(mutable, bool) else None,
        markets=markets,
        total_market_liquidity_usd=to_float(d.get("totalMarketLiquidity")),
    )
