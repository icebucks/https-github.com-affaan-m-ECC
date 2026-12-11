"""Bot-Seite: startet den Signer-Prozess und spricht über stdin/stdout mit ihm.

Der Bot sieht nie den Schlüssel, nur den öffentlichen Schlüssel und signierte Transaktionen.
"""

from __future__ import annotations

import asyncio
import contextlib
import json
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from memebot.signer.policy import SwapIntent

TIMEOUT_SEC = 60


class SignerUnavailable(Exception):
    pass


@dataclass(frozen=True)
class Signed:
    ok: bool
    violations: tuple[str, ...]
    signed_tx: str | None
    signature: str | None
    summary: dict[str, Any]


class SignerClient:
    def __init__(self, proc: asyncio.subprocess.Process, pubkey: str) -> None:
        self._proc, self.pubkey = proc, pubkey
        self._ids = 0
        self._lock = asyncio.Lock()

    @classmethod
    async def start(cls, keystore: Path, state: Path, passphrase: str, rpc_url: str | None = None) -> SignerClient:
        args = [sys.executable, "-m", "memebot.signer", "serve", "--keystore", str(keystore), "--state", str(state)]
        if rpc_url:
            args += ["--rpc", rpc_url]
        state.parent.mkdir(parents=True, exist_ok=True)
        with open(state.parent / "signer.log", "ab") as log_file:      # noqa: ASYNC230 – einmalig beim Start
            proc = await asyncio.create_subprocess_exec(
                *args, stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE, stderr=log_file)
        assert proc.stdin is not None and proc.stdout is not None
        proc.stdin.write((json.dumps({"passphrase": passphrase}) + "\n").encode())
        await proc.stdin.drain()
        try:
            line = await asyncio.wait_for(proc.stdout.readline(), timeout=TIMEOUT_SEC)
            hello = json.loads(line) if line else {}
        except (TimeoutError, ValueError):
            hello = {}
        if not hello.get("ready"):
            with contextlib.suppress(ProcessLookupError):
                proc.kill()
            await proc.wait()
            raise SignerUnavailable(str(hello.get("error") or "Signer startet nicht"))
        return cls(proc, str(hello["pubkey"]))

    async def _call(self, req: dict[str, Any]) -> dict[str, Any]:
        async with self._lock:
            if self._proc.returncode is not None:
                raise SignerUnavailable("Signer-Prozess beendet")
            assert self._proc.stdin is not None and self._proc.stdout is not None
            self._ids += 1
            req = {**req, "id": self._ids}
            self._proc.stdin.write((json.dumps(req) + "\n").encode())
            await self._proc.stdin.drain()
            try:
                line = await asyncio.wait_for(self._proc.stdout.readline(), timeout=TIMEOUT_SEC)
            except TimeoutError:
                raise SignerUnavailable("Signer antwortet nicht") from None
            if not line:
                raise SignerUnavailable("Signer-Prozess beendet")
            resp: dict[str, Any] = json.loads(line)
            if resp.get("id") != self._ids:
                raise SignerUnavailable("Signer-Antwort passt nicht zur Anfrage")
            return resp

    async def sign_swap(self, tx_b64: str, intent: SwapIntent) -> Signed:
        r = await self._call({"op": "sign_swap", "tx": tx_b64, "intent": intent.to_json()})
        if "error" in r:
            return Signed(False, (str(r["error"]),), None, None, {})
        return Signed(bool(r["ok"]), tuple(r.get("violations") or ()), r.get("signed_tx"), r.get("signature"),
                      dict(r.get("summary") or {}))

    async def close(self) -> None:
        if self._proc.returncode is None:
            assert self._proc.stdin is not None
            self._proc.stdin.close()
            try:
                await asyncio.wait_for(self._proc.wait(), timeout=10)
            except TimeoutError:
                self._proc.kill()
                await self._proc.wait()
