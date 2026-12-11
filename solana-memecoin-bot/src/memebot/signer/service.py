"""Signer-Dienst: prüfen → simulieren → Grenzen → signieren. Sendet nie.

Ablauf für jede Signatur:
1. Absicht prüfen (Beträge, Kaufgrenze in USDC).
2. Statische Prüfung (ein Signer, eigener Gebührenzahler, nur erlaubte Programme, Fee-Grenzen).
3. Eigene Simulation gegen Mainnet (``simulateTransaction`` ohne Signaturprüfung). Daraus werden die
   Lookup-Tabellen aufgelöst und die Salden der eigenen Wallet geprüft.
4. Account-Regeln (System/Token/ATA) auf den aufgelösten Accounts.
5. Ratenbegrenzung (dauerhaft in einer Datei, überlebt Neustarts).
6. Erst dann: Signatur.
"""

from __future__ import annotations

import base64
import binascii
import json
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Protocol

import httpx
import structlog
from solders.keypair import Keypair
from solders.pubkey import Pubkey
from solders.transaction import VersionedTransaction

from memebot.config import hard_limits as hl
from memebot.signer import policy as pol

log = structlog.get_logger(__name__)

DEFAULT_RPC = "https://api.mainnet-beta.solana.com"


class Simulator(Protocol):
    async def simulate(self, tx_b64: str, accounts: list[str]) -> dict[str, Any]: ...


class RpcSimulator:
    """Minimaler RPC-Client: kennt ausschließlich ``simulateTransaction``."""

    METHOD = "simulateTransaction"

    def __init__(self, url: str = DEFAULT_RPC, transport: httpx.AsyncBaseTransport | None = None) -> None:
        self._client = httpx.AsyncClient(timeout=20, transport=transport)
        self.url = url

    async def aclose(self) -> None:
        await self._client.aclose()

    async def simulate(self, tx_b64: str, accounts: list[str]) -> dict[str, Any]:
        cfg = {"encoding": "base64", "sigVerify": False, "replaceRecentBlockhash": True, "commitment": "processed",
               "accounts": {"encoding": "base64", "addresses": accounts}}
        body = {"jsonrpc": "2.0", "id": 1, "method": self.METHOD, "params": [tx_b64, cfg]}
        last = ""
        for attempt in range(4):
            resp = await self._client.post(self.url, json=body)
            data = resp.json() if resp.headers.get("content-type", "").startswith("application/json") else {}
            if isinstance(data, dict) and isinstance(data.get("result"), dict):
                value = data["result"].get("value")
                if isinstance(value, dict):
                    return value
            last = str((data or {}).get("error") or f"HTTP {resp.status_code}")[:200]
            if resp.status_code != 429 and "429" not in last:
                break
            await _sleep(1.5 * (attempt + 1))
        raise SignerError(f"Simulation nicht möglich: {last}")


async def _sleep(sec: float) -> None:
    import asyncio

    await asyncio.sleep(sec)


class SignerError(Exception):
    pass


class RateBook:
    """Zeitstempel der letzten Signaturen (24 h), dauerhaft gespeichert."""

    def __init__(self, path: Path | None, clock: Callable[[], float] = time.time) -> None:
        self.path, self.clock = path, clock
        self.stamps: list[float] = []
        if path and path.exists():
            try:
                self.stamps = [float(x) for x in json.loads(path.read_text(encoding="utf-8"))]
            except (OSError, ValueError, TypeError):
                raise SignerError("Signatur-Protokoll unlesbar – Signer startet nicht") from None

    def violations(self) -> list[str]:
        now = self.clock()
        self.stamps = [t for t in self.stamps if now - t < 86_400]
        hour = sum(1 for t in self.stamps if now - t < 3_600)
        v = []
        if hour >= hl.SIGNER_MAX_TX_PER_HOUR:
            v.append(f"Grenze {hl.SIGNER_MAX_TX_PER_HOUR} Signaturen/Stunde erreicht")
        if len(self.stamps) >= hl.SIGNER_MAX_TX_PER_DAY:
            v.append(f"Grenze {hl.SIGNER_MAX_TX_PER_DAY} Signaturen/Tag erreicht")
        return v

    def record(self) -> None:
        self.stamps.append(self.clock())
        if self.path:
            tmp = self.path.with_suffix(".tmp")
            tmp.write_text(json.dumps(self.stamps), encoding="utf-8")
            tmp.replace(self.path)


@dataclass(frozen=True)
class CheckResult:
    ok: bool
    violations: tuple[str, ...]
    summary: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class SignResult:
    ok: bool
    violations: tuple[str, ...]
    signed_tx_b64: str | None = None
    signature: str | None = None
    summary: dict[str, Any] = field(default_factory=dict)


def decode_tx(tx_b64: str) -> VersionedTransaction:
    try:
        return VersionedTransaction.from_bytes(base64.b64decode(tx_b64, validate=True))
    except (binascii.Error, ValueError) as e:
        raise SignerError(f"Transaktion nicht dekodierbar: {type(e).__name__}") from None


async def check_transaction(tx_b64: str, intent: pol.SwapIntent, owner: Pubkey, sim: Simulator) -> CheckResult:
    """Alle Prüfungen ohne Signatur. Auch für Tests gegen Mainnet mit fremder, öffentlicher Wallet nutzbar."""
    v = pol.check_intent(intent)
    try:
        tx = decode_tx(tx_b64)
    except SignerError as e:
        return CheckResult(False, (*v, str(e)))
    v += pol.static_check(tx, owner)
    if v:
        return CheckResult(False, tuple(v))
    value = await sim.simulate(tx_b64, [str(owner)])
    keys = pol.resolve_keys(tx, value.get("loadedAddresses"))
    if keys is None:
        return CheckResult(False, ("Lookup-Tabellen nicht auflösbar – Prüfung nicht möglich",))
    v += pol.account_check(tx, owner, keys)
    sv, summary = pol.simulation_check(value, owner, intent, keys)
    v += sv
    return CheckResult(not v, tuple(v), summary.to_json() if summary else {})


class Signer:
    """Hält den Schlüssel. Einzige signierende Operation: ``sign_swap``."""

    __slots__ = ("__kp", "_rates", "_sim", "pubkey")

    def __init__(self, keypair: Keypair, simulator: Simulator, rates: RateBook) -> None:
        self.__kp = keypair
        self.pubkey: Pubkey = keypair.pubkey()
        self._sim, self._rates = simulator, rates

    def __repr__(self) -> str:
        return f"Signer(pubkey={self.pubkey})"

    __str__ = __repr__

    def __reduce__(self) -> Any:            # nie serialisieren/kopieren (pickle)
        raise TypeError("Signer ist nicht serialisierbar")

    async def sign_swap(self, tx_b64: str, intent: pol.SwapIntent) -> SignResult:
        res = await check_transaction(tx_b64, intent, self.pubkey, self._sim)
        if not res.ok:
            log.warning("signatur_abgelehnt", intent=intent.to_json(), gruende=list(res.violations))
            return SignResult(False, res.violations, summary=res.summary)
        rv = self._rates.violations()
        if rv:
            log.warning("signatur_abgelehnt", intent=intent.to_json(), gruende=rv)
            return SignResult(False, tuple(rv), summary=res.summary)
        tx = decode_tx(tx_b64)
        signed = VersionedTransaction(tx.message, [self.__kp])
        self._rates.record()
        sig = str(signed.signatures[0])
        log.info("signiert", intent=intent.to_json(), signature=sig, summary=res.summary)
        return SignResult(True, (), base64.b64encode(bytes(signed)).decode("ascii"), sig, res.summary)
