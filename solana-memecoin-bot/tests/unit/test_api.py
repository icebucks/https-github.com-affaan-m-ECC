from __future__ import annotations

from collections.abc import AsyncIterator

import httpx
import pytest
from bot_fakes import make_bot, seed_token
from scanner_fakes import Clock

from memebot.api.server import COOKIE, Session, create_app
from memebot.app import AppContext
from memebot.database import state
from memebot.runtime.orchestrator import Bot

PORT = 54321
BASE = f"http://127.0.0.1:{PORT}"


@pytest.fixture
async def setup(ctx: AppContext) -> AsyncIterator[tuple[httpx.AsyncClient, Session, Bot, list[str]]]:
    bot = make_bot(ctx, Clock(), full=True)
    await bot.start()
    sess = Session()
    sess.port = PORT
    exited: list[str] = []

    async def on_exit() -> None:
        exited.append("x")

    app = create_app(bot, sess, on_exit=on_exit)
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url=BASE) as c:
        yield c, sess, bot, exited


def login(c: httpx.AsyncClient, sess: Session) -> None:
    c.cookies.set(COOKIE, sess.token, domain="127.0.0.1")


def w(sess: Session) -> dict[str, str]:
    return {"X-CSRF-Token": sess.csrf, "Origin": BASE}


async def test_auth_required_and_token_login(setup) -> None:  # type: ignore[no-untyped-def]
    c, sess, _, _ = setup
    assert (await c.get("/api/overview")).status_code == 401
    assert (await c.get("/")).status_code == 401
    assert (await c.get("/?t=falsch")).status_code == 401
    r = await c.get(f"/?t={sess.token}")
    assert r.status_code == 303 and "httponly" in r.headers["set-cookie"].lower()
    assert "samesite=strict" in r.headers["set-cookie"].lower()
    login(c, sess)
    r = await c.get("/")
    assert r.status_code == 200 and "Memecoin-Bot" in r.text
    assert r.headers["x-frame-options"] == "DENY" and "default-src 'self'" in r.headers["content-security-policy"]


async def test_host_origin_and_csrf_checks(setup) -> None:  # type: ignore[no-untyped-def]
    c, sess, _, _ = setup
    login(c, sess)
    assert (await c.get("/api/overview", headers={"Host": "evil.example"})).status_code == 400
    assert (await c.post("/api/control/pause", json={})).status_code == 403                       # kein CSRF
    assert (await c.post("/api/control/pause", json={}, headers={"X-CSRF-Token": sess.csrf,
                                                                  "Origin": "http://evil.example"})).status_code == 403
    assert (await c.post("/api/control/pause", json={}, headers=w(sess))).status_code == 200
    assert (await c.post("/api/control/live", json={}, headers=w(sess))).status_code == 404       # kein Live-Schalter
    assert (await c.post("/api/control/pause", json={"x": 1}, headers=w(sess))).status_code == 422


async def test_read_endpoints(setup) -> None:  # type: ignore[no-untyped-def]
    c, sess, bot, _ = setup
    login(c, sess)
    await seed_token(bot_ctx(bot), bot.clock)  # type: ignore[arg-type]
    await bot.signal_tick()
    o = (await c.get("/api/overview")).json()
    assert o["mode"] == "paper" and len(o["open_positions"]) == 1 and o["equity_eur"] is not None
    for path in ("/api/scanner", "/api/positions?status=open", "/api/positions?status=closed", "/api/analytics",
                 "/api/security", "/api/approvals", "/api/risk-decisions", "/api/strategies", "/api/incidents",
                 "/api/limits", "/api/session", "/api/shutdown"):
        assert (await c.get(path)).status_code == 200, path
    pid = o["open_positions"][0]["id"]
    d = (await c.get(f"/api/trades/{pid}")).json()
    assert d["orders"] and d["risk_decision"]["approved"] is True
    assert (await c.get("/api/trades/999")).status_code == 404


def bot_ctx(bot: Bot) -> object:
    class _C:
        sessions = bot.sessions
    return _C()


async def test_control_kill_switch_and_ack(setup) -> None:  # type: ignore[no-untyped-def]
    c, sess, bot, _ = setup
    login(c, sess)
    assert (await c.post("/api/control/kill_switch", json={"reason": "Test"}, headers=w(sess))).json()["kill_switch"]
    r = await c.post("/api/control/resume", json={}, headers=w(sess))
    assert r.status_code == 409
    assert (await c.post("/api/kill-switch/ack", json={"confirmation": "ja"}, headers=w(sess))).status_code == 409
    r = await c.post("/api/kill-switch/ack", json={"confirmation": "NOTFALL QUITTIEREN"}, headers=w(sess))
    assert r.status_code == 200 and r.json()["kill_switch"] is False
    async with bot.sessions() as s:
        assert not (await state.get_state(s)).trading_enabled            # bleibt pausiert


async def test_tax_csv_and_shutdown(setup) -> None:  # type: ignore[no-untyped-def]
    c, sess, bot, exited = setup
    login(c, sess)
    await seed_token(bot_ctx(bot), bot.clock)  # type: ignore[arg-type]
    await bot.signal_tick()
    r = await c.post("/api/shutdown", json={"choice": "none"}, headers=w(sess))
    assert r.status_code == 409                                            # offene Position -> Auswahl nötig
    r = await c.post("/api/shutdown", json={"choice": "leave", "confirmation": "x"}, headers=w(sess))
    assert r.status_code == 409
    r = await c.post("/api/shutdown", json={"choice": "sell_all"}, headers=w(sess))
    assert r.status_code == 200 and r.json()["not_sold"] == []
    csv_r = await c.get("/api/export/tax.csv?mode=paper")
    assert csv_r.status_code == 200 and "attachment" in csv_r.headers["content-disposition"]
    lines = csv_r.text.lstrip("﻿").splitlines()
    assert lines[0].startswith("Datum Veräußerung;Token") and len(lines) >= 2
    assert (await c.get("/api/export/tax.csv?mode=x")).status_code == 400
    import asyncio
    await asyncio.sleep(0.7)
    assert exited == ["x"]


async def test_smart_money_and_learning_endpoints(setup) -> None:  # type: ignore[no-untyped-def]
    c, sess, bot, _ = setup
    login(c, sess)
    d = (await c.get("/api/smart-money")).json()
    assert d["wallets_gesamt"] == 0 and d["top"] == []
    lr = (await c.get("/api/learning")).json()
    assert lr["bestaetigung"] == "VERSION AKTIVIEREN" and "health" in lr
    assert (await c.get("/api/learning/shadow")).json() == []
    assert (await c.post("/api/learning/propose", json={}, headers=w(sess))).json()["status"] == "gestartet"
    import asyncio
    for _ in range(50):
        await asyncio.sleep(0.05)
        if not (await c.get("/api/learning")).json()["lernlauf"]["laeuft"]:
            break
    res = (await c.get("/api/learning")).json()["lernlauf"]
    assert res["fehler"] is None and res["ergebnis"]["tokens"] == 0
    r = await c.post("/api/learning/approve", json={"version": "vX", "confirmation": "falsch"}, headers=w(sess))
    assert r.status_code == 409
    r = await c.post("/api/learning/reject", json={"version": "vX"}, headers=w(sess))
    assert r.status_code == 409
