"""GoPlus Solana Token Security (Beta, ohne Key). Eine von mehreren Sicherheitsquellen.

Verifiziert am 10.12.2026: ``GET /api/v1/solana/token_security?contract_addresses=<mint>``;
``code`` 1 = ok; ``code`` 7012 = keine fungible SPL-Adresse.
Statusfelder sind Objekte mit ``status`` "0"/"1". ``default_account_state`` ist der Token-2022-
Zustand neuer Konten: "1" = initialisiert (normal), "2" = eingefroren (Honeypot-Risiko).
"""

from __future__ import annotations

from typing import Any

import httpx

from memebot.market_data.http import ApiClient, ApiError, RateLimiter
from memebot.market_data.models import GoPlusFlags

BASE_URL = "https://api.gopluslabs.io/api/v1"


class GoPlus:
    def __init__(self, transport: httpx.AsyncBaseTransport | None = None) -> None:
        self.api = ApiClient("goplus", BASE_URL, limits={"default": RateLimiter(0.5, 2)}, transport=transport)

    async def aclose(self) -> None:
        await self.api.aclose()

    async def token_security(self, mint: str) -> GoPlusFlags | None:
        _, data = await self.api.request_json(
            "GET", "/solana/token_security", params={"contract_addresses": mint}
        )
        code = data.get("code")
        if code == 7012:
            return None
        if code != 1:
            raise ApiError("goplus", f"code {code}: {data.get('message')}")
        result = data.get("result") or {}
        entry = result.get(mint)
        return parse_flags(mint, entry) if isinstance(entry, dict) else None


def _status(v: Any) -> bool | None:
    if isinstance(v, dict):
        v = v.get("status")
    if v in ("1", 1):
        return True
    if v in ("0", 0):
        return False
    return None


def _present(v: Any) -> bool | None:
    if v is None:
        return None
    if isinstance(v, (list, dict)):
        return len(v) > 0
    return None


def parse_flags(mint: str, e: dict[str, Any]) -> GoPlusFlags:
    das = e.get("default_account_state")
    return GoPlusFlags(
        mint=mint,
        mintable=_status(e.get("mintable")),
        freezable=_status(e.get("freezable")),
        closable=_status(e.get("closable")),
        balance_mutable=_status(e.get("balance_mutable_authority")),
        metadata_mutable=_status(e.get("metadata_mutable")),
        non_transferable=_status(e.get("non_transferable")),
        transfer_fee_present=_present(e.get("transfer_fee")),
        transfer_fee_upgradable=_status(e.get("transfer_fee_upgradable")),
        transfer_hook_present=_present(e.get("transfer_hook")),
        transfer_hook_upgradable=_status(e.get("transfer_hook_upgradable")),
        default_account_state_frozen=None if das is None else str(das) == "2",
        default_account_state_upgradable=_status(e.get("default_account_state_upgradable")),
        trusted_token=_status(e.get("trusted_token")),
    )
