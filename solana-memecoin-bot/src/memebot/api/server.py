"""Lokale Dashboard-API.

Sicherheit (Plan 8, Entscheidung E8):
- lauscht ausschließlich auf 127.0.0.1 (fest im Code), Zufallsport;
- Sitzungstoken (zufällig je Start): einmalig über ``/?t=…`` → HttpOnly-Cookie (SameSite=Strict);
- jede API-Anfrage braucht das Cookie; schreibende Anfragen zusätzlich den CSRF-Header;
- Host-Header-Prüfung gegen DNS-Rebinding, Origin-Prüfung für POST und WebSocket;
- keine Endpunkte für Live-Modus, Limits, Wallets oder Transfers.
"""

from __future__ import annotations

import asyncio
import contextlib
import hmac
import secrets
import socket
from collections.abc import Awaitable, Callable, Iterator
from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path
from typing import Any

import segno
import structlog
import uvicorn
from fastapi import FastAPI, HTTPException, Request, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse, JSONResponse, RedirectResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict

from memebot.api import queries as q
from memebot.api.mobile import MobileAuth
from memebot.runtime.control import ACTIONS, Control
from memebot.runtime.orchestrator import Bot
from memebot.tax.export import export_csv

log = structlog.get_logger(__name__)
HOST = "127.0.0.1"
WEB_DIR = Path(__file__).resolve().parent.parent / "web"
COOKIE = "mb_session"


class _In(BaseModel):
    model_config = ConfigDict(extra="forbid")


class ActionIn(_In):
    reason: str = ""


class AckIn(_In):
    confirmation: str


class ApprovalIn(_In):
    approve: bool


class VersionIn(_In):
    version: str
    confirmation: str = ""


class ShutdownIn(_In):
    choice: str            # sell_all | leave
    confirmation: str = ""


class Session:
    def __init__(self) -> None:
        self.token = secrets.token_urlsafe(32)
        self.csrf = secrets.token_urlsafe(32)
        self.port = 0

    def origin_ok(self, origin: str | None) -> bool:
        return origin in (None, f"http://{HOST}:{self.port}", f"http://localhost:{self.port}")

    def host_ok(self, host: str | None) -> bool:
        return host in (f"{HOST}:{self.port}", f"localhost:{self.port}")


def create_app(bot: Bot, sess: Session, *, on_exit: Callable[[], Awaitable[None]] | None = None,
               mobile: MobileAuth | None = None) -> FastAPI:
    app = FastAPI(title="memebot", docs_url=None, redoc_url=None, openapi_url=None)
    control = Control(bot)

    async def rates() -> Decimal | None:
        try:
            return (await bot.engine.rates.get())[1]
        except Exception as e:  # noqa: BLE001 – Dashboard zeigt den Fehler an
            log.warning("dashboard_rates_failed", error=str(e))
            return None

    @app.middleware("http")
    async def guard(request: Request, call_next: Callable[[Request], Awaitable[Response]]) -> Response:
        if not sess.host_ok(request.headers.get("host")):
            return JSONResponse({"detail": "Host nicht erlaubt"}, status_code=400)
        path = request.url.path
        if path.startswith("/api/"):
            if not hmac.compare_digest(request.cookies.get(COOKIE, ""), sess.token):
                return JSONResponse({"detail": "nicht angemeldet"}, status_code=401)
            if request.method not in ("GET", "HEAD"):
                if not sess.origin_ok(request.headers.get("origin")):
                    return JSONResponse({"detail": "Origin nicht erlaubt"}, status_code=403)
                if not hmac.compare_digest(request.headers.get("x-csrf-token", ""), sess.csrf):
                    return JSONResponse({"detail": "CSRF-Token fehlt"}, status_code=403)
        resp = await call_next(request)
        resp.headers["X-Frame-Options"] = "DENY"
        resp.headers["X-Content-Type-Options"] = "nosniff"
        resp.headers["Referrer-Policy"] = "no-referrer"
        resp.headers["Content-Security-Policy"] = ("default-src 'self'; script-src 'self'; style-src 'self'; "
                                                   "img-src 'self' data:; connect-src 'self' ws://127.0.0.1:* "
                                                   "ws://localhost:*; frame-ancestors 'none'")
        resp.headers["Cache-Control"] = "no-store"
        return resp

    @app.get("/")
    async def index(request: Request, t: str | None = None) -> Response:
        if t is not None:
            if not hmac.compare_digest(t, sess.token):
                raise HTTPException(401, "ungültiges Token")
            r = RedirectResponse("/", status_code=303)
            r.set_cookie(COOKIE, sess.token, httponly=True, samesite="strict", secure=False, path="/")
            return r
        if not hmac.compare_digest(request.cookies.get(COOKIE, ""), sess.token):
            return Response("Bitte das Dashboard über die App öffnen.", status_code=401, media_type="text/plain")
        return FileResponse(WEB_DIR / "index.html")

    app.mount("/static", StaticFiles(directory=WEB_DIR / "static"), name="static")

    @app.get("/api/session")
    async def session_info() -> dict[str, Any]:
        return {"csrf": sess.csrf, "mode": bot.engine.executor.mode, "started_at": q._iso(bot.started_at)}

    @app.get("/api/overview")
    async def overview() -> dict[str, Any]:
        u = await rates()
        async with bot.sessions() as s:
            out = await q.overview(s, bot.engine.portfolio, u, bot.clock())
        out["regime"] = bot.engine.regime
        out["regime_reasons"] = bot.scoring.last_reading.reasons if bot.scoring.last_reading else []
        out["loops"] = {k: {"runs": h.runs, "errors": h.errors, "last_ok": q._iso(h.last_ok),
                            "last_error": h.last_error} for k, h in bot.health.items()}
        out["events"] = [e.to_json() for e in reversed(bot.bus.recent[-30:])]
        return out

    @app.get("/api/scanner")
    async def scanner() -> list[dict[str, Any]]:
        async with bot.sessions() as s:
            return await q.scanner(s)

    @app.get("/api/positions")
    async def positions(status: str = "open") -> list[dict[str, Any]]:
        u = await rates()
        async with bot.sessions() as s:
            return await q.positions(s, status, u)

    @app.get("/api/trades/{pos_id}")
    async def trade(pos_id: int) -> dict[str, Any]:
        async with bot.sessions() as s:
            d = await q.trade_detail(s, pos_id)
        if d is None:
            raise HTTPException(404, "Trade nicht gefunden")
        return d

    @app.get("/api/analytics")
    async def analytics() -> dict[str, Any]:
        async with bot.sessions() as s:
            return await q.analytics(s, float(bot.config.trading.capital.trading_eur), bot.engine.executor.mode)

    @app.get("/api/security")
    async def security() -> list[dict[str, Any]]:
        async with bot.sessions() as s:
            return await q.security(s)

    @app.get("/api/approvals")
    async def approvals() -> list[dict[str, Any]]:
        async with bot.sessions() as s:
            return await q.approvals(s)

    @app.get("/api/risk-decisions")
    async def risk_decisions() -> list[dict[str, Any]]:
        async with bot.sessions() as s:
            return await q.risk_decisions(s)

    @app.get("/api/strategies")
    async def strategies() -> dict[str, Any]:
        async with bot.sessions() as s:
            return await q.strategies(s)

    @app.get("/api/incidents")
    async def incidents() -> dict[str, Any]:
        async with bot.sessions() as s:
            return await q.incidents(s)

    @app.get("/api/limits")
    async def limits() -> dict[str, Any]:
        from memebot.config import hard_limits as hl
        r = bot.config.risk
        return {"konfiguration": r.model_dump(mode="json"),
                "harte_grenzen": {k: str(v) for k, v in hl.ALL.items() if not isinstance(v, frozenset)},
                "hinweis": "Limits werden nur in den YAML-Dateien geändert (strenger als die harten Grenzen)."}

    @app.get("/api/export/tax.csv")
    async def tax(mode: str | None = None, year: int | None = None) -> Response:
        if mode not in (None, "paper", "live"):
            raise HTTPException(400, "mode muss paper oder live sein")
        csv_text = await export_csv(bot.sessions, mode, year)
        name = f"steuer_{mode or 'alle'}_{year or 'alle'}_{datetime.now(UTC):%Y%m%d}.csv"
        return Response(csv_text, media_type="text/csv; charset=utf-8",
                        headers={"Content-Disposition": f'attachment; filename="{name}"'})

    @app.post("/api/control/{action}")
    async def act(action: str, body: ActionIn) -> dict[str, Any]:
        if action not in ACTIONS:
            raise HTTPException(404, "unbekannte Aktion")
        try:
            return await control.act(action, "user", body.reason)
        except PermissionError as e:
            raise HTTPException(409, str(e)) from None

    @app.post("/api/kill-switch/ack")
    async def ack(body: AckIn) -> dict[str, Any]:
        try:
            return await control.acknowledge_kill_switch(body.confirmation)
        except PermissionError as e:
            raise HTTPException(409, str(e)) from None

    @app.post("/api/approvals/{req_id}")
    async def decide(req_id: int, body: ApprovalIn) -> dict[str, Any]:
        try:
            return await control.decide_approval(req_id, body.approve, "user")
        except ValueError as e:
            raise HTTPException(409, str(e)) from None

    # ---------------------------------------------------------------- Handy koppeln (nur am PC)
    @app.get("/api/mobile")
    async def mobile_info() -> dict[str, Any]:
        cfg = mobile.cfg if mobile else bot.config.trading.mobile
        return {"enabled": cfg.enabled, "running": mobile is not None, "port": cfg.port, "hostname": cfg.hostname,
                "tailscale_login": cfg.tailscale_login, "serve_command": f"tailscale serve --bg {cfg.port}",
                "devices": await mobile.devices() if mobile else []}

    @app.post("/api/mobile/pairing")
    async def mobile_pairing(body: ActionIn) -> dict[str, Any]:
        if mobile is None:
            raise HTTPException(409, "Handy-App ist nicht aktiv (mobile.enabled in trading.yaml)")
        code, ttl = mobile.new_pairing()
        host = mobile.cfg.hostname
        url = f"https://{host}/m/#c={code}" if host else None
        qr = segno.make(url, error="m").svg_data_uri(scale=6, border=2) if url else None
        return {"code": code, "expires_sec": ttl, "url": url, "qr": qr}

    @app.post("/api/mobile/devices/{device_id}/revoke")
    async def mobile_revoke(device_id: int, body: ActionIn) -> dict[str, Any]:
        if mobile is None or not await mobile.revoke(device_id):
            raise HTTPException(404, "Gerät nicht gefunden oder bereits entfernt")
        return {"ok": True}

    @app.get("/api/smart-money")
    async def smart() -> dict[str, Any]:
        async with bot.sessions() as s:
            return await q.smart_money(s)

    learn_task: dict[str, Any] = {"task": None, "result": None, "error": None}

    @app.get("/api/learning")
    async def learning() -> dict[str, Any]:
        if bot.learning is None:
            raise HTTPException(503, "Lernsystem nicht aktiv")
        async with bot.sessions() as s:
            versions = (await q.strategies(s))["versions"]
        t = learn_task["task"]
        return {"health": await bot.learning.health(), "fehler": await bot.learning.error_summary(),
                "versions": versions, "active": {st.name: st.version for st in bot.strategies},
                "lernlauf": {"laeuft": bool(t and not t.done()), "ergebnis": learn_task["result"],
                             "fehler": learn_task["error"]},
                "bestaetigung": "VERSION AKTIVIEREN"}

    @app.get("/api/learning/shadow")
    async def shadow() -> list[dict[str, Any]]:
        if bot.learning is None:
            raise HTTPException(503, "Lernsystem nicht aktiv")
        return await bot.learning.shadow_status()

    @app.post("/api/learning/propose")
    async def propose(body: ActionIn) -> dict[str, Any]:
        if bot.learning is None:
            raise HTTPException(503, "Lernsystem nicht aktiv")
        t = learn_task["task"]
        if t is not None and not t.done():
            return {"status": "läuft bereits"}
        learning_svc = bot.learning

        async def job() -> None:
            try:
                learn_task["result"], learn_task["error"] = await learning_svc.propose(), None
            except Exception as e:  # noqa: BLE001 – im Dashboard sichtbar
                learn_task["error"] = f"{type(e).__name__}: {e}"
                log.error("learning_failed", error=learn_task["error"])
        learn_task["task"] = asyncio.create_task(job())
        return {"status": "gestartet"}

    @app.post("/api/learning/approve")
    async def approve(body: VersionIn) -> dict[str, Any]:
        if bot.learning is None:
            raise HTTPException(503, "Lernsystem nicht aktiv")
        try:
            res = await bot.learning.approve(body.version, body.confirmation)
        except PermissionError as e:
            raise HTTPException(409, str(e)) from None
        await bot.reload_strategies()
        return res

    @app.post("/api/learning/rollback")
    async def rollback(body: VersionIn) -> dict[str, Any]:
        if bot.learning is None:
            raise HTTPException(503, "Lernsystem nicht aktiv")
        try:
            res = await bot.learning.rollback(body.version, body.confirmation)
        except PermissionError as e:
            raise HTTPException(409, str(e)) from None
        await bot.reload_strategies()
        return res

    @app.post("/api/learning/reject")
    async def reject(body: VersionIn) -> dict[str, Any]:
        if bot.learning is None:
            raise HTTPException(503, "Lernsystem nicht aktiv")
        try:
            await bot.learning.reject(body.version)
        except PermissionError as e:
            raise HTTPException(409, str(e)) from None
        return {"rejected": body.version}

    @app.get("/api/shutdown")
    async def shutdown_info() -> dict[str, Any]:
        u = await rates()
        async with bot.sessions() as s:
            open_ = await q.positions(s, "open", u)
        return {"open_positions": open_, "confirmation_text": "UNGESCHUETZT OFFEN LASSEN"}

    @app.post("/api/shutdown")
    async def shutdown(body: ShutdownIn) -> dict[str, Any]:
        if body.choice not in ("sell_all", "leave", "none"):
            raise HTTPException(400, "Auswahl ungültig")
        try:
            res = await bot.shutdown(body.choice, body.confirmation)
        except (PermissionError, ValueError) as e:
            raise HTTPException(409, str(e)) from None
        if on_exit is not None:
            asyncio.get_running_loop().call_later(0.5, lambda: asyncio.ensure_future(on_exit()))
        return res

    @app.websocket("/ws")
    async def ws(websocket: WebSocket) -> None:
        if (not sess.host_ok(websocket.headers.get("host")) or not sess.origin_ok(websocket.headers.get("origin"))
                or not hmac.compare_digest(websocket.cookies.get(COOKIE, ""), sess.token)):
            await websocket.close(code=4401)
            return
        await websocket.accept()
        qe = bot.bus.subscribe()
        try:
            while True:
                ev = await qe.get()
                await websocket.send_json(ev.to_json())
        except (WebSocketDisconnect, RuntimeError):
            pass
        finally:
            bot.bus.unsubscribe(qe)

    return app


class _Server(uvicorn.Server):
    """Ohne eigene Signal-Handler: Beenden steuert die Sitzung (Option A), nicht uvicorn."""

    def install_signal_handlers(self) -> None:  # ältere uvicorn-Versionen
        return None

    @contextlib.contextmanager
    def capture_signals(self) -> Iterator[None]:  # neuere uvicorn-Versionen
        yield


def bind_socket() -> socket.socket:
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.bind((HOST, 0))
    return sock


class DashboardServer:
    """uvicorn auf einem vorab gebundenen Socket (Zufallsport auf 127.0.0.1)."""

    def __init__(self, bot: Bot, *, on_exit: Callable[[], Awaitable[None]] | None = None,
                 mobile: MobileAuth | None = None) -> None:
        self.sess = Session()
        self.sock = bind_socket()
        self.sess.port = self.sock.getsockname()[1]
        self.app = create_app(bot, self.sess, on_exit=on_exit, mobile=mobile)
        cfg = uvicorn.Config(self.app, log_level="warning", access_log=False, lifespan="off")
        self.server = _Server(cfg)

    @property
    def url(self) -> str:
        return f"http://{HOST}:{self.sess.port}/?t={self.sess.token}"

    async def serve(self) -> None:
        await self.server.serve(sockets=[self.sock])

    def stop(self) -> None:
        self.server.should_exit = True
        with contextlib.suppress(OSError):
            self.sock.close()
