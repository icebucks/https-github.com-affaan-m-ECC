"""Einfacher Ereignisbus für Dashboard (WebSocket) und Telegram. Verlust bei vollen Queues ist erlaubt,
die Datenbank bleibt die Quelle der Wahrheit."""

from __future__ import annotations

import asyncio
import contextlib
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Any

import structlog

log = structlog.get_logger(__name__)

KINDS = ("buy", "sell", "approval_request", "approval_decided", "kill_switch", "incident", "regime", "status",
         "security", "shutdown")


@dataclass(frozen=True)
class Event:
    kind: str
    text: str
    data: dict[str, Any] = field(default_factory=dict)
    ts: datetime = field(default_factory=lambda: datetime.now(UTC))

    def to_json(self) -> dict[str, Any]:
        return {"kind": self.kind, "text": self.text, "data": self.data, "ts": self.ts.isoformat()}


class EventBus:
    def __init__(self, maxsize: int = 200) -> None:
        self._subs: set[asyncio.Queue[Event]] = set()
        self.maxsize = maxsize
        self.recent: list[Event] = []

    def subscribe(self) -> asyncio.Queue[Event]:
        q: asyncio.Queue[Event] = asyncio.Queue(self.maxsize)
        self._subs.add(q)
        return q

    def unsubscribe(self, q: asyncio.Queue[Event]) -> None:
        self._subs.discard(q)

    def publish(self, ev: Event) -> None:
        self.recent = [*self.recent[-99:], ev]
        log.info("event", kind=ev.kind, text=ev.text)
        for q in list(self._subs):
            with contextlib.suppress(asyncio.QueueFull):
                q.put_nowait(ev)
