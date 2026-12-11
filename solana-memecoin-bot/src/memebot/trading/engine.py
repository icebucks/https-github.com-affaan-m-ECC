"""Handels-Engine: verbindet Signal → Risk Engine → Ausführung → Position → Exit Engine.

Kaufablauf:
1. Kontext laden (Sicherheit, Score/Datenqualität, Regime, Liquidität, Volatilität).
2. In EINER Transaktion mit Schreibsperre (BEGIN IMMEDIATE): Portfolio-Schnappschuss, Risk Engine,
   Entscheidung protokollieren und bei Freigabe Position (pending) + Order anlegen. Damit kann
   paralleles Bewerten nie mehr Kapital reservieren als vorhanden.
3. Fill über den Executor (Paper: zweite Quote nach Latenz). Danach Buchung der TATSÄCHLICHEN Werte.

Verkäufe kommen ausschließlich aus der Exit Engine oder dem Sitzungsende (Option A).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from decimal import Decimal
from typing import Any, Protocol

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from memebot.config import AppConfig
from memebot.database import state
from memebot.database.engine import immediate_transaction
from memebot.database.models import (
    LedgerEntry,
    MarketSnapshot,
    Order,
    Position,
    RiskDecisionRow,
    Token,
)
from memebot.execution.orders import create_order, transition
from memebot.execution.paper import USDC_MINT, EurRates, Fill
from memebot.exits.engine import MarketView, PositionState, decide, initial_stop_pct
from memebot.market_data.http import ApiError
from memebot.monitoring.logging import get_logger
from memebot.portfolio.manager import Portfolio, dec
from memebot.risk.engine import Decision, OrderIntent, evaluate, loss_limit_breach
from memebot.scanner.filters import as_utc, best_pair
from memebot.scanner.service import Clock, PairSource, utc_now
from memebot.scoring.regime import RegimeName, max_positions, size_factor

log = get_logger("trading")
USDC_DECIMALS = 6
D0 = Decimal(0)


class Executor(Protocol):
    mode: str

    async def swap(self, input_mint: str, output_mint: str, amount_raw: int) -> Fill: ...


@dataclass(frozen=True)
class EntrySignal:
    """Einstiegssignal einer Strategie. Strategien liefern nur Signale – sie können nicht ausführen."""

    mint: str
    strategy: str
    strategy_version: str
    expected_reward_pct: Decimal
    atr_pct: Decimal | None
    reason: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class EntryResult:
    ok: bool
    position_id: int | None
    decision: Decision | None
    error: str | None = None


class TradingEngine:
    def __init__(
        self, config: AppConfig, sessions: async_sessionmaker[AsyncSession], *,
        executor: Executor, rates: EurRates, pairs: PairSource, clock: Clock = utc_now,
    ) -> None:
        self.cfg = config
        self.sessions = sessions
        self.executor = executor
        self.rates = rates
        self.pairs = pairs
        self.clock = clock
        self.portfolio = Portfolio(config, executor.mode)
        self.regime: RegimeName = "RISK_OFF"     # bis zur ersten Messung keine Käufe

    # ------------------------------------------------------------------ Kontext
    async def _latest_snapshot(self, s: AsyncSession, mint: str) -> MarketSnapshot | None:
        return (await s.execute(select(MarketSnapshot).where(MarketSnapshot.mint == mint)
                                .order_by(MarketSnapshot.ts.desc()).limit(1))).scalar_one_or_none()

    def liquidity_cap_eur(self, liquidity_usd: float | None, usdc_eur: Decimal) -> Decimal | None:
        """Constant-Product-Näherung: Preiswirkung ≈ Größe / (Liquidität/2) → Größe ≤ Limit × Liquidität / 2."""
        if liquidity_usd is None or liquidity_usd <= 0:
            return None
        impact = self.cfg.risk.execution.max_price_impact_pct / 100
        return (dec(liquidity_usd) / 2 * impact * usdc_eur).quantize(Decimal("0.01"))

    # ------------------------------------------------------------------ Kauf
    async def try_entry(self, sig: EntrySignal, *, manual_approval: bool = False) -> EntryResult:
        now = self.clock()
        sol_eur, usdc_eur = await self.rates.get()
        async with self.sessions() as s:
            tok = await s.get(Token, sig.mint)
            snap = await self._latest_snapshot(s, sig.mint)
        if tok is None or snap is None or tok.decimals is None:
            return EntryResult(False, None, None, "token_daten_unvollstaendig")
        rt = dec(tok.roundtrip_loss_pct) if tok.roundtrip_loss_pct is not None else None
        if rt is None:
            return EntryResult(False, None, None, "roundtrip_unbekannt")
        cost_pct = max(D0, rt)
        stop_pct = initial_stop_pct(sig.atr_pct, self.cfg.risk.stop_loss, self.cfg.risk.exits)
        intent = OrderIntent(
            mint=sig.mint, strategy=sig.strategy, security_class=tok.security_class or "UNKNOWN",
            risk_score=tok.risk_score if tok.risk_score is not None else 100,
            data_quality=dec(tok.last_data_quality), stop_pct=stop_pct, roundtrip_cost_pct=cost_pct,
            expected_reward_pct=sig.expected_reward_pct,
            liquidity_cap_eur=self.liquidity_cap_eur(snap.liquidity_usd, usdc_eur),
            manual_approval=manual_approval,
        )
        rcfg = self.cfg.strategies.regime
        async with immediate_transaction(self.sessions) as s:
            pf = await self.portfolio.snapshot(s, now, usdc_eur)
            d = evaluate(intent, pf, self.cfg.risk, regime_factor=size_factor(self.regime, rcfg),
                         regime_max_positions=max_positions(self.regime, rcfg, self.cfg.risk.max_open_positions),
                         buy_stop_before_end=_minutes(self.cfg.trading.session.buy_stop_before_end_min))
            s.add(RiskDecisionRow(ts=now, mint=sig.mint, strategy=sig.strategy, approved=d.approved,
                                  size_eur=float(d.size_eur), reasons=d.reasons,
                                  detail={"limits": d.limits, "regime": self.regime, "stop_pct": str(stop_pct)}))
            if d.kill_switch:
                await state.trigger_kill_switch(s, d.kill_switch, actor="risk_engine")
            if not d.approved:
                return EntryResult(False, None, d, "risk_abgelehnt")
            pos = Position(
                mint=sig.mint, symbol=tok.symbol, mode=self.executor.mode, status="pending", strategy=sig.strategy,
                strategy_version=sig.strategy_version, opened_at=now, decimals=tok.decimals, qty_initial=0,
                qty_remaining=0, planned_size_eur=float(d.size_eur), risk_eur=float(d.risk_eur),
                stop_pct=float(stop_pct), atr_pct=float(sig.atr_pct or 0), roundtrip_cost_pct=float(cost_pct),
                regime_at_entry=self.regime, cost_eur=0.0, cost_remaining_eur=0.0, proceeds_eur=0.0, fees_eur=0.0,
                realized_pnl_eur=0.0, tp_stage=0, trailing_active=False, mae_pct=0.0, mfe_pct=0.0,
                entry_context={
                    "signal": sig.reason, "score": tok.last_score, "data_quality": tok.last_data_quality,
                    "security_class": tok.security_class, "risk_score": tok.risk_score,
                    "risk": d.limits, "expected_reward_pct": str(sig.expected_reward_pct),
                    "manual_approval": manual_approval,
                },
            )
            s.add(pos)
            await s.flush()
            usdc_raw = int(d.size_eur / usdc_eur * (10 ** USDC_DECIMALS))
            order = await create_order(s, key=f"pos{pos.id}:entry", position_id=pos.id, mint=sig.mint, side="buy",
                                       stage="entry", mode=self.executor.mode, amount_in_raw=usdc_raw, now=now)
            assert order is not None
            await transition(s, order, "RISK_APPROVED", now, size_eur=str(d.size_eur))
            pos_id, order_id = pos.id, order.id

        fill = await self._swap(USDC_MINT, sig.mint, usdc_raw)
        await self._book_entry(pos_id, order_id, fill, snap.price_usd)
        return EntryResult(fill.ok, pos_id, d, fill.error)

    async def _swap(self, inp: str, out: str, amount: int) -> Fill:
        try:
            return await self.executor.swap(inp, out, amount)
        except (ApiError, ValueError) as e:
            return Fill(False, error=f"ausfuehrung_fehlgeschlagen: {e}")

    async def _confirm_order(self, s: AsyncSession, order: Order, fill: Fill, now: datetime) -> None:
        """QUOTED → CONFIRMED. Paper direkt, live über SIGNED → SUBMITTED (mit Signatur)."""
        await transition(s, order, "VALIDATED", now)
        if fill.signature is not None:
            order.signature = fill.signature
            await transition(s, order, "SIGNED", now)
            await transition(s, order, "SUBMITTED", now, signature=fill.signature)
        await transition(s, order, "CONFIRMED", now)

    async def _fail_order(self, s: AsyncSession, order: Order, fill: Fill, now: datetime) -> bool:
        """Fehlschlag buchen. True = Ausgang unklar (gesendet, aber nicht bestätigt) → STUCK, Käufe gesperrt."""
        if fill.signature is None:
            await transition(s, order, "FAILED", now, error=fill.error)
            return False
        order.signature = fill.signature
        for st in ("QUOTED", "VALIDATED", "SIGNED"):
            await transition(s, order, st, now)
        await transition(s, order, "SUBMITTED", now, signature=fill.signature)
        if (fill.error or "").startswith("tx_failed"):
            await transition(s, order, "FAILED", now, error=fill.error)
            return False
        await transition(s, order, "EXPIRED", now, error=fill.error)
        await transition(s, order, "STUCK", now)
        await state.record_incident(s, "critical", "order_unklar",
                                    f"Order {order.id} ({fill.signature}): {fill.error} – Wallet prüfen")
        st_ = await state.get_state(s)
        if not st_.buys_blocked:
            await state.set_buys_blocked(s, True, actor="system", reason=f"Order {order.id} unklar")
        return True

    async def _book_entry(self, pos_id: int, order_id: int, fill: Fill, market_price_usd: float | None) -> None:
        now = self.clock()
        async with self.sessions() as s, s.begin():
            pos = await s.get(Position, pos_id)
            order = await s.get(Order, order_id)
            assert pos is not None and order is not None
            order.quote, order.usdc_eur, order.sol_eur = fill.quote, float(fill.usdc_eur), float(fill.sol_eur)
            if not fill.ok:
                stuck = await self._fail_order(s, order, fill, now)
                order.error, order.fee_eur = fill.error, float(fill.fee_eur)
                pos.status, pos.closed_at, pos.exit_reason = "failed", now, (
                    "unklar_manuell_pruefen" if stuck else f"kauf_fehlgeschlagen:{fill.error}")
                if fill.fee_eur > 0:
                    s.add(LedgerEntry(ts=now, mode=pos.mode, kind="fee", amount_eur=-float(fill.fee_eur),
                                      position_id=pos.id, order_id=order.id, note=fill.error))
                    pos.fees_eur = float(fill.fee_eur)
                    pos.realized_pnl_eur = -float(fill.fee_eur)
                log.warning("entry_failed", mint=pos.mint, error=fill.error)
                return
            spent_eur = Decimal(fill.in_raw) / (10 ** USDC_DECIMALS) * fill.usdc_eur
            tokens_ui = Decimal(fill.out_raw) / (Decimal(10) ** pos.decimals)
            entry_usd = (Decimal(fill.in_raw) / (10 ** USDC_DECIMALS)) / tokens_ui
            dev = self.cfg.risk.execution.max_price_deviation_pct
            await transition(s, order, "QUOTED", now)
            if fill.signature is None and market_price_usd and abs(entry_usd / dec(market_price_usd) - 1) * 100 > dev:
                # Fill weicht zu stark vom unabhängigen Marktpreis ab -> wie eine abgelehnte Validierung
                await transition(s, order, "REJECTED", now, reason="preisabweichung",
                                 fill_price=str(entry_usd), market=market_price_usd)
                pos.status, pos.closed_at, pos.exit_reason = "failed", now, "preisabweichung"
                return
            await self._confirm_order(s, order, fill, now)
            order.actual_in_raw, order.actual_out_raw = fill.in_raw, fill.out_raw
            order.fee_eur, order.value_eur = float(fill.fee_eur), float(spent_eur)
            cost = spent_eur + fill.fee_eur
            s.add(LedgerEntry(ts=now, mode=pos.mode, kind="buy", amount_eur=-float(spent_eur), position_id=pos.id,
                              order_id=order.id))
            s.add(LedgerEntry(ts=now, mode=pos.mode, kind="fee", amount_eur=-float(fill.fee_eur), position_id=pos.id,
                              order_id=order.id))
            stop = entry_usd * (1 - dec(pos.stop_pct) / 100)
            pos.status, pos.qty_initial, pos.qty_remaining = "open", fill.out_raw, fill.out_raw
            pos.entry_price_usd, pos.cost_eur, pos.cost_remaining_eur = float(entry_usd), float(cost), float(cost)
            pos.fees_eur, pos.stop_price_usd, pos.high_water_usd = float(fill.fee_eur), float(stop), float(entry_usd)
            pos.last_price_usd, pos.last_price_at, pos.opened_at = float(entry_usd), now, now
            await transition(s, order, "RECONCILED", now)
            log.info("position_opened", mint=pos.mint, size_eur=float(cost), entry_usd=float(entry_usd),
                     stop_usd=float(stop), mode=pos.mode)

    # ------------------------------------------------------------------ Überwachung / Ausstieg
    async def manage(self, extra: dict[str, MarketView] | None = None) -> list[tuple[int, str]]:
        """Ein Monitor-Tick für alle offenen Positionen. Liefert (Position, Verkaufsgrund)."""
        now = self.clock()
        _, usdc_eur = await self.rates.get()
        async with self.sessions() as s:
            positions = [p for p in await self.portfolio.open_positions(s) if p.status == "open"]
        if not positions:
            await self._record_equity_and_limits(now, usdc_eur)
            return []
        pairs = await self.pairs.token_pairs([p.mint for p in positions])
        done: list[tuple[int, str]] = []
        for p in positions:
            snap = best_pair(pairs.get(p.mint, []), self.cfg.trading.scanner.min_filter.quote_mints)
            async with self.sessions() as s:
                tok = await s.get(Token, p.mint)
            mv = (extra or {}).get(p.mint) or MarketView(
                now=now, price=dec(snap.price_usd) if snap and snap.price_usd else None,
                security_alarm=tok.security_class if tok and tok.security_class in ("DANGEROUS",) else None,
                collapsed=bool(tok and tok.collapsed_at and as_utc(tok.collapsed_at) >= as_utc(p.opened_at)),
                score=tok.last_score if tok else None,
                buy_share_h1=_buy_share(snap),
            )
            action = decide(_state(p), mv, self.cfg.risk.exits)
            await self._persist_state(p.id, action.state, mv.price, now)
            if action.sell_qty > 0 and action.reason:
                await self.sell(p.id, action.sell_qty, action.reason)
                done.append((p.id, action.reason))
        await self._record_equity_and_limits(now, usdc_eur)
        return done

    async def _persist_state(self, pos_id: int, st: PositionState, price: Decimal | None, now: datetime) -> None:
        async with self.sessions() as s, s.begin():
            p = await s.get(Position, pos_id)
            if p is None:
                return
            p.stop_price_usd, p.high_water_usd = float(st.stop_price), float(st.high_water)
            p.tp_stage, p.trailing_active = st.tp_stage, st.trailing_active
            if price is not None and p.entry_price_usd:
                p.last_price_usd, p.last_price_at = float(price), now
                chg = float(price / dec(p.entry_price_usd) - 1) * 100
                p.mae_pct, p.mfe_pct = min(p.mae_pct, chg), max(p.mfe_pct, chg)

    async def sell(self, pos_id: int, qty: int, reason: str) -> bool:
        now = self.clock()
        async with self.sessions() as s, s.begin():
            p = await s.get(Position, pos_id)
            if p is None or p.status != "open" or p.qty_remaining <= 0:
                return False
            qty = min(qty, p.qty_remaining)
            n = (await s.execute(
                select(func.count()).select_from(Order).where(Order.position_id == pos_id))).scalar_one()
            order = await create_order(s, key=f"pos{pos_id}:sell:{reason}:{n}", position_id=pos_id, mint=p.mint,
                                       side="sell", stage=reason, mode=p.mode, amount_in_raw=qty, now=now)
            assert order is not None
            await transition(s, order, "RISK_APPROVED", now, reason=reason)
            mint, order_id = p.mint, order.id
        fill = await self._swap(mint, USDC_MINT, qty)
        now = self.clock()
        async with self.sessions() as s, s.begin():
            p = await s.get(Position, pos_id)
            order = await s.get(Order, order_id)
            assert p is not None and order is not None
            order.quote, order.usdc_eur, order.sol_eur = fill.quote, float(fill.usdc_eur), float(fill.sol_eur)
            if not fill.ok:
                await self._fail_order(s, order, fill, now)
                order.error, order.fee_eur = fill.error, float(fill.fee_eur)
                if fill.fee_eur > 0:
                    s.add(LedgerEntry(ts=now, mode=p.mode, kind="fee", amount_eur=-float(fill.fee_eur),
                                      position_id=p.id, order_id=order.id, note=fill.error))
                    p.fees_eur += float(fill.fee_eur)
                    p.realized_pnl_eur -= float(fill.fee_eur)
                if fill.error in ("keine_route", "keine_route_nach_latenz"):
                    # Nicht verkaufbar: als Verlust weiterführen, nicht beschönigen.
                    p.status, p.closed_at, p.exit_reason = "unsellable", now, f"nicht_verkaufbar:{reason}"
                    p.realized_pnl_eur -= p.cost_remaining_eur
                    p.cost_remaining_eur = 0.0
                    await state.record_incident(s, "warning", "position_unsellable", f"{p.mint}: keine Verkaufsroute",
                                                position_id=p.id)
                log.warning("sell_failed", mint=p.mint, error=fill.error, reason=reason)
                return False
            await transition(s, order, "QUOTED", now)
            await self._confirm_order(s, order, fill, now)
            proceeds = Decimal(fill.out_raw) / (10 ** USDC_DECIMALS) * fill.usdc_eur
            share = Decimal(qty) / Decimal(p.qty_remaining)
            cost_part = dec(p.cost_remaining_eur) * share
            net = proceeds - fill.fee_eur
            order.actual_in_raw, order.actual_out_raw = qty, fill.out_raw
            order.fee_eur, order.value_eur = float(fill.fee_eur), float(proceeds)
            s.add(LedgerEntry(ts=now, mode=p.mode, kind="sell", amount_eur=float(proceeds), position_id=p.id,
                              order_id=order.id, note=reason))
            s.add(LedgerEntry(ts=now, mode=p.mode, kind="fee", amount_eur=-float(fill.fee_eur), position_id=p.id,
                              order_id=order.id))
            p.qty_remaining -= qty
            p.cost_remaining_eur = float(dec(p.cost_remaining_eur) - cost_part)
            p.proceeds_eur += float(net)
            p.fees_eur += float(fill.fee_eur)
            p.realized_pnl_eur += float(net - cost_part)
            if p.qty_remaining == 0:
                p.status, p.closed_at, p.exit_reason, p.cost_remaining_eur = "closed", now, reason, 0.0
            await transition(s, order, "RECONCILED", now)
            log.info("position_sell", mint=p.mint, reason=reason, qty=qty, proceeds_eur=float(net),
                     pnl_eur=float(net - cost_part), closed=p.status == "closed")
        return True

    async def _record_equity_and_limits(self, now: datetime, usdc_eur: Decimal) -> None:
        async with immediate_transaction(self.sessions) as s:
            await self.portfolio.ensure_funded(s, now)
            await self.portfolio.record_equity(s, now, usdc_eur)
            snap = await self.portfolio.snapshot(s, now, usdc_eur)
            breach = loss_limit_breach(snap, self.cfg.risk)
            st = await state.get_state(s)
            if breach and not st.kill_switch:
                await state.trigger_kill_switch(s, breach, actor="risk_engine")
                log.error("loss_limit_kill_switch", reason=breach)

    # ------------------------------------------------------------------ Recovery beim Start
    async def recover(self) -> dict[str, int]:
        """Paper-Recovery nach Absturz: halb fertige Orders und Reservierungen auflösen.

        Paper-Orders ohne Abschluss wurden nie gebucht -> FAILED, reservierte Positionen -> failed.
        Live-Orders (M10) werden über Signatur und Blockhöhe aufgelöst, nicht hier.
        """
        now = self.clock()
        n_orders = n_pos = 0
        async with immediate_transaction(self.sessions) as s:
            orders = (await s.execute(select(Order).where(
                Order.mode == "paper", Order.state.not_in(("RECONCILED", "REJECTED", "FAILED", "EXPIRED", "STUCK")))
            )).scalars().all()
            for o in orders:
                o.error = "abgebrochen (Neustart)"
                if o.state == "CONFIRMED":
                    # Fill war bestätigt, Buchung fehlt: im Paper-Modus nicht rekonstruierbar -> Vorfall
                    await state.record_incident(s, "warning", "recovery_confirmed_unbooked", f"Order {o.id}")
                    continue
                await transition(s, o, "FAILED", now, reason="recovery")
                n_orders += 1
            pend = (await s.execute(select(Position).where(
                Position.mode == "paper", Position.status == "pending"))).scalars().all()
            for p in pend:
                p.status, p.closed_at, p.exit_reason = "failed", now, "abgebrochen (Neustart)"
                n_pos += 1
            if n_orders or n_pos:
                await state.audit(s, "system", "recovery", orders=n_orders, positions=n_pos)
        return {"orders": n_orders, "positions": n_pos}

    # ------------------------------------------------------------------ Sitzungsende (Option A)
    async def begin_shutdown(self) -> list[Position]:
        """Schritt 1: Käufe sofort blockieren. Liefert die offenen Positionen."""
        async with self.sessions() as s, s.begin():
            st = await state.get_state(s)
            if not st.buys_blocked and not st.kill_switch:
                await state.set_buys_blocked(s, True, actor="user", reason="App wird beendet")
            return [p for p in await self.portfolio.open_positions(s)]

    async def sell_all(self, reason: str = "sitzungsende") -> list[int]:
        """„Alle verkaufen und beenden“: normale, abgesicherte Verkäufe. Liefert nicht verkaufte Positionen."""
        async with self.sessions() as s:
            positions = [p for p in await self.portfolio.open_positions(s) if p.status == "open"]
        left: list[int] = []
        for p in positions:
            if not await self.sell(p.id, p.qty_remaining, reason):
                async with self.sessions() as s:
                    again = await s.get(Position, p.id)
                if again is not None and again.status == "open":
                    left.append(p.id)
        return left

    async def leave_unprotected(self, confirmation: str) -> None:
        """„Ungeschützt offen lassen“ – nur mit ausdrücklicher Bestätigung, wird protokolliert."""
        if confirmation != "UNGESCHUETZT OFFEN LASSEN":
            raise PermissionError("Bestätigungstext stimmt nicht")
        async with self.sessions() as s, s.begin():
            open_ = await self.portfolio.open_positions(s)
            await state.audit(s, "user", "positions_left_unprotected", positions=[p.id for p in open_],
                              mints=[p.mint for p in open_])
            await state.record_incident(s, "warning", "positions_left_unprotected",
                                        f"{len(open_)} Position(en) beim Beenden ungeschützt offen gelassen")


def _minutes(m: int) -> timedelta:
    return timedelta(minutes=m)


def _buy_share(snap: Any) -> float | None:
    if snap is None:
        return None
    w = snap.windows.get("h1")
    if w is None or w.buys is None or w.sells is None or w.buys + w.sells == 0:
        return None
    return float(w.buys / (w.buys + w.sells))


def _state(p: Position) -> PositionState:
    entry = dec(p.entry_price_usd)
    return PositionState(
        entry_price=entry, stop_price=dec(p.stop_price_usd), high_water=dec(p.high_water_usd or p.entry_price_usd),
        tp_stage=p.tp_stage, trailing_active=p.trailing_active, qty_initial=p.qty_initial,
        qty_remaining=p.qty_remaining, atr_pct=dec(p.atr_pct), roundtrip_cost_pct=dec(p.roundtrip_cost_pct),
        opened_at=as_utc(p.opened_at),
    )

