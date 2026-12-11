from __future__ import annotations

import json

import httpx
import pytest

from memebot.notify.telegram import Telegram, TelegramError, TelegramNotifier, load_token
from memebot.runtime.events import Event, EventBus

TOKEN = "123456:SECRET-token"
CHAT = 42


class Api:
    def __init__(self) -> None:
        self.sent: list[tuple[str, dict]] = []
        self.updates: list[dict] = []
        self.fail = False

    def handler(self, req: httpx.Request) -> httpx.Response:
        method = req.url.path.rsplit("/", 1)[-1]
        assert req.url.path.startswith(f"/bot{TOKEN}/")
        body = json.loads(req.content or b"{}")
        self.sent.append((method, body))
        if self.fail:
            return httpx.Response(401, json={"ok": False, "description": "Unauthorized"})
        if method == "getUpdates":
            res, self.updates = self.updates, []
            return httpx.Response(200, json={"ok": True, "result": res})
        return httpx.Response(200, json={"ok": True, "result": {}})


def make(api: Api) -> Telegram:
    return Telegram(TOKEN, CHAT, min_interval_sec=0.0, transport=httpx.MockTransport(api.handler))


async def test_send_and_updates_offset() -> None:
    api = Api()
    tg = make(api)
    await tg.send("hallo", [[{"text": "A", "callback_data": "x"}]])
    assert api.sent[0][0] == "sendMessage" and api.sent[0][1]["chat_id"] == CHAT
    assert api.sent[0][1]["reply_markup"]["inline_keyboard"][0][0]["text"] == "A"
    api.updates = [{"update_id": 7}, {"update_id": 9}]
    assert len(await tg.updates()) == 2
    await tg.updates()
    assert api.sent[-1][1]["offset"] == 10
    await tg.aclose()


async def test_errors_never_contain_token() -> None:
    api = Api()
    api.fail = True
    tg = make(api)
    with pytest.raises(TelegramError) as e:
        await tg.send("x")
    assert TOKEN not in str(e.value) and "SECRET" not in str(e.value)
    await tg.aclose()


async def test_commands_only_from_own_chat_and_approvals() -> None:
    api = Api()
    tg = make(api)
    seen: list[str] = []
    decided: list[tuple[int, bool]] = []

    async def on_command(cmd: str) -> str:
        seen.append(cmd)
        return "ok"

    async def on_approval(rid: int, ok: bool) -> str:
        decided.append((rid, ok))
        return "erledigt"

    n = TelegramNotifier(tg, EventBus(), on_command=on_command, on_approval=on_approval)
    await n.handle({"update_id": 1, "message": {"chat": {"id": 999}, "text": "/notstopp"}})
    assert seen == [] and api.sent == []
    await n.handle({"update_id": 2, "message": {"chat": {"id": CHAT}, "text": "/pause@meinbot"}})
    assert seen == ["/pause"]
    await n.handle({"update_id": 3, "message": {"chat": {"id": CHAT}, "text": "/hilfe"}})
    assert "Befehle" in api.sent[-1][1]["text"]
    await n.handle({"update_id": 4, "callback_query": {"id": "c1", "data": "ap:5:y", "message": {"chat": {"id": 999}}}})
    assert decided == []
    await n.handle({"update_id": 5, "callback_query": {"id": "c2", "data": "ap:5:y", "message": {"chat": {"id": CHAT}}}})
    await n.handle({"update_id": 6, "callback_query": {"id": "c3", "data": "ap:x:y", "message": {"chat": {"id": CHAT}}}})
    assert decided == [(5, True)]
    assert any(m == "answerCallbackQuery" for m, _ in api.sent)
    await tg.aclose()


async def test_push_bundles_and_adds_approval_buttons() -> None:
    import asyncio

    api = Api()
    tg = make(api)
    bus = EventBus()

    async def nop(*_: object) -> str:
        return ""

    n = TelegramNotifier(tg, bus, on_command=nop, on_approval=nop)  # type: ignore[arg-type]
    task = asyncio.create_task(n._push())
    await asyncio.sleep(0)
    bus.publish(Event("buy", "Kauf A"))
    bus.publish(Event("sell", "Verkauf B"))
    bus.publish(Event("approval_request", "Freigabe C", {"id": 3}))
    await asyncio.sleep(0.05)
    task.cancel()
    texts = [b["text"] for m, b in api.sent if m == "sendMessage"]
    assert any("Freigabe C" in t for t in texts)
    assert any("Kauf A" in t and "Verkauf B" in t for t in texts)
    btn = [b for m, b in api.sent if m == "sendMessage" and "reply_markup" in b][0]
    assert btn["reply_markup"]["inline_keyboard"][0][0]["callback_data"] == "ap:3:y"
    await tg.aclose()


def test_load_token_from_env_or_file(tmp_path, monkeypatch) -> None:  # type: ignore[no-untyped-def]
    monkeypatch.delenv("MEMEBOT_TELEGRAM_TOKEN", raising=False)
    assert load_token(tmp_path) is None
    (tmp_path / "secrets").mkdir()
    (tmp_path / "secrets" / "telegram_token").write_text(" abc \n", encoding="utf-8")
    assert load_token(tmp_path) == "abc"
    monkeypatch.setenv("MEMEBOT_TELEGRAM_TOKEN", "envtok")
    assert load_token(tmp_path) == "envtok"
