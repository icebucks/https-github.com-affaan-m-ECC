"""Minimaler Solana-JSON-RPC-Client (nur lesende Methoden).

Standard: öffentlicher Mainnet-RPC (stark limitiert, nur Fallback). Helius wird mit eigenem
Schlüssel ergänzt, sobald der Nutzer ihn hinterlegt hat.
"""

from __future__ import annotations

import itertools
from typing import Any

import httpx

from memebot.market_data.http import ApiClient, ApiError, RateLimiter
from memebot.market_data.models import MintExtension, MintInfo, TokenHolding

PUBLIC_MAINNET = "https://api.mainnet-beta.solana.com"
TOKEN_PROGRAM = "TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA"  # noqa: S105 (Program-ID)
TOKEN_2022_PROGRAM = "TokenzQdBNbLqP5VEhdkAS6EPFLC1PHnBqCXEpPxuEb"  # noqa: S105 (Program-ID)


class RpcError(ApiError):
    pass


class SolanaRpc:
    def __init__(
        self, url: str = PUBLIC_MAINNET, *, rate: float = 3.0, name: str = "solana_rpc",
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        self.api = ApiClient(name, url, limits={"default": RateLimiter(rate, 3)}, transport=transport)
        self._ids = itertools.count(1)

    async def aclose(self) -> None:
        await self.api.aclose()

    async def call(self, method: str, params: list[Any] | None = None) -> Any:
        body = {"jsonrpc": "2.0", "id": next(self._ids), "method": method, "params": params or []}
        _, data = await self.api.request_json("POST", "", json=body)
        if "error" in data:
            err = data["error"]
            raise RpcError(self.api.provider, f"{method}: {err.get('message')} (code {err.get('code')})")
        return data.get("result")

    async def get_slot(self) -> int:
        return int(await self.call("getSlot", [{"commitment": "confirmed"}]))

    async def get_block_height(self) -> int:
        return int(await self.call("getBlockHeight", [{"commitment": "confirmed"}]))

    async def get_balance_lamports(self, address: str) -> int:
        res = await self.call("getBalance", [address, {"commitment": "confirmed"}])
        return int(res["value"])

    async def get_mint_info(self, mint: str) -> MintInfo | None:
        res = await self.call("getAccountInfo", [mint, {"encoding": "jsonParsed", "commitment": "confirmed"}])
        return parse_mint_account(mint, res)

    async def get_token_largest_accounts(self, mint: str) -> list[TokenHolding]:
        res = await self.call("getTokenLargestAccounts", [mint, {"commitment": "confirmed"}])
        return [TokenHolding(a["address"], int(a["amount"])) for a in res.get("value", [])]

    async def get_parsed_accounts(self, addresses: list[str]) -> list[dict[str, Any] | None]:
        out: list[dict[str, Any] | None] = []
        for i in range(0, len(addresses), 100):
            res = await self.call(
                "getMultipleAccounts",
                [addresses[i : i + 100], {"encoding": "jsonParsed", "commitment": "confirmed"}],
            )
            out.extend(res.get("value", []))
        return out

    async def get_signature_statuses(self, signatures: list[str]) -> list[dict[str, Any] | None]:
        res = await self.call("getSignatureStatuses", [signatures, {"searchTransactionHistory": False}])
        return list(res.get("value", []))

    async def get_transaction_meta(self, signature: str) -> dict[str, Any] | None:
        """``meta`` einer bestätigten Transaktion (Salden vorher/nachher) oder ``None``."""
        res = await self.call("getTransaction", [signature, {
            "encoding": "json", "commitment": "confirmed", "maxSupportedTransactionVersion": 0}])
        if not res:
            return None
        meta = res.get("meta")
        return dict(meta) if isinstance(meta, dict) else None

    async def get_token_balances(self, owner: str) -> dict[str, int]:
        """Alle Token-Bestände einer Wallet (Token und Token-2022), Mint -> Rohwert."""
        out: dict[str, int] = {}
        for program in (TOKEN_PROGRAM, TOKEN_2022_PROGRAM):
            res = await self.call("getTokenAccountsByOwner", [
                owner, {"programId": program}, {"encoding": "jsonParsed", "commitment": "confirmed"}])
            for acc in res.get("value", []):
                info = acc["account"]["data"]["parsed"]["info"]
                mint, amount = str(info["mint"]), int(info["tokenAmount"]["amount"])
                out[mint] = out.get(mint, 0) + amount
        return out


def parse_mint_account(mint: str, res: dict[str, Any] | None) -> MintInfo | None:
    value = (res or {}).get("value")
    if not value:
        return None
    owner = value.get("owner")
    parsed = (value.get("data") or {}).get("parsed") if isinstance(value.get("data"), dict) else None
    if not parsed or parsed.get("type") != "mint" or owner not in (TOKEN_PROGRAM, TOKEN_2022_PROGRAM):
        return None
    info = parsed["info"]
    return MintInfo(
        mint=mint,
        program="spl-token-2022" if owner == TOKEN_2022_PROGRAM else "spl-token",
        decimals=int(info["decimals"]),
        supply_raw=int(info["supply"]),
        mint_authority=info.get("mintAuthority"),
        freeze_authority=info.get("freezeAuthority"),
        extensions=tuple(
            MintExtension(e.get("extension", "?"), e.get("state") or {}) for e in info.get("extensions", [])
        ),
    )
