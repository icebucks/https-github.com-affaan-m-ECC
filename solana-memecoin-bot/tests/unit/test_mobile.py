"""Handy-App: Kopplung, Geräte-Token, Herkunftsprüfung (Tailscale/Funnel), eingeschränkte Aktionen."""

from __future__ import annotations

import socket
from collections.abc import AsyncIterator
from dataclasses import dataclass
from datetime import timedelta

import httpx
import pytest
from bot_fakes import make_bot
from pydantic import ValidationError
from scanner_fakes import Clock

from memebot.api import mobile as m
from memebot.api.mobile import COOKIE, MobileAuth, MobileServer, create_mobile_app
from memebot.api.server import Session, create_app
from memebot.app import AppContext
from memebot.config.models import Mobile
from memebot.database import state
from memebot.database.models import ApprovalRequest
from memebot.runtime.orchestrator import Bot

PORT = 18765
LOCAL = f"http://127.0.0.1:{PORT}"
TS_HOST = "mein-pc.tail1234.ts.net"
TS = f"https://{TS_HOST}"
USER = "du@example.com"


class Mono:
    def __init__(self) -> None:
        self.t = 1000.0

    def __call__(self) -> float:
        return self.t


@dataclass
class Env:
    c: httpx.AsyncClient
    auth: MobileAuth
    bot: Bot
    clock: Clock
    mono: Mono


async def _env(ctx: AppContext, cfg: Mobile, base: str) -> AsyncIterator[Env]:
    clock = Clock()
    bot = make_bot(ctx, clock, full=True)
    await bot.start()
    mono = Mono()
    auth = MobileAuth(cfg, bot.sessions, clock, monotonic=mono)
    app = create_mobile_app(bot, auth)
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url=base) as c:
        yield Env(c, auth, bot, clock, mono)


@pytest.fixture
async def local(ctx: AppContext) -> AsyncIterator[Env]:
    async for e in _env(ctx, Mobile(enabled=True, port=PORT), LOCAL):
        yield e


@pytest.fixture
async def tailnet(ctx: AppContext) -> AsyncIterator[Env]:
    async for e in _env(ctx, Mobile(enabled=True, port=PORT, hostname=TS_HOST.upper(), tailscale_login=USER), TS):
        yield e


def w(origin: str = LOCAL, **extra: str) -> dict[str, str]:
    return {"Origin": origin, "x-memebot": "1", **extra}


def ts(login: str = USER) -> dict[str, str]:
    return w(TS, **{"Tailscale-User-Login": login})


async def pair(e: Env, headers: dict[str, str] | None = None) -> str:
    code, _ = e.auth.new_pairing()
    r = await e.c.post("/api/m/pair", json={"code": code[:4] + "-" + code[4:].lower(), "name": "Pixel"},
                       headers=headers or w())
    assert r.status_code == 200, r.text
    sc = r.headers["set-cookie"].lower()
    assert "httponly" in sc and "secure" in sc and "samesite=strict" in sc and "max-age=2592000" in sc
    token = r.cookies[COOKIE] if COOKIE in r.cookies else sc.split(f"{COOKIE}=")[1].split(";")[0]
    e.c.cookies.clear()
    return token


def use(e: Env, token: str) -> None:
    # Secure-Cookies schickt httpx über http nicht von selbst → explizit setzen
    e.c.cookies.set(COOKIE, token)


# ------------------------------------------------------------------------- Kopplung
async def test_shell_is_public_but_api_needs_pairing(local: Env) -> None:
    c = local.c
    assert (await c.get("/")).status_code == 302
    r = await c.get("/m/")
    assert r.status_code == 200 and "Handy koppeln" in r.text
    assert "script-src 'self'" in r.headers["content-security-policy"]
    assert r.headers["x-frame-options"] == "DENY"
    for p in ("/manifest.webmanifest", "/sw.js", "/m/static/app.js", "/m/static/app.css", "/m/static/icon-192.png"):
        assert (await c.get(p)).status_code == 200, p
    for p in ("/api/m/status", "/api/m/approvals", "/api/m/trades", "/api/m/events"):
        r = await c.get(p)
        assert r.status_code == 401 and r.headers["cache-control"] == "no-store", p


async def test_pairing_success_and_status(local: Env) -> None:
    token = await pair(local)
    use(local, token)
    d = (await local.c.get("/api/m/status")).json()
    assert d["mode"] == "paper" and d["device"] == "Pixel" and d["loop_errors"] == []
    assert d["equity_eur"] is not None and isinstance(d["regime"], str)
    for p in ("/api/m/approvals", "/api/m/trades", "/api/m/events"):
        assert (await local.c.get(p)).status_code == 200, p
    devs = await local.auth.devices()
    assert len(devs) == 1 and devs[0]["active"] and devs[0]["last_seen_at"] is not None


async def test_code_single_use_expiry_and_lockout(local: Env) -> None:
    e = local
    code, _ = e.auth.new_pairing()
    assert (await e.c.post("/api/m/pair", json={"code": code}, headers=w())).status_code == 200
    e.c.cookies.clear()
    assert (await e.c.post("/api/m/pair", json={"code": code}, headers=w())).status_code == 403   # verbraucht

    code, _ = e.auth.new_pairing()
    e.mono.t += 10 * 60 + 1
    assert (await e.c.post("/api/m/pair", json={"code": code}, headers=w())).status_code == 403   # abgelaufen

    code, _ = e.auth.new_pairing()
    for _ in range(m.MAX_PAIR_FAILURES_PER_HOUR - 2):
        assert (await e.c.post("/api/m/pair", json={"code": "FALSCH00"}, headers=w())).status_code == 403
    r = await e.c.post("/api/m/pair", json={"code": code}, headers=w())
    assert r.status_code == 403 and "Fehlversuche" in r.json()["detail"]                       # gesperrt
    e.mono.t += 3601
    code, _ = e.auth.new_pairing()
    assert (await e.c.post("/api/m/pair", json={"code": code}, headers=w())).status_code == 200


async def test_token_stored_only_as_hash(local: Env) -> None:
    token = await pair(local)
    from sqlalchemy import select

    from memebot.database.models import MobileDevice
    async with local.bot.sessions() as s:
        d = (await s.execute(select(MobileDevice))).scalar_one()
    assert d.token_hash != token and len(d.token_hash) == 64 and token not in d.token_hash


async def test_revoke_and_expiry(local: Env) -> None:
    token = await pair(local)
    use(local, token)
    assert (await local.c.get("/api/m/status")).status_code == 200
    local.clock.advance(days=31)
    assert (await local.c.get("/api/m/status")).status_code == 401                              # abgelaufen
    local.clock.advance(days=-31)
    dev = (await local.auth.devices())[0]
    assert await local.auth.revoke(dev["id"]) is True
    assert await local.auth.revoke(dev["id"]) is False
    assert (await local.c.get("/api/m/status")).status_code == 401


async def test_logout_revokes_device(local: Env) -> None:
    use(local, await pair(local))
    assert (await local.c.post("/api/m/logout", json={}, headers=w())).status_code == 200
    assert (await local.c.get("/api/m/status")).status_code == 401


# ------------------------------------------------------------------------- Herkunft
async def test_host_origin_and_csrf(local: Env) -> None:
    c = local.c
    use(local, await pair(local))
    assert (await c.get("/api/m/status", headers={"Host": "evil.example"})).status_code == 400
    assert (await c.get("/api/m/status", headers={"Host": "127.0.0.1:9999"})).status_code == 400
    assert (await c.post("/api/m/control/pause", json={}, headers={"Origin": LOCAL})).status_code == 403
    assert (await c.post("/api/m/control/pause", json={}, headers=w("http://evil.example"))).status_code == 403
    assert (await c.post("/api/m/control/pause", json={}, headers=w())).status_code == 200
    assert (await c.post("/api/m/control/pause", json={"x": 1}, headers=w())).status_code == 422


async def test_tailnet_requires_identity_header_blocks_funnel(tailnet: Env) -> None:
    c = tailnet.c
    # ohne Tailscale-User-Login (= öffentlicher Funnel-Verkehr) → abgelehnt, auch die App-Hülle
    assert (await c.get("/m/")).status_code == 403
    assert (await c.get("/m/", headers={"Tailscale-User-Login": "fremd@example.com"})).status_code == 403
    assert (await c.get("/m/", headers={"Tailscale-User-Login": USER.upper()})).status_code == 200
    # anderer *.ts.net-Name als konfiguriert
    assert (await c.get("/m/", headers={"Host": "anderer.tail1234.ts.net", "Tailscale-User-Login": USER})
            ).status_code == 400
    token = await pair(tailnet, ts())
    c.cookies.set(COOKIE, token)
    assert (await c.get("/api/m/status", headers={"Tailscale-User-Login": USER})).status_code == 200
    assert (await c.post("/api/m/control/pause", json={}, headers=w("http://" + TS_HOST, **{
        "Tailscale-User-Login": USER}))).status_code == 403                                     # Origin ohne https
    assert (await c.post("/api/m/control/pause", json={}, headers=ts())).status_code == 200
    assert (await tailnet.auth.devices())[0]["tailscale_login"] == USER


async def test_device_bound_to_tailscale_login(ctx: AppContext) -> None:
    async for e in _env(ctx, Mobile(enabled=True, port=PORT), TS):                 # ohne festen Login
        token = await pair(e, ts("a@example.com"))
        e.c.cookies.set(COOKIE, token)
        assert (await e.c.get("/api/m/status", headers={"Tailscale-User-Login": "a@example.com"})).status_code == 200
        r = await e.c.get("/api/m/status", headers={"Tailscale-User-Login": "b@example.com"})
        assert r.status_code == 403


# ------------------------------------------------------------------------- Aktionen
async def test_only_limited_actions_from_phone(local: Env) -> None:
    c = local.c
    use(local, await pair(local))
    for action in ("unblock_buys", "ack", "live", "shutdown", "kill_switch_ack"):
        r = await c.post(f"/api/m/control/{action}", json={}, headers=w())
        assert r.status_code == 403, action
    assert (await c.post("/api/m/control/block_buys", json={}, headers=w())).status_code == 200
    r = await c.post("/api/m/control/kill_switch", json={"confirmation": "ja"}, headers=w())
    assert r.status_code == 400
    async with local.bot.sessions() as s:
        assert (await state.get_state(s)).kill_switch is False
    assert (await c.post("/api/m/control/kill_switch", json={"confirmation": "stopp"}, headers=w())).status_code == 200
    async with local.bot.sessions() as s:
        st = await state.get_state(s)
    assert st.kill_switch is True and "Handy" in (st.kill_reason or "")
    r = await c.post("/api/m/control/resume", json={}, headers=w())                       # nach Notfall nicht fortsetzbar
    assert r.status_code == 409
    for path in ("/api/m/limits", "/api/m/learning/propose", "/api/m/kill-switch/ack"):
        assert (await c.post(path, json={}, headers=w())).status_code in (404, 405), path


async def test_control_layer_rejects_mobile_actor_for_pc_actions(local: Env) -> None:
    from memebot.runtime.control import Control
    with pytest.raises(PermissionError):
        await Control(local.bot).act("unblock_buys", "mobile")


async def test_approval_decided_from_phone(local: Env) -> None:
    now = local.clock()
    async with local.bot.sessions() as s, s.begin():
        s.add(ApprovalRequest(created_at=now, expires_at=now + timedelta(minutes=10), mint="M" * 32, symbol="WARN",
                              strategy="momentum", strategy_version="1", signal={}, security_class="WARNING",
                              risk_score=40))
    use(local, await pair(local))
    rows = (await local.c.get("/api/m/approvals")).json()
    assert [r["symbol"] for r in rows] == ["WARN"]
    r = await local.c.post(f"/api/m/approvals/{rows[0]['id']}", json={"approve": False}, headers=w())
    assert r.status_code == 200
    async with local.bot.sessions() as s:
        a = await s.get(ApprovalRequest, rows[0]["id"])
    assert a is not None and a.status == "rejected" and a.decided_by == "mobile"
    assert (await local.c.get("/api/m/approvals")).json() == []
    r = await local.c.post(f"/api/m/approvals/{rows[0]['id']}", json={"approve": True}, headers=w())
    assert r.status_code == 409


# ------------------------------------------------------------------------- PC-Dashboard
async def test_desktop_pairing_endpoints(ctx: AppContext) -> None:
    clock = Clock()
    bot = make_bot(ctx, clock, full=True)
    await bot.start()
    base = "http://127.0.0.1:54321"
    sess = Session()
    sess.port = 54321
    hdr = {"X-CSRF-Token": sess.csrf, "Origin": base}
    auth = MobileAuth(Mobile(enabled=True, port=PORT, hostname=TS_HOST), bot.sessions, clock)
    for mobile in (None, auth):
        app = create_app(bot, sess, mobile=mobile)
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url=base) as c:
            c.cookies.set("mb_session", sess.token, domain="127.0.0.1")
            info = (await c.get("/api/mobile")).json()
            assert info["running"] is (mobile is not None) and info["serve_command"].startswith("tailscale serve --bg ")
            r = await c.post("/api/mobile/pairing", json={}, headers=hdr)
            if mobile is None:
                assert r.status_code == 409
                continue
            assert (await c.post("/api/mobile/pairing", json={})).status_code == 403              # CSRF
            d = r.json()
            assert len(d["code"]) == 8 and set(d["code"]) <= set(m.CODE_ALPHABET)
            assert d["url"] == f"https://{TS_HOST}/m/#c={d['code']}"
            assert d["qr"].startswith("data:image/svg+xml")
            await auth.pair(d["code"], "Pixel", None)
            dev = (await c.get("/api/mobile")).json()["devices"][0]
            assert dev["active"]
            assert (await c.post(f"/api/mobile/devices/{dev['id']}/revoke", json={}, headers=hdr)).status_code == 200
            assert (await c.post(f"/api/mobile/devices/{dev['id']}/revoke", json={}, headers=hdr)).status_code == 404
            assert (await c.get("/api/mobile")).json()["devices"][0]["active"] is False


# ------------------------------------------------------------------------- Konfiguration & Server
@pytest.mark.parametrize("host", ["evil.com", "*.ts.net", "pc.ts.net:443", "pc.ts.net/x", "a b.ts.net", "ts.net"])
def test_hostname_must_be_tailnet_name(host: str) -> None:
    with pytest.raises(ValidationError):
        Mobile(hostname=host)


def test_config_normalises_and_defaults_off() -> None:
    c = Mobile(hostname="PC.Tail1234.TS.NET", tailscale_login=" Du@Example.com ")
    assert c.hostname == "pc.tail1234.ts.net" and c.tailscale_login == "du@example.com"
    assert Mobile().enabled is False
    with pytest.raises(ValidationError):
        Mobile(port=80)


async def test_server_binds_loopback_only_and_reports_busy_port(ctx: AppContext) -> None:
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        port = probe.getsockname()[1]
    if port < 1024:
        pytest.skip("kein freier Port")
    bot = make_bot(ctx, Clock(), full=True)
    auth = MobileAuth(Mobile(enabled=True, port=port), bot.sessions, bot.clock)
    srv = MobileServer(bot, auth)
    try:
        assert srv.sock.getsockname() == ("127.0.0.1", port)
        with pytest.raises(OSError):
            MobileServer(bot, auth)
    finally:
        srv.stop()
    assert m.HOST == "127.0.0.1"
