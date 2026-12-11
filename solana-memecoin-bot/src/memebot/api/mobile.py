"""Handy-App (PWA): eigener, schmaler Server für Überwachung, Freigaben und Notfall-Aktionen.

Sicherheit (verifiziert gegen die Tailscale-Doku, Stand Jan. 2026):
- lauscht ausschließlich auf 127.0.0.1 (fest im Code), fester Port aus der Konfiguration;
- Fernzugriff nur über ``tailscale serve <port>``: nur im eigenen Tailnet, HTTPS mit gültigem Zertifikat.
  Serve setzt ``Tailscale-User-Login`` und entfernt gefälschte Werte; öffentlicher Funnel-Verkehr
  trägt den Header NICHT → jede Anfrage über einen ``*.ts.net``-Namen ohne diesen Header wird
  abgelehnt (schützt vor versehentlicher Veröffentlichung per Funnel);
- optional nur ein bestimmter Tailscale-Nutzer (``mobile.tailscale_login``);
- Kopplung per Einmalcode vom PC-Dashboard (10 Min., ein Versuch-Kontingent, global begrenzt);
- Geräte-Token zufällig (256 Bit), gespeichert nur als SHA-256, HttpOnly + Secure + SameSite=Strict,
  widerrufbar, läuft ab;
- schreibende Anfragen: Origin-Prüfung + eigener Header (keine CORS-Freigaben);
- vom Handy nur: Status lesen, WARNING-Freigaben entscheiden, Pause/Fortsetzen, Käufe sperren,
  Notfall-Stopp (mit Bestätigungswort). Kein Live-Modus, keine Limits, kein Quittieren, kein Beenden.
"""

from __future__ import annotations

import contextlib
import hashlib
import hmac
import secrets
import socket
import time
from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from decimal import Decimal
from pathlib import Path
from typing import Any

import structlog
import uvicorn
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse, RedirectResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select

from memebot.api import queries as q
from memebot.config.models import Mobile
from memebot.database.models import Incident, MobileDevice
from memebot.runtime.control import MOBILE_ACTIONS, Control
from memebot.runtime.orchestrator import Bot
from memebot.scanner.filters import as_utc

log = structlog.get_logger(__name__)
HOST = "127.0.0.1"
WEB_DIR = Path(__file__).resolve().parent.parent / "web" / "mobile"
COOKIE = "mb_device"
CSRF_HEADER = "x-memebot"
TS_LOGIN = "tailscale-user-login"
KILL_CONFIRM = "STOPP"
CODE_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"       # ohne 0/O/1/I
CODE_LEN = 8                                             # 32^8 ≈ 1,1·10^12
MAX_PAIR_FAILURES_PER_HOUR = 10


def _hash(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


@dataclass
class Pairing:
    code: str
    expires: float


@dataclass
class MobileAuth:
    """Kopplungscodes (nur im Speicher, nur diese Sitzung) und Geräteprüfung (Datenbank)."""

    cfg: Mobile
    sessions: Any
    clock: Callable[[], datetime]
    monotonic: Callable[[], float] = time.monotonic
    _pairing: Pairing | None = None
    _failures: list[float] = field(default_factory=list)

    # ---------------------------------------------------------------- Kopplung
    def new_pairing(self) -> tuple[str, float]:
        code = "".join(secrets.choice(CODE_ALPHABET) for _ in range(CODE_LEN))
        self._pairing = Pairing(code, self.monotonic() + self.cfg.pairing_ttl_min * 60)
        return code, self.cfg.pairing_ttl_min * 60

    def _locked(self) -> bool:
        now = self.monotonic()
        self._failures = [t for t in self._failures if now - t < 3600]
        return len(self._failures) >= MAX_PAIR_FAILURES_PER_HOUR

    async def pair(self, code: str, name: str, login: str | None) -> str:
        """Tauscht einen gültigen Code gegen ein Geräte-Token. Code ist danach verbraucht."""
        if self._locked():
            raise PermissionError("Zu viele Fehlversuche – bitte in einer Stunde erneut")
        p = self._pairing
        given = code.strip().upper().replace(" ", "").replace("-", "")
        if p is None or self.monotonic() > p.expires or not hmac.compare_digest(given, p.code):
            self._failures.append(self.monotonic())
            raise PermissionError("Code ungültig oder abgelaufen")
        self._pairing = None                                   # einmalig
        token = secrets.token_urlsafe(32)
        now = self.clock()
        async with self.sessions() as s, s.begin():
            s.add(MobileDevice(name=(name.strip() or "Handy")[:64], token_hash=_hash(token), created_at=now,
                               expires_at=now + timedelta(days=self.cfg.device_days), tailscale_login=login))
        log.info("handy_gekoppelt", name=name[:64])
        return token

    # ---------------------------------------------------------------- Geräte
    async def device(self, token: str | None) -> MobileDevice | None:
        if not token:
            return None
        now = self.clock()
        async with self.sessions() as s, s.begin():
            d: MobileDevice | None = (await s.execute(
                select(MobileDevice).where(MobileDevice.token_hash == _hash(token)))).scalar_one_or_none()
            if d is None or d.revoked_at is not None or as_utc(d.expires_at) <= now:
                return None
            if d.last_seen_at is None or now - as_utc(d.last_seen_at) >= timedelta(minutes=1):
                d.last_seen_at = now                      # höchstens 1 Schreibzugriff/Minute je Gerät
                await s.flush()
            s.expunge(d)
            return d

    async def revoke(self, device_id: int) -> bool:
        async with self.sessions() as s, s.begin():
            d = await s.get(MobileDevice, device_id)
            if d is None or d.revoked_at is not None:
                return False
            d.revoked_at = self.clock()
            return True

    async def devices(self) -> list[dict[str, Any]]:
        now = self.clock()
        async with self.sessions() as s:
            rows = (await s.execute(select(MobileDevice).order_by(MobileDevice.id.desc()))).scalars().all()
        return [{"id": d.id, "name": d.name, "created_at": q._iso(d.created_at),
                 "last_seen_at": q._iso(d.last_seen_at), "expires_at": q._iso(d.expires_at),
                 "tailscale_login": d.tailscale_login,
                 "active": d.revoked_at is None and as_utc(d.expires_at) > now} for d in rows]

    # ---------------------------------------------------------------- Herkunft
    def via_tailscale(self, request: Request) -> bool:
        host = (request.headers.get("host") or "").lower()
        return host.endswith(".ts.net") or TS_LOGIN in request.headers

    def host_ok(self, host: str | None) -> bool:
        h = (host or "").lower()
        if h in (f"{HOST}:{self.cfg.port}", f"localhost:{self.cfg.port}"):
            return True
        name = h.removesuffix(":443")
        return name == self.cfg.hostname if self.cfg.hostname else name.endswith(".ts.net") and ":" not in name

    def login_ok(self, request: Request) -> str | None:
        """Bei Zugriff über Tailscale: Login muss gesetzt sein (kein Funnel) und ggf. passen. ``None`` = abgelehnt."""
        login = (request.headers.get(TS_LOGIN) or "").strip().lower()
        if not login:
            return None
        if self.cfg.tailscale_login and login != self.cfg.tailscale_login:
            return None
        return login

    def origin_ok(self, request: Request) -> bool:
        origin = (request.headers.get("origin") or "").lower()
        if self.via_tailscale(request):
            if not origin.startswith("https://"):
                return False
            name = origin.removeprefix("https://")
            return name == self.cfg.hostname if self.cfg.hostname else name.endswith(".ts.net") and "/" not in name
        return origin in (f"http://{HOST}:{self.cfg.port}", f"http://localhost:{self.cfg.port}")


class _In(BaseModel):
    model_config = ConfigDict(extra="forbid")


class PairIn(_In):
    code: str = Field(max_length=32)
    name: str = Field(default="Handy", max_length=64)


class ApprovalIn(_In):
    approve: bool


class ControlIn(_In):
    confirmation: str = Field(default="", max_length=32)


def create_mobile_app(bot: Bot, auth: MobileAuth) -> FastAPI:
    app = FastAPI(title="memebot-mobile", docs_url=None, redoc_url=None, openapi_url=None)
    control = Control(bot)

    async def rates() -> Decimal | None:
        try:
            return (await bot.engine.rates.get())[1]
        except Exception as e:  # noqa: BLE001 – App zeigt „Kurs fehlt“ an
            log.warning("mobile_rates_failed", error=str(e))
            return None

    def secure(resp: Response, path: str) -> Response:
        resp.headers["X-Frame-Options"] = "DENY"
        resp.headers["X-Content-Type-Options"] = "nosniff"
        resp.headers["Referrer-Policy"] = "no-referrer"
        resp.headers["Content-Security-Policy"] = ("default-src 'self'; script-src 'self'; style-src 'self'; "
                                                   "img-src 'self' data:; connect-src 'self'; "
                                                   "manifest-src 'self'; worker-src 'self'; frame-ancestors 'none'")
        if path.startswith("/api/") or path in ("/", "/sw.js"):
            resp.headers["Cache-Control"] = "no-store"
        return resp

    @app.middleware("http")
    async def guard(request: Request, call_next: Callable[[Request], Awaitable[Response]]) -> Response:
        resp = await _guarded(request, call_next)
        return secure(resp, request.url.path)

    async def _guarded(request: Request, call_next: Callable[[Request], Awaitable[Response]]) -> Response:
        if not auth.host_ok(request.headers.get("host")):
            return JSONResponse({"detail": "Host nicht erlaubt"}, status_code=400)
        login: str | None = ""
        if auth.via_tailscale(request):
            login = auth.login_ok(request)
            if login is None:
                # öffentlich (Funnel) oder falscher Tailscale-Nutzer
                return JSONResponse({"detail": "nur über dein Tailnet erlaubt"}, status_code=403)
        request.state.login = login or None
        path = request.url.path
        if path.startswith("/api/"):
            if request.method not in ("GET", "HEAD"):
                if not auth.origin_ok(request) or request.headers.get(CSRF_HEADER) != "1":
                    return JSONResponse({"detail": "Anfrage nicht erlaubt"}, status_code=403)
            if path != "/api/m/pair":
                dev = await auth.device(request.cookies.get(COOKIE))
                if dev is None:
                    return JSONResponse({"detail": "nicht gekoppelt"}, status_code=401)
                if dev.tailscale_login and login and dev.tailscale_login != login:
                    return JSONResponse({"detail": "anderer Tailscale-Nutzer"}, status_code=403)
                request.state.device = dev
        return await call_next(request)

    # ---------------------------------------------------------------- App-Hülle (ohne Daten)
    @app.get("/")
    async def root() -> Response:
        return RedirectResponse("/m/", status_code=302)

    @app.get("/m/")
    async def shell() -> Response:
        return FileResponse(WEB_DIR / "index.html")

    @app.get("/manifest.webmanifest")
    async def manifest() -> Response:
        return FileResponse(WEB_DIR / "manifest.webmanifest", media_type="application/manifest+json")

    @app.get("/sw.js")
    async def sw() -> Response:
        return FileResponse(WEB_DIR / "sw.js", media_type="text/javascript")

    app.mount("/m/static", StaticFiles(directory=WEB_DIR / "static"), name="mstatic")

    # ---------------------------------------------------------------- Kopplung
    @app.post("/api/m/pair")
    async def pair(body: PairIn, request: Request) -> Response:
        try:
            token = await auth.pair(body.code, body.name, request.state.login)
        except PermissionError as e:
            raise HTTPException(403, str(e)) from None
        r = JSONResponse({"ok": True})
        r.set_cookie(COOKIE, token, httponly=True, secure=True, samesite="strict", path="/",
                     max_age=auth.cfg.device_days * 86400)
        return r

    @app.post("/api/m/logout")
    async def logout(request: Request) -> Response:
        await auth.revoke(request.state.device.id)
        r = JSONResponse({"ok": True})
        r.delete_cookie(COOKIE, path="/")
        return r

    # ---------------------------------------------------------------- Lesen
    @app.get("/api/m/status")
    async def status(request: Request) -> dict[str, Any]:
        u = await rates()
        async with bot.sessions() as s:
            out = await q.overview(s, bot.engine.portfolio, u, bot.clock())
        out["regime"] = bot.engine.regime
        out["started_at"] = q._iso(bot.started_at)
        out["device"] = request.state.device.name
        out["loop_errors"] = sorted(k for k, h in bot.health.items() if h.failing)
        return out

    @app.get("/api/m/approvals")
    async def approvals() -> list[dict[str, Any]]:
        async with bot.sessions() as s:
            return [a for a in await q.approvals(s) if a.get("status") == "pending"]

    @app.get("/api/m/trades")
    async def trades() -> list[dict[str, Any]]:
        u = await rates()
        async with bot.sessions() as s:
            return await q.positions(s, "closed", u, limit=30)

    @app.get("/api/m/events")
    async def events() -> dict[str, Any]:
        since = bot.clock() - timedelta(hours=24)
        async with bot.sessions() as s:
            inc = (await s.execute(select(Incident).where(Incident.ts >= since).order_by(Incident.id.desc())
                                   .limit(30))).scalars().all()
        return {"events": [e.to_json() for e in reversed(bot.bus.recent[-40:])],
                "incidents": [{"ts": q._iso(i.ts), "severity": i.severity, "kind": i.kind, "message": i.message}
                              for i in inc]}

    # ---------------------------------------------------------------- Handeln (eingeschränkt)
    @app.post("/api/m/approvals/{req_id}")
    async def decide(req_id: int, body: ApprovalIn) -> dict[str, Any]:
        try:
            return await control.decide_approval(req_id, body.approve, "mobile")
        except ValueError as e:
            raise HTTPException(409, str(e)) from None

    @app.post("/api/m/control/{action}")
    async def act(action: str, body: ControlIn, request: Request) -> dict[str, Any]:
        if action not in MOBILE_ACTIONS:
            raise HTTPException(403, "Diese Aktion ist nur am PC möglich")
        if action == "kill_switch" and body.confirmation.strip().upper() != KILL_CONFIRM:
            raise HTTPException(400, f"Zur Bestätigung „{KILL_CONFIRM}“ eingeben")
        try:
            return await control.act(action, "mobile", f"vom Handy ({request.state.device.name})")
        except PermissionError as e:
            raise HTTPException(409, str(e)) from None

    return app


class _Server(uvicorn.Server):
    def install_signal_handlers(self) -> None:
        return None

    @contextlib.contextmanager
    def capture_signals(self) -> Any:
        yield


class MobileServer:
    """uvicorn auf 127.0.0.1:<mobile.port>. Wirft ``OSError``, wenn der Port belegt ist."""

    def __init__(self, bot: Bot, auth: MobileAuth) -> None:
        self.auth = auth
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            self.sock.bind((HOST, auth.cfg.port))
        except OSError:
            self.sock.close()
            raise
        self.app = create_mobile_app(bot, auth)
        self.server = _Server(uvicorn.Config(self.app, log_level="warning", access_log=False, lifespan="off",
                                             proxy_headers=False))

    async def serve(self) -> None:
        await self.server.serve(sockets=[self.sock])

    def stop(self) -> None:
        self.server.should_exit = True
        with contextlib.suppress(OSError):
            self.sock.close()
