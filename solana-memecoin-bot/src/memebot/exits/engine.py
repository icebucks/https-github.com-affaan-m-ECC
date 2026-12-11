"""Ausstiegsentscheidungen je Monitor-Tick (reine Funktion).

Reihenfolge: harte Gründe (Sicherheit, Einbruch, Haltedauer) → Stop/Trailing → Teilgewinne →
Momentum-Verfall. Nachkäufe gibt es nicht (``hard_limits.AVERAGING_DOWN_ALLOWED`` = False).
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import datetime, timedelta
from decimal import Decimal

from memebot.config.models import Exits, StopLoss

D0 = Decimal(0)


@dataclass(frozen=True)
class PositionState:
    entry_price: Decimal          # USD je Token (UI-Einheit)
    stop_price: Decimal
    high_water: Decimal
    tp_stage: int                 # 0, 1 (TP1 erledigt), 2 (TP2 erledigt, Trailing aktiv)
    trailing_active: bool
    qty_initial: int
    qty_remaining: int
    atr_pct: Decimal              # Volatilität je 5 min in %
    roundtrip_cost_pct: Decimal
    opened_at: datetime


@dataclass(frozen=True)
class MarketView:
    now: datetime
    price: Decimal | None         # aktueller Preis (None = unbekannt -> keine preisbasierte Aktion)
    security_alarm: str | None = None
    collapsed: bool = False
    score: float | None = None
    buy_share_h1: float | None = None


@dataclass(frozen=True)
class ExitAction:
    sell_qty: int                 # 0 = nichts verkaufen
    reason: str | None
    state: PositionState          # aktualisierter Zustand (Stop, Hoch, Stufe)

    @property
    def sells_all(self) -> bool:
        return self.sell_qty > 0 and self.sell_qty >= self.state.qty_remaining


def initial_stop_pct(atr_pct: Decimal | None, sl: StopLoss, ex: Exits) -> Decimal:
    """ATR-basierter Stop, begrenzt auf [min_pct, max_pct]; ohne ATR der weiteste erlaubte Stop."""
    if sl.method == "fixed" or atr_pct is None or atr_pct <= 0:
        return sl.max_pct
    return min(sl.max_pct, max(sl.min_pct, (atr_pct * ex.atr_stop_mult).quantize(Decimal("0.01"))))


def _part(st: PositionState, pct: Decimal) -> int:
    return min(st.qty_remaining, int(Decimal(st.qty_initial) * pct / 100))


def decide(st: PositionState, mv: MarketView, ex: Exits) -> ExitAction:  # noqa: C901
    def all_(reason: str, s: PositionState = st) -> ExitAction:
        return ExitAction(s.qty_remaining, reason, s)

    if st.qty_remaining <= 0:
        return ExitAction(0, None, st)
    if mv.security_alarm:
        return all_(f"sicherheitsalarm:{mv.security_alarm}")
    if mv.collapsed:
        return all_("liquiditaet_oder_preis_eingebrochen")
    if mv.now - st.opened_at >= timedelta(hours=ex.max_hold_hours):
        return all_("max_haltedauer")
    if mv.price is None:
        return ExitAction(0, None, st)
    p = mv.price

    # Trailing-Stop nachziehen (nur aufwärts)
    s = st
    if p > s.high_water:
        s = replace(s, high_water=p)
    if s.trailing_active:
        dist = min(ex.trailing_max_pct, max(ex.trailing_min_pct, s.atr_pct * ex.trailing_atr_mult))
        trail = s.high_water * (1 - dist / 100)
        if trail > s.stop_price:
            s = replace(s, stop_price=trail)

    if p <= s.stop_price:
        return all_("trailing_stop" if s.trailing_active else ("breakeven_stop" if s.tp_stage else "stop_loss"), s)

    sell = 0
    reason = None
    if s.tp_stage == 0 and p >= s.entry_price * (1 + ex.tp1_pct / 100):
        sell += _part(s, ex.tp1_sell_pct)
        s = replace(s, tp_stage=1)
        reason = "tp1"
        if ex.breakeven_after_tp1:
            be = s.entry_price * (1 + s.roundtrip_cost_pct / 100)
            if be > s.stop_price:
                s = replace(s, stop_price=be)
    if s.tp_stage == 1 and p >= s.entry_price * (1 + ex.tp2_pct / 100):
        sell += min(s.qty_remaining - sell, _part(s, ex.tp2_sell_pct))
        s = replace(s, tp_stage=2, trailing_active=True)
        reason = "tp2" if reason is None else "tp1+tp2"
        dist = min(ex.trailing_max_pct, max(ex.trailing_min_pct, s.atr_pct * ex.trailing_atr_mult))
        trail = s.high_water * (1 - dist / 100)
        if trail > s.stop_price:
            s = replace(s, stop_price=trail)
    if sell:
        return ExitAction(min(sell, s.qty_remaining), reason, s)

    if (mv.score is not None and mv.buy_share_h1 is not None
            and mv.score < ex.momentum_exit_score and Decimal(str(mv.buy_share_h1)) < ex.momentum_exit_buy_share):
        return all_("momentum_verfall", s)
    return ExitAction(0, None, s)
