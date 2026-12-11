"""Strukturiertes JSON-Logging mit zentraler Maskierung von Secrets.

Kein privater Schlüssel, API-Key oder Token darf in Logs landen – unabhängig davon, ob ein
Entwickler ihn versehentlich übergibt. Maskiert werden:
- Werte von Feldern, deren Name auf ein Secret hindeutet,
- Base58-Zeichenketten in der Länge eines Solana-Secret-Keys (64 Byte ≈ 86–88 Zeichen),
- JSON-Byte-Arrays mit 64 Zahlen (Keypair-Format der Solana-CLI),
- API-Keys in URLs (``api-key=``, ``api_key=``, ``apikey=``, ``token=``) und Telegram-Bot-Tokens.
"""

from __future__ import annotations

import logging
import re
import sys
from collections.abc import MutableMapping
from pathlib import Path
from typing import Any

import structlog

REDACTED = "***"
_SECRET_FIELD = re.compile(
    r"(secret|private|passphrase|password|api[_-]?key|token|mnemonic|seed|keypair)", re.I
)
_B58_SECRET = re.compile(r"\b[1-9A-HJ-NP-Za-km-z]{86,90}\b")
_BYTE_ARRAY_64 = re.compile(r"\[\s*(?:\d{1,3}\s*,\s*){63}\d{1,3}\s*\]")
_URL_KEY = re.compile(r"((?:api[-_]?key|apikey|token|key)=)[^&\s\"']+", re.I)
_TELEGRAM_TOKEN = re.compile(r"(?<!\d)\d{6,12}:[A-Za-z0-9_-]{30,}")  # auch direkt hinter "/bot"


def redact_text(text: str) -> str:
    text = _B58_SECRET.sub(REDACTED, text)
    text = _BYTE_ARRAY_64.sub(REDACTED, text)
    text = _URL_KEY.sub(lambda m: m.group(1) + REDACTED, text)
    return _TELEGRAM_TOKEN.sub(REDACTED, text)


def _redact(value: Any, key: str = "") -> Any:
    if key and _SECRET_FIELD.search(key):
        return REDACTED
    if isinstance(value, str):
        return redact_text(value)
    if isinstance(value, dict):
        return {k: _redact(v, str(k)) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        if len(value) == 64 and all(isinstance(x, int) and 0 <= x <= 255 for x in value):
            return REDACTED
        return type(value)(_redact(v) for v in value)
    return value


def redact_processor(
    _logger: Any, _method: str, event_dict: MutableMapping[str, Any]
) -> dict[str, Any]:
    return {k: _redact(v, k if k != "event" else "") for k, v in event_dict.items()}


def configure_logging(log_dir: Path | None = None, level: int = logging.INFO, stream: Any = None) -> None:
    """Konfiguriert structlog: JSON-Zeilen auf stdout (oder ``stream``) und optional in ``log_dir/memebot.log``."""
    handlers: list[logging.Handler] = [logging.StreamHandler(stream or sys.stdout)]
    if log_dir is not None:
        log_dir.mkdir(parents=True, exist_ok=True)
        handlers.append(logging.FileHandler(log_dir / "memebot.log", encoding="utf-8"))
    logging.basicConfig(format="%(message)s", level=level, handlers=handlers, force=True)
    # Jede einzelne HTTP-Anfrage zu protokollieren wäre reines Rauschen (eigene Health-Statistik).
    for noisy in ("httpx", "httpcore", "websockets"):
        logging.getLogger(noisy).setLevel(logging.WARNING)
    structlog.configure(
        processors=[
            structlog.contextvars.merge_contextvars,
            structlog.processors.add_log_level,
            structlog.processors.TimeStamper(fmt="iso", utc=True),
            structlog.processors.format_exc_info,
            redact_processor,  # zuletzt vor der Ausgabe: maskiert auch Exception-Texte
            structlog.processors.JSONRenderer(ensure_ascii=False),
        ],
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.make_filtering_bound_logger(level),
        cache_logger_on_first_use=False,
    )


def get_logger(name: str) -> Any:
    return structlog.get_logger(name)
