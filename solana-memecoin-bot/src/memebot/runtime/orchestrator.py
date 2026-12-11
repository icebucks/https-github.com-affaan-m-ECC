"""Orchestrator für den Sitzungsbetrieb: läuft, solange die App offen ist (Entscheidung E8).

Ablauf beim Start: Recovery → Handel freigeben (außer Notfall-Stopp aktiv) → Schleifen:
Scanner (Entdeckung + Recorder), Sicherheitsprüfungen, Scoring/Regime/Strategien, Positionsüberwachung,
Freigabe-Queue. Jede Schleife fängt ihre Fehler, protokolliert sie und meldet sie – nichts wird
stillschweigend verschluckt, eine fehlerhafte Schleife hält die anderen (v. a. die Überwachung) nicht an.

Ein Sprachmodell ist nirgends beteiligt. Käufe laufen ausschließlich über ``TradingEngine.try_entry``
und damit über die Risk Engine.
"""

from __future__ import annotations

import asyncio
import contextlib
from collections.abc import AsyncIterator, Awaitable, Callable, Sequence
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import structlog
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from memebot.config import hard_limits as hl
from memebot.config.models import AppConfig
from memebot.database import state
from memebot.database.models import ApprovalRequest, AuditLog, MarketSnapshot, Order, Position, Token
from memebot.execution.reconcile import Reconciler, StatusReader, recover_live_orders
from memebot.market_data.pumpportal import PumpEvent
from memebot.runtime.approvals import Approvals, signal_from_json
from memebot.runtime.events import Event, EventBus
from memebot.scanner.filters import as_utc
from memebot.scanner.service import Clock, Scanner, utc_now
from memebot.scoring.service import ScoringService
from memebot.security.service import SecurityService
from memebot.strategies.bars import BAR, Bar, Tick, to_bars
from memebot.strategies.base import Context, Strategy
from memebot.trading.engine import EntrySignal, TradingEngine

if TYPE_CHECKING:
    from memebot.analysis.service import TradeAnalyzer
    from memebot.learning.service import LearningService
    from memebot.smartmoney.service import SmartMoneyService

log = structlog.get_logger(__name__)


@dataclass
class LoopHealth:
    runs: int = 0
    errors: int = 0
    last_ok: datetime | None = None
    last_error: str | None = None
    last_incident_at: datetime | None = None
    last_error_at: datetime | None = None

    @property
    def failing(self) -> bool:
        """Letzter Lauf war ein Fehler."""
        return self.last_error_at is not None and (self.last_ok is None or self.last_ok < self.last_error_at)


@dataclass
class Bot:
    config: AppConfig
    sessions: Any
    scanner: Scanner
    security: SecurityService
    scoring: ScoringService
    engine: TradingEngine
    strategies: Sequence[Strategy]
    bus: EventBus = field(default_factory=EventBus)
    clock: Clock = utc_now
    pump_events: AsyncIterator[PumpEvent] | None = None
    smart: SmartMoneyService | None = None
    analyzer: TradeAnalyzer | None = None
    learning: LearningService | None = None
    reconciler: Reconciler | None = None          # nur live
    live_chain: StatusReader | None = None        # nur live: Signaturstatus für die Recovery

    def __post_init__(self) -> None:
        self.approvals = Approvals(self.sessions)
        self.health: dict[str, LoopHealth] = {}
        self._stop = asyncio.Event()
        self._tasks: list[asyncio.Task[None]] = []
        self.started_at: datetime | None = None
        self._kill_seen = False
        self._health_seen: dict[str, str] = {}

    # ------------------------------------------------------------------ Start / Stop
    async def _unclear_live_orders(self, s: AsyncSession) -> bool:
        """Gibt es eine unklare Live-Order (STUCK), die neuer ist als deine letzte Kauf-Freigabe?"""
        stuck = (await s.execute(select(func.max(Order.updated_at)).where(
            Order.mode == "live", Order.state == "STUCK"))).scalar_one_or_none()
        if stuck is None:
            return False
        ok = (await s.execute(select(func.max(AuditLog.ts)).where(
            AuditLog.actor == "user", AuditLog.action == "buys_unblocked"))).scalar_one_or_none()
        return ok is None or as_utc(ok) < as_utc(stuck)

    async def start(self) -> dict[str, int]:
        rec = await self.engine.recover()
        async with self.sessions() as s, s.begin():
            st = await state.get_state(s)
            if st.buys_blocked and not st.kill_switch and not await self._unclear_live_orders(s):
                await state.set_buys_blocked(s, False, actor="system", reason="neue Sitzung")
            if not st.kill_switch:
                await state.set_trading_enabled(s, True, actor="system")
            self._kill_seen = st.kill_switch
        if self.live_chain is not None:
            rec = {**rec, **{f"live_{k}": v for k, v in (await recover_live_orders(
                self.sessions, self.live_chain, self.clock)).items()}}
        self.started_at = self.clock()
        msg = "Sitzung gestartet (Paper)" if self.engine.executor.mode == "paper" else "Sitzung gestartet"
        if self._kill_seen:
            msg += " – Notfall-Stopp aktiv, keine Käufe bis zur Bestätigung"
        self.bus.publish(Event("status", msg, {"recovery": rec}))
        return rec

    def stop(self) -> None:
        self._stop.set()

    async def run(self) -> None:
        rt, sc = self.config.trading.runtime, self.config.trading.scanner
        loops: list[tuple[str, float, Callable[[], Awaitable[Any]]]] = [
            ("monitor", rt.monitor_sec, self.monitor_tick),
            ("approvals", 5, self.approval_tick),
            ("security", rt.security_loop_sec, self.security_tick),
            ("scoring", rt.scoring_loop_sec, self.scoring_tick),
            ("recorder", 15, self.scanner.record_cycle),
            ("gecko", sc.geckoterminal_poll_sec, self.scanner.poll_new_pools),
            ("profiles", sc.dexscreener_profiles_poll_sec, self.scanner.poll_profiles),
            ("status", rt.status_every_min * 60, self.status_tick),
        ]
        if self.smart is not None:
            loops.append(("wallets", rt.wallet_loop_sec, self.wallet_tick))
        if self.reconciler is not None:
            loops.append(("reconcile", 60, self.reconciler.tick))
        if self.analyzer is not None or self.learning is not None:
            loops.append(("analysis", rt.analysis_loop_sec, self.analysis_tick))
        self._tasks = [asyncio.create_task(self._loop(n, sec, fn), name=n) for n, sec, fn in loops]
        if self.pump_events is not None:
            self._tasks.append(asyncio.create_task(self._consume(self.pump_events), name="pumpportal"))
        try:
            await self._stop.wait()
        finally:
            for t in self._tasks:
                t.cancel()
            for t in self._tasks:
                with contextlib.suppress(asyncio.CancelledError):
                    await t

    async def _loop(self, name: str, seconds: float, fn: Callable[[], Awaitable[Any]]) -> None:
        h = self.health.setdefault(name, LoopHealth())
        while not self._stop.is_set():
            try:
                await fn()
                h.runs += 1
                h.last_ok = self.clock()
            except asyncio.CancelledError:
                raise
            except Exception as e:  # noqa: BLE001 – wird protokolliert, gemeldet und gezählt
                h.errors += 1
                h.last_error = f"{type(e).__name__}: {e}"
                log.error("loop_failed", loop=name, error=h.last_error)
                now = self.clock()
                h.last_error_at = now
                if h.last_incident_at is None or now - h.last_incident_at > timedelta(minutes=10):
                    h.last_incident_at = now
                    async with self.sessions() as s, s.begin():
                        await state.record_incident(s, "warning", f"loop_{name}_failed", h.last_error[:500])
                    self.bus.publish(Event("incident", f"Fehler in {name}: {h.last_error[:200]}"))
            with contextlib.suppress(TimeoutError):
                await asyncio.wait_for(self._stop.wait(), timeout=seconds)

    async def _consume(self, events: AsyncIterator[PumpEvent]) -> None:
        async for ev in events:
            if self._stop.is_set():
                return
            try:
                await self.scanner.handle_pump_event(ev)
            except Exception as e:  # noqa: BLE001
                log.error("pump_event_failed", error=str(e))

    # ------------------------------------------------------------------ Schleifen
    async def security_tick(self) -> int:
        async with self.sessions() as s:
            open_mints = [p.mint for p in await self.engine.portfolio.open_positions(s)]
            before = {t.mint: t.security_class for t in (await s.execute(
                select(Token).where(Token.mint.in_(open_mints)))).scalars()}
        due = await self.security.due(extra_mints=open_mints)
        due = open_mints + [m for m in due if m not in open_mints]           # offene Positionen zuerst
        n = 0
        for mint in due[: self.config.trading.runtime.security_max_per_loop]:
            rep = await self.security.check(mint)
            n += 1
            if mint in before and rep.classification != before[mint] and rep.classification == "DANGEROUS":
                self.bus.publish(Event("security", f"Sicherheitsalarm für offene Position {mint[:6]}…: "
                                       "DANGEROUS – Ausstieg wird versucht", {"mint": mint}))
        return n

    async def scoring_tick(self) -> list[EntrySignal]:
        scored = await self.scoring.score_all()
        old = self.engine.regime
        self.engine.regime = await self.scoring.update_regime(scored)
        if self.engine.regime != old:
            self.bus.publish(Event("regime", f"Marktregime: {old} → {self.engine.regime}"))
        return await self.signal_tick()

    async def signal_tick(self) -> list[EntrySignal]:
        """Strategien auf allen Kandidaten. SAFE → Kauf über die Risk Engine, WARNING → Freigabe-Queue."""
        now = self.clock()
        async with self.sessions() as s:
            st = await state.get_state(s)
            if not st.can_open_positions:
                return []
            cands = list((await s.execute(select(Token).where(Token.status == "candidate"))).scalars())
            held = {p.mint for p in await self.engine.portfolio.open_positions(s)}
        out: list[EntrySignal] = []
        for tok in cands:
            if tok.mint in held or tok.security_class not in ("SAFE", "WARNING"):
                continue
            sig = await self.signal_for(tok, now)
            if sig is None:
                continue
            out.append(sig)
            if tok.security_class == "SAFE":
                res = await self.engine.try_entry(sig)
                if res.ok:
                    self.bus.publish(Event("buy", f"Kauf {tok.symbol or tok.mint[:6]} ({sig.strategy}), "
                                           f"{res.decision.size_eur if res.decision else '?'} €",
                                           {"mint": tok.mint, "position_id": res.position_id}))
            elif tok.risk_score is not None and tok.risk_score <= hl.MANUAL_APPROVAL_MAX_RISK_SCORE:
                req = await self.approvals.request(sig, tok, now)
                if req is not None:
                    self.bus.publish(Event("approval_request",
                                           f"Freigabe nötig: {tok.symbol or tok.mint[:6]} ({sig.strategy}), "
                                           f"WARNING, Risk {tok.risk_score}, verfällt in "
                                           f"{hl.MANUAL_APPROVAL_TTL_MIN} min", {"id": req.id, "mint": tok.mint}))
        return out

    async def bars_for(self, mint: str, now: datetime) -> list[Bar]:
        since = now - timedelta(hours=self.config.trading.runtime.strategy_history_hours)
        async with self.sessions() as s:
            rows = (await s.execute(select(MarketSnapshot).where(
                MarketSnapshot.mint == mint, MarketSnapshot.ts >= since).order_by(MarketSnapshot.ts))).scalars()
            ticks = [Tick(as_utc(r.ts), r.price_usd, r.vol_m5, r.buys_m5, r.sells_m5, r.liquidity_usd,
                          tuple(r.quality_flags or ())) for r in rows]
        bars = to_bars(ticks)
        if bars and bars[-1].ts + BAR > now:          # laufende Kerze nicht verwenden (wie im Backtest)
            bars = bars[:-1]
        return bars

    async def signal_for(self, tok: Token, now: datetime) -> EntrySignal | None:
        bars = await self.bars_for(tok.mint, now)
        if not bars:
            return None
        ctx = Context(score=tok.last_score, data_quality=tok.last_data_quality, flags=bars[-1].flags)
        for strat in self.strategies:
            sig = strat.evaluate(bars, ctx)
            if sig is not None:
                return EntrySignal(tok.mint, sig.strategy, sig.version, Decimal(str(round(sig.expected_reward_pct, 4))),
                                   None if sig.atr_pct is None else Decimal(str(round(sig.atr_pct, 4))),
                                   dict(sig.reason))
        return None

    async def monitor_tick(self) -> list[tuple[int, str]]:
        done = await self.engine.manage()
        for pos_id, reason in done:
            async with self.sessions() as s:
                p = await s.get(Position, pos_id)
            name = (p.symbol or p.mint[:6]) if p else str(pos_id)
            pnl = f", Ergebnis {p.realized_pnl_eur:+.2f} €" if p and p.status != "open" else ""
            self.bus.publish(Event("sell", f"Verkauf {name}: {reason}{pnl}", {"position_id": pos_id}))
        async with self.sessions() as s:
            st = await state.get_state(s)
        if st.kill_switch and not self._kill_seen:
            self.bus.publish(Event("kill_switch", f"NOTFALL-STOPP: {st.kill_reason}. Keine neuen Käufe, "
                                   "offene Positionen werden weiter überwacht."))
        self._kill_seen = st.kill_switch
        return done

    async def approval_tick(self) -> int:
        now = self.clock()
        await self.approvals.expire(now)
        async with self.sessions() as s:
            approved = list((await s.execute(select(ApprovalRequest).where(
                ApprovalRequest.status == "approved"))).scalars())
        for r in approved:
            res = await self.engine.try_entry(signal_from_json(r.signal), manual_approval=True)
            if res.ok:
                await self.approvals.mark(r.id, "executed", res.position_id)
                self.bus.publish(Event("buy", f"Kauf nach Freigabe: {r.symbol or r.mint[:6]}",
                                       {"position_id": res.position_id}))
            else:
                why = "; ".join(res.decision.reasons) if res.decision and res.decision.reasons else res.error
                await self.approvals.mark(r.id, "failed", note=str(why)[:500])
                self.bus.publish(Event("approval_decided", f"Freigegebener Kauf abgelehnt: {why}"))
        return len(approved)

    async def wallet_tick(self) -> int:
        assert self.smart is not None
        added = await self.smart.poll()
        await self.smart.recompute()
        return added

    async def analysis_tick(self) -> None:
        if self.analyzer is not None:
            await self.analyzer.run()
        if self.learning is not None:
            for h in await self.learning.health():
                key = f"{h['strategy']}:{h['version']}"
                if h["status"] in ("warnung", "degradiert") and self._health_seen.get(key) != h["status"]:
                    self.bus.publish(Event("incident", f"Strategie {h['strategy']} ({h['version']}): {h['status']} – "
                                           + "; ".join(h["reasons"]) + ". Prüfen im Bereich „Lernen“."))
                self._health_seen[key] = h["status"]

    async def reload_strategies(self) -> None:
        from memebot.strategies.registry import active_strategies
        enabled: dict[str, bool] = {k: v.enabled for k, v in self.config.strategies.strategies.items()}
        self.strategies = await active_strategies(self.sessions, enabled)
        self.bus.publish(Event("status", "Aktive Strategie-Versionen: "
                               + ", ".join(f"{s.name} {s.version}" for s in self.strategies)))

    async def status_tick(self) -> None:
        if self.started_at is None or self.clock() - self.started_at < timedelta(minutes=1):
            return
        _, usdc_eur = await self.engine.rates.get()
        async with self.sessions() as s:
            cash, value, equity = await self.engine.portfolio.equity(s, usdc_eur)
            n = len(await self.engine.portfolio.open_positions(s))
        self.bus.publish(Event("status", f"Status: Kapital {equity:.2f} €, {n} offene Position(en), "
                               f"Regime {self.engine.regime}"))

    # ------------------------------------------------------------------ Beenden (Option A)
    async def open_positions(self) -> list[Position]:
        return await self.engine.begin_shutdown()

    async def shutdown(self, choice: str, confirmation: str = "") -> dict[str, Any]:
        """``sell_all``: alle normal verkaufen. ``leave``: ungeschützt offen lassen (Bestätigungstext nötig).
        ``none``: nur erlaubt, wenn keine Position offen ist."""
        open_ = await self.engine.begin_shutdown()
        left: list[int] = []
        if open_:
            if choice == "sell_all":
                left = await self.engine.sell_all()
            elif choice == "leave":
                await self.engine.leave_unprotected(confirmation)
            else:
                raise ValueError("Es gibt offene Positionen – bitte „Alle verkaufen“ oder „Ungeschützt offen "
                                 "lassen“ wählen")
        self.bus.publish(Event("shutdown", "Sitzung beendet" + (f", {len(left)} nicht verkauft" if left else "")))
        self.stop()
        return {"open_before": len(open_), "not_sold": left}
