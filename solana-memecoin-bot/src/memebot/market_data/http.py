"""Gemeinsamer asynchroner HTTP-Client für alle Datenanbieter.

- Token-Bucket-Rate-Limit pro Anbieter bzw. Endpunktgruppe (unter den dokumentierten Limits).
- Begrenzte Wiederholungen nur bei vorübergehenden Fehlern (Timeout, 429, 5xx) mit
  exponentiellem Backoff; ``Retry-After`` wird beachtet. 4xx-Fehler werden nicht wiederholt.
- Erfolgs-/Fehlerstatistik für das Health-Monitoring.
- Fehler werden nie verschluckt: Aufrufer erhalten eine ``ApiError``.
"""

from __future__ import annotations

import asyncio
import time
from collections import deque
from dataclasses import dataclass, field
from typing import Any

import httpx

from memebot.monitoring.logging import get_logger, redact_text

log = get_logger("http")


class ApiError(Exception):
    def __init__(self, provider: str, message: str, status: int | None = None) -> None:
        super().__init__(f"{provider}: {message}" + (f" (HTTP {status})" if status else ""))
        self.provider = provider
        self.status = status


class RateLimiter:
    """Token-Bucket: höchstens ``rate`` Anfragen pro Sekunde, Spitzen bis ``burst``."""

    def __init__(self, rate: float, burst: int = 1) -> None:
        if rate <= 0 or burst < 1:
            raise ValueError("rate muss > 0 und burst >= 1 sein")
        self.rate = rate
        self.capacity = float(burst)
        self.tokens = float(burst)
        self.updated = time.monotonic()
        self._lock = asyncio.Lock()

    async def acquire(self) -> None:
        async with self._lock:
            while True:
                now = time.monotonic()
                self.tokens = min(self.capacity, self.tokens + (now - self.updated) * self.rate)
                self.updated = now
                if self.tokens >= 1:
                    self.tokens -= 1
                    return
                await asyncio.sleep((1 - self.tokens) / self.rate)


@dataclass
class HealthStats:
    """Rollierende Statistik der letzten Aufrufe."""

    window: deque[tuple[float, bool, float]] = field(default_factory=lambda: deque(maxlen=50))
    last_error: str | None = None
    last_ok_at: float | None = None

    def record(self, ok: bool, latency_s: float, error: str | None = None) -> None:
        self.window.append((time.time(), ok, latency_s))
        if ok:
            self.last_ok_at = time.time()
        else:
            self.last_error = error

    @property
    def error_rate(self) -> float | None:
        if not self.window:
            return None
        return sum(1 for _, ok, _ in self.window if not ok) / len(self.window)

    @property
    def status(self) -> str:
        rate = self.error_rate
        if rate is None:
            return "unknown"
        if rate >= 0.5:
            return "down"
        if rate >= 0.1:
            return "degraded"
        return "ok"

    @property
    def latency_ms(self) -> int | None:
        oks = [lat for _, ok, lat in self.window if ok]
        return int(sorted(oks)[len(oks) // 2] * 1000) if oks else None


RETRYABLE = {408, 425, 429, 500, 502, 503, 504}


class ApiClient:
    def __init__(
        self,
        provider: str,
        base_url: str,
        *,
        limits: dict[str, RateLimiter],
        timeout: float = 10.0,
        max_retries: int = 2,
        headers: dict[str, str] | None = None,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        if "default" not in limits:
            raise ValueError("limits braucht einen Eintrag 'default'")
        self.provider = provider
        self.limits = limits
        self.max_retries = max_retries
        self.health = HealthStats()
        self._client = httpx.AsyncClient(
            base_url=base_url,
            timeout=timeout,
            headers={"User-Agent": "memebot/0.1", **(headers or {})},
            transport=transport,
        )

    async def aclose(self) -> None:
        await self._client.aclose()

    async def request_json(
        self,
        method: str,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        json: Any = None,
        group: str = "default",
        ok_statuses: frozenset[int] = frozenset({200}),
    ) -> tuple[int, Any]:
        """Gibt (Status, JSON) zurück. Status außerhalb ``ok_statuses`` führt zu ``ApiError``."""
        limiter = self.limits.get(group, self.limits["default"])
        attempt = 0
        while True:
            await limiter.acquire()
            start = time.monotonic()
            try:
                resp = await self._client.request(method, path, params=params, json=json)
            except (httpx.TimeoutException, httpx.TransportError) as e:
                err = f"{type(e).__name__}: {e}"
                self.health.record(False, time.monotonic() - start, err)
                if attempt >= self.max_retries:
                    raise ApiError(self.provider, redact_text(err)) from e
                await asyncio.sleep(min(8.0, 0.5 * float(2**attempt)))
                attempt += 1
                continue

            latency = time.monotonic() - start
            if resp.status_code in RETRYABLE and attempt < self.max_retries:
                self.health.record(False, latency, f"HTTP {resp.status_code}")
                await asyncio.sleep(self._retry_delay(resp, attempt))
                attempt += 1
                continue
            try:
                data = resp.json()
            except ValueError:
                data = None
            if resp.status_code not in ok_statuses:
                self.health.record(resp.status_code < 500 and resp.status_code != 429, latency,
                                   f"HTTP {resp.status_code}")
                detail = redact_text(resp.text[:200])
                raise ApiError(self.provider, f"{method} {path}: {detail}", resp.status_code)
            if data is None:
                self.health.record(False, latency, "keine JSON-Antwort")
                raise ApiError(self.provider, f"{method} {path}: keine JSON-Antwort", resp.status_code)
            self.health.record(True, latency)
            return resp.status_code, data

    @staticmethod
    def _retry_delay(resp: httpx.Response, attempt: int) -> float:
        retry_after = resp.headers.get("Retry-After")
        if retry_after and retry_after.isdigit():
            return min(30.0, float(retry_after))
        return min(8.0, 0.5 * float(2**attempt))
