"""Signer als eigener Prozess. Kommunikation über stdin/stdout (JSON-Zeilen), kein offener Port.

Protokoll:
- Erste Zeile von stdin: ``{"passphrase": "..."}``. Sie wird nie geloggt und nicht als Argument
  oder Umgebungsvariable übergeben (in Prozesslisten sonst sichtbar).
- Danach je Zeile eine Anfrage ``{"id": n, "op": "pubkey" | "sign_swap", ...}``.
- Antworten: ``{"id": n, "ok": bool, ...}``.

Es gibt keine Operation zum Exportieren des Schlüssels, für Überweisungen oder zum Signieren
beliebiger Nachrichten. Unbekannte Operationen werden abgelehnt.
"""

from __future__ import annotations

import asyncio
import json
import sys
from pathlib import Path
from typing import Any, TextIO

from memebot.signer import keystore
from memebot.signer.policy import SwapIntent
from memebot.signer.service import DEFAULT_RPC, RateBook, RpcSimulator, Signer, SignerError

OPS = frozenset({"pubkey", "sign_swap"})


async def handle(signer: Signer, req: dict[str, Any]) -> dict[str, Any]:
    rid = req.get("id")
    op = req.get("op")
    if op not in OPS:
        return {"id": rid, "ok": False, "error": "unbekannte Operation"}
    if op == "pubkey":
        return {"id": rid, "ok": True, "pubkey": str(signer.pubkey)}
    try:
        intent = SwapIntent.from_json(req["intent"])
        res = await signer.sign_swap(str(req["tx"]), intent)
    except (KeyError, ValueError, TypeError) as e:
        return {"id": rid, "ok": False, "error": f"ungültige Anfrage: {type(e).__name__}"}
    except SignerError as e:
        return {"id": rid, "ok": False, "error": str(e)}
    return {"id": rid, "ok": res.ok, "violations": list(res.violations), "signed_tx": res.signed_tx_b64,
            "signature": res.signature, "summary": res.summary}


async def serve(keystore_path: Path, rpc_url: str, state_path: Path, stdin: TextIO, stdout: TextIO) -> int:
    first = stdin.readline()
    try:
        passphrase = str(json.loads(first)["passphrase"])
    except (ValueError, KeyError, TypeError):
        stdout.write(json.dumps({"id": None, "ok": False, "error": "Passphrase fehlt"}) + "\n")
        stdout.flush()
        return 2
    try:
        kp = keystore.load(keystore_path, passphrase)
    except keystore.KeystoreError as e:
        stdout.write(json.dumps({"id": None, "ok": False, "error": str(e)}) + "\n")
        stdout.flush()
        return 2
    del passphrase
    sim = RpcSimulator(rpc_url)
    signer = Signer(kp, sim, RateBook(state_path))
    del kp
    stdout.write(json.dumps({"id": None, "ok": True, "ready": True, "pubkey": str(signer.pubkey)}) + "\n")
    stdout.flush()
    loop = asyncio.get_running_loop()
    try:
        while True:
            line = await loop.run_in_executor(None, stdin.readline)
            if not line:
                return 0
            try:
                req = json.loads(line)
                assert isinstance(req, dict)
            except (ValueError, AssertionError):
                resp: dict[str, Any] = {"id": None, "ok": False, "error": "ungültiges JSON"}
            else:
                resp = await handle(signer, req)
            stdout.write(json.dumps(resp) + "\n")
            stdout.flush()
    finally:
        await sim.aclose()


def main(argv: list[str] | None = None) -> int:
    import argparse
    import getpass

    p = argparse.ArgumentParser(prog="python -m memebot.signer")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("serve", help="Signer-Prozess (wird vom Bot gestartet)")
    s.add_argument("--keystore", type=Path, required=True)
    s.add_argument("--state", type=Path, required=True)
    s.add_argument("--rpc", default=DEFAULT_RPC)
    c = sub.add_parser("create-keystore", help="NEUE Wallet erzeugen und verschlüsselt speichern")
    c.add_argument("--keystore", type=Path, required=True)
    k = sub.add_parser("pubkey", help="öffentlichen Schlüssel anzeigen")
    k.add_argument("--keystore", type=Path, required=True)
    a = p.parse_args(argv)
    if a.cmd == "serve":
        from memebot.monitoring.logging import configure_logging

        # Windows nutzt für umgeleitete Pipes sonst die System-Codepage (cp1252): alles explizit UTF-8.
        for stream in (sys.stdin, sys.stdout, sys.stderr):
            reconfigure = getattr(stream, "reconfigure", None)
            if reconfigure is not None:
                reconfigure(encoding="utf-8")

        configure_logging(stream=sys.stderr)       # stdout gehört allein dem Protokoll
        return asyncio.run(serve(a.keystore, a.rpc, a.state, sys.stdin, sys.stdout))
    if a.cmd == "pubkey":
        print(keystore.public_key(a.keystore))
        return 0
    pw = getpass.getpass("Neue Passphrase (mind. 12 Zeichen): ")
    if pw != getpass.getpass("Passphrase wiederholen: "):
        print("Passphrasen stimmen nicht überein.", file=sys.stderr)
        return 1
    try:
        pub = keystore.create(a.keystore, pw)
    except keystore.KeystoreError as e:
        print(str(e), file=sys.stderr)
        return 1
    print(f"Neue Wallet erstellt. Öffentliche Adresse: {pub}")
    print("Die Passphrase kann nicht wiederhergestellt werden. Nur so viel einzahlen, wie der Bot handeln soll.")
    return 0
