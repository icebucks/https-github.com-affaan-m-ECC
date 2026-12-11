"""Verschlüsselter Keystore: scrypt (Passphrase → Schlüssel) + AES-256-GCM.

Format (JSON): version, pubkey, kdf-Parameter, salt, nonce, ciphertext (Base64). Der öffentliche
Schlüssel ist als „associated data“ gebunden – vertauschte Dateien fallen beim Entschlüsseln auf.
Der geheime Schlüssel erscheint nie in Logs, Ausnahmen oder ``repr``.
"""

from __future__ import annotations

import base64
import json
import os
import secrets
from pathlib import Path

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt
from solders.keypair import Keypair

VERSION = 1
SCRYPT_N, SCRYPT_R, SCRYPT_P = 2**17, 8, 1
MIN_PASSPHRASE_LEN = 12
_AAD_PREFIX = b"memebot-keystore-v1:"


class KeystoreError(Exception):
    """Fehler ohne geheime Inhalte in der Meldung."""


def _kdf(passphrase: str, salt: bytes, n: int, r: int, p: int) -> bytes:
    return Scrypt(salt=salt, length=32, n=n, r=r, p=p).derive(passphrase.encode("utf-8"))


def _b64(b: bytes) -> str:
    return base64.b64encode(b).decode("ascii")


def encrypt(kp: Keypair, passphrase: str, *, n: int = SCRYPT_N) -> dict[str, object]:
    if len(passphrase) < MIN_PASSPHRASE_LEN:
        raise KeystoreError(f"Passphrase zu kurz (mindestens {MIN_PASSPHRASE_LEN} Zeichen)")
    salt, nonce = secrets.token_bytes(16), secrets.token_bytes(12)
    key = _kdf(passphrase, salt, n, SCRYPT_R, SCRYPT_P)
    pub = str(kp.pubkey())
    ct = AESGCM(key).encrypt(nonce, bytes(kp), _AAD_PREFIX + pub.encode())
    return {"version": VERSION, "pubkey": pub, "kdf": {"name": "scrypt", "n": n, "r": SCRYPT_R, "p": SCRYPT_P},
            "salt": _b64(salt), "nonce": _b64(nonce), "ciphertext": _b64(ct)}


def decrypt(doc: dict[str, object], passphrase: str) -> Keypair:
    try:
        if doc.get("version") != VERSION:
            raise KeystoreError("unbekannte Keystore-Version")
        kdf = doc["kdf"]
        assert isinstance(kdf, dict) and kdf.get("name") == "scrypt"
        pub = str(doc["pubkey"])
        key = _kdf(passphrase, base64.b64decode(str(doc["salt"])), int(kdf["n"]), int(kdf["r"]), int(kdf["p"]))
        raw = AESGCM(key).decrypt(base64.b64decode(str(doc["nonce"])), base64.b64decode(str(doc["ciphertext"])),
                                  _AAD_PREFIX + pub.encode())
    except InvalidTag:
        raise KeystoreError("Passphrase falsch oder Keystore beschädigt") from None
    except (KeyError, ValueError, AssertionError, TypeError):
        raise KeystoreError("Keystore-Datei ungültig") from None
    kp = Keypair.from_bytes(raw)
    if str(kp.pubkey()) != pub:
        raise KeystoreError("Keystore inkonsistent (öffentlicher Schlüssel passt nicht)")
    return kp


def create(path: Path, passphrase: str, *, n: int = SCRYPT_N) -> str:
    """Erzeugt eine NEUE Wallet und speichert sie verschlüsselt. Gibt nur den öffentlichen Schlüssel zurück."""
    if path.exists():
        raise KeystoreError(f"{path} existiert bereits – wird nicht überschrieben")
    kp = Keypair()
    doc = encrypt(kp, passphrase, n=n)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(doc, f)
    os.replace(tmp, path)
    return str(doc["pubkey"])


def load(path: Path, passphrase: str) -> Keypair:
    try:
        doc = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        raise KeystoreError(f"Keystore {path.name} nicht lesbar") from None
    if not isinstance(doc, dict):
        raise KeystoreError("Keystore-Datei ungültig")
    return decrypt(doc, passphrase)


def public_key(path: Path) -> str:
    """Öffentlicher Schlüssel ohne Entschlüsseln (für Anzeige/Abgleich)."""
    try:
        return str(json.loads(path.read_text(encoding="utf-8"))["pubkey"])
    except (OSError, ValueError, KeyError, TypeError):
        raise KeystoreError(f"Keystore {path.name} nicht lesbar") from None
