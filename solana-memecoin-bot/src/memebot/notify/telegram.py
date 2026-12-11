"""Telegram per Long Polling (``getUpdates``) – braucht keinen öffentlichen Server (Entscheidung E8).

- Nur die konfigurierte Chat-ID darf Befehle senden; alles andere wird ignoriert und protokolliert.
- Das Bot-Token wird nie geloggt (Fehler werden ohne URL gemeldet).
- Spam-Schutz: höchstens eine Nachricht je ``min_interval_sec``; Meldungen dazwischen werden gebündelt.
- Telegram ist ein Zusatzkanal. Die Sicherheitskontrolle hängt nicht davon ab.
"""

from __future__ import annotations

import asyncio
import contextlib
import os
import time
from collections.abc import Awaitable, Callable
from pathlib import Path
from typing import Any

import httpx
import structlog

from memebot.runtime.events import Event, EventBus

log = structlog.get_logger(__name__)
API = "https://api.telegram.org"

HELP = ("Befehle:\n/status – Kapital, Positionen, Regime\n/positionen – offene Positionen\n"
        "/pause – Handel pausieren\n/weiter – Handel fortsetzen\n/kaufstopp – keine neuen Käufe\n"
        "/kaufstopp_aus – Käufe wieder erlauben\n/notstopp – Notfall-Stopp (verkauft nichts automatisch)\n"
        "Quittieren des Notfall-Stopps und Live-Modus nur im Dashboard.")

COMMANDS = {"/pause": "pause", "/weiter": "resume", "/kaufstopp": "block_buys", "/kaufstopp_aus": "unblock_buys",
            "/notstopp": "kill_switch"}


def load_token(data_dir: Path) -> str | None:
    if tok := os.environ.get("MEMEBOT_TELEGRAM_TOKEN"):
        return tok.strip()
    p = data_dir / "secrets" / "telegram_token"
    return p.read_text(encoding="utf-8").strip() if p.exists() else None


class TelegramError(Exception):
    pass


class Telegram:
    def __init__(self, token: str, chat_id: int, *, min_interval_sec: float = 3.0,
                 transport: httpx.AsyncBaseTransport | None = None) -> None:
        self._client = httpx.AsyncClient(base_url=f"{API}/bot{token}/", timeout=httpx.Timeout(40.0),
                                         transport=transport)
        self.chat_id = chat_id
        self.min_interval = min_interval_sec
        self._last_send = 0.0
        self._offset: int | None = None

    async def aclose(self) -> None:
        await self._client.aclose()

    async def call(self, method: str, **params: Any) -> Any:
        try:
            r = await self._client.post(method, json=params)
            body = r.json()
        except (httpx.HTTPError, ValueError) as e:
            raise TelegramError(f"{method}: {type(e).__name__}") from None   # ohne URL (Token!)
        if not body.get("ok"):
            raise TelegramError(f"{method}: {body.get('description', r.status_code)}")
        return body.get("result")

    async def send(self, text: str, buttons: list[list[dict[str, str]]] | None = None) -> None:
        wait = self.min_interval - (time.monotonic() - self._last_send)
        if wait > 0:
            await asyncio.sleep(wait)
        params: dict[str, Any] = {"chat_id": self.chat_id, "text": text[:4000], "disable_web_page_preview": True}
        if buttons:
            params["reply_markup"] = {"inline_keyboard": buttons}
        await self.call("sendMessage", **params)
        self._last_send = time.monotonic()

    async def updates(self, poll_sec: int = 30) -> list[dict[str, Any]]:
        params: dict[str, Any] = {"timeout": poll_sec, "allowed_updates": ["message", "callback_query"]}
        if self._offset is not None:
            params["offset"] = self._offset
        res: list[dict[str, Any]] = await self.call("getUpdates", **params)
        if res:
            self._offset = max(u["update_id"] for u in res) + 1
        return res


Handler = Callable[[str], Awaitable[str]]
ApprovalHandler = Callable[[int, bool], Awaitable[str]]


class TelegramNotifier:
    """Verbindet Ereignisbus und Befehle mit Telegram."""

    def __init__(self, tg: Telegram, bus: EventBus, *, on_command: Handler, on_approval: ApprovalHandler) -> None:
        self.tg, self.bus = tg, bus
        self.on_command, self.on_approval = on_command, on_approval

    async def run(self) -> None:
        tasks = [asyncio.create_task(self._push()), asyncio.create_task(self._poll())]
        try:
            await asyncio.gather(*tasks)
        finally:
            for t in tasks:
                t.cancel()
            for t in tasks:
                with contextlib.suppress(asyncio.CancelledError):
                    await t

    async def _push(self) -> None:
        q = self.bus.subscribe()
        try:
            while True:
                ev = await q.get()
                batch = [ev]
                while not q.empty() and len(batch) < 10:            # bündeln
                    batch.append(q.get_nowait())
                for e in batch:
                    if e.kind == "approval_request" and "id" in e.data:
                        rid = e.data["id"]
                        await self._safe_send(e.text, [[{"text": "Freigeben", "callback_data": f"ap:{rid}:y"},
                                                        {"text": "Ablehnen", "callback_data": f"ap:{rid}:n"}]])
                        batch.remove(e)
                if batch:
                    await self._safe_send("\n".join(_fmt(e) for e in batch))
        finally:
            self.bus.unsubscribe(q)

    async def _safe_send(self, text: str, buttons: list[list[dict[str, str]]] | None = None) -> None:
        try:
            await self.tg.send(text, buttons)
        except TelegramError as e:
            log.warning("telegram_send_failed", error=str(e))

    async def _poll(self) -> None:
        backoff = 1.0
        while True:
            try:
                for u in await self.tg.updates():
                    await self.handle(u)
                backoff = 1.0
            except TelegramError as e:
                log.warning("telegram_poll_failed", error=str(e), backoff_s=backoff)
                await asyncio.sleep(backoff)
                backoff = min(60.0, backoff * 2)

    async def handle(self, u: dict[str, Any]) -> None:
        if cq := u.get("callback_query"):
            chat = (cq.get("message") or {}).get("chat", {}).get("id")
            if chat != self.tg.chat_id:
                log.warning("telegram_foreign_chat", chat=chat)
                return
            text = "Ungültig"
            parts = str(cq.get("data", "")).split(":")
            if len(parts) == 3 and parts[0] == "ap" and parts[1].isdigit():
                text = await self.on_approval(int(parts[1]), parts[2] == "y")
            with contextlib.suppress(TelegramError):
                await self.tg.call("answerCallbackQuery", callback_query_id=cq["id"], text=text[:190])
            await self._safe_send(text)
            return
        msg = u.get("message") or {}
        chat = msg.get("chat", {}).get("id")
        if chat != self.tg.chat_id:
            if chat is not None:
                log.warning("telegram_foreign_chat", chat=chat)
            return
        cmd = str(msg.get("text", "")).strip().split()[0].split("@")[0].lower() if msg.get("text") else ""
        reply = HELP if cmd in ("/start", "/hilfe", "/help", "") else await self.on_command(cmd)
        await self._safe_send(reply)


def _fmt(e: Event) -> str:
    icon = {"buy": "🟢", "sell": "🔴", "kill_switch": "🛑", "incident": "⚠️", "security": "⚠️", "regime": "📊",
            "status": "ℹ️", "approval_decided": "✅", "shutdown": "⏹"}.get(e.kind, "•")
    return f"{icon} {e.text}"
