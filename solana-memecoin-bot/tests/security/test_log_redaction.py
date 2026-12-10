from __future__ import annotations

import json
import logging
import secrets

import pytest

from memebot.monitoring.logging import REDACTED, configure_logging, get_logger, redact_text

B58 = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"


def fake_secret_key_b58() -> str:
    return "".join(secrets.choice(B58) for _ in range(88))


def test_base58_secret_key_is_redacted() -> None:
    key = fake_secret_key_b58()
    assert key not in redact_text(f"key loaded: {key}")


def test_public_key_is_not_redacted() -> None:
    pub = "So11111111111111111111111111111111111111112"  # 43/44 Zeichen
    assert redact_text(pub) == pub


def test_byte_array_keypair_is_redacted() -> None:
    arr = "[" + ",".join(str(i % 256) for i in range(64)) + "]"
    assert REDACTED in redact_text(arr)


def test_api_key_in_url_and_telegram_token() -> None:
    out = redact_text("GET https://mainnet.helius-rpc.com/?api-key=abc123def&x=1 bot123456789:AAH" + "x" * 33)
    assert "abc123def" not in out and "AAH" not in out


@pytest.mark.parametrize("field", ["private_key", "passphrase", "api_key", "telegram_token", "secret"])
def test_secret_fields_are_redacted_in_log_output(capsys: pytest.CaptureFixture[str], field: str) -> None:
    configure_logging(None, logging.INFO)
    get_logger("t").info("evt", **{field: "SUPERGEHEIM"})
    line = capsys.readouterr().out.strip().splitlines()[-1]
    assert "SUPERGEHEIM" not in line
    assert json.loads(line)[field] == REDACTED


def test_secret_inside_exception_is_redacted(capsys: pytest.CaptureFixture[str]) -> None:
    configure_logging(None, logging.INFO)
    key = fake_secret_key_b58()
    try:
        raise ValueError(f"ungültiger Schlüssel {key}")
    except ValueError:
        get_logger("t").exception("fehler")
    assert key not in capsys.readouterr().out
