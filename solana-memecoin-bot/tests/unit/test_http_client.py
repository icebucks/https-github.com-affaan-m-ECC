from __future__ import annotations

import time

import httpx
import pytest

from memebot.market_data.http import ApiClient, ApiError, RateLimiter


def client(handler, retries: int = 2) -> ApiClient:
    return ApiClient("test", "https://x.test", limits={"default": RateLimiter(1000, 10)},
                     max_retries=retries, transport=httpx.MockTransport(handler))


async def test_retries_on_429_then_succeeds() -> None:
    calls = {"n": 0}

    def handler(req: httpx.Request) -> httpx.Response:
        calls["n"] += 1
        if calls["n"] == 1:
            return httpx.Response(429, headers={"Retry-After": "0"}, json={"error": "slow down"})
        return httpx.Response(200, json={"ok": True})

    c = client(handler)
    status, data = await c.request_json("GET", "/a")
    assert (status, data, calls["n"]) == (200, {"ok": True}, 2)
    await c.aclose()


async def test_no_retry_on_client_error() -> None:
    calls = {"n": 0}

    def handler(req: httpx.Request) -> httpx.Response:
        calls["n"] += 1
        return httpx.Response(400, json={"error": "bad"})

    c = client(handler)
    with pytest.raises(ApiError) as e:
        await c.request_json("GET", "/a")
    assert e.value.status == 400 and calls["n"] == 1
    assert c.health.status == "ok"  # 4xx = unsere Anfrage, nicht der Anbieter
    await c.aclose()


async def test_server_errors_exhaust_retries_and_mark_down(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(ApiClient, "_retry_delay", staticmethod(lambda r, a: 0.0))
    c = client(lambda req: httpx.Response(503, text="down"), retries=2)
    with pytest.raises(ApiError):
        await c.request_json("GET", "/a")
    assert c.health.status == "down"
    await c.aclose()


async def test_transport_error_raises_api_error(monkeypatch: pytest.MonkeyPatch) -> None:
    async def no_sleep(_s: float) -> None:
        return None

    monkeypatch.setattr("memebot.market_data.http.asyncio.sleep", no_sleep)

    def handler(req: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("refused", request=req)

    c = client(handler, retries=1)
    with pytest.raises(ApiError, match="ConnectError"):
        await c.request_json("GET", "/a")
    await c.aclose()


async def test_api_key_never_appears_in_error() -> None:
    c = client(lambda req: httpx.Response(401, text="invalid api-key=SECRET123 for user"))
    with pytest.raises(ApiError) as e:
        await c.request_json("GET", "/a")
    assert "SECRET123" not in str(e.value)
    await c.aclose()


async def test_rate_limiter_enforces_rate() -> None:
    lim = RateLimiter(rate=20, burst=1)
    start = time.monotonic()
    for _ in range(6):
        await lim.acquire()
    assert time.monotonic() - start >= 0.22  # 5 Wartezeiten à 50 ms (mit Toleranz)


def test_rate_limiter_validates() -> None:
    with pytest.raises(ValueError):
        RateLimiter(0)
