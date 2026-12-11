"""Portfolio-Buchhaltung: Kassenbuch, Bewertung, Kennzahlen für die Risk Engine.

Tages- und Wochengrenzen gelten in deutscher Zeit (Europe/Berlin), die Woche beginnt montags.
Eine Position im Status ``pending`` (Kapital reserviert, Fill läuft) zählt bereits als offen und
mit ihrer geplanten Größe als investiert – so kann parallel nichts überbucht werden.
"""

from __future__ import annotations

from datetime import datetime, timedelta
from decimal import Decimal
from zoneinfo import ZoneInfo

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from memebot.config import AppConfig
from memebot.database import state
from memebot.database.models import EquitySnapshot, LedgerEntry, Position
from memebot.risk.engine import OpenPosition, PortfolioSnapshot
from memebot.scanner.filters import as_utc

BERLIN = ZoneInfo("Europe/Berlin")
OPEN_STATUSES = ("pending", "open")
D0 = Decimal(0)


def dec(x: float | None) -> Decimal:
    return D0 if x is None else Decimal(str(x))


def day_start(now: datetime) -> datetime:
    local = now.astimezone(BERLIN)
    return local.replace(hour=0, minute=0, second=0, microsecond=0)


def week_start(now: datetime) -> datetime:
    d = day_start(now)
    return d - timedelta(days=d.weekday())


def position_value_eur(p: Position, usdc_eur: Decimal) -> Decimal:
    """Marktwert der Restmenge zum letzten Preis (USD≈USDC). Ohne Preis: Einstand (konservativ: 0 bei unsellable)."""
    if p.status == "unsellable":
        return D0
    if p.status == "pending":
        return dec(p.planned_size_eur)
    if p.last_price_usd is None or p.qty_remaining <= 0:
        return dec(p.cost_remaining_eur)
    ui = Decimal(p.qty_remaining) / (Decimal(10) ** p.decimals)
    return ui * dec(p.last_price_usd) * usdc_eur


class Portfolio:
    def __init__(self, config: AppConfig, mode: str = "paper") -> None:
        self.cfg = config
        self.mode = mode

    async def ensure_funded(self, s: AsyncSession, now: datetime) -> None:
        """Paper-Konto einmalig mit dem Handelskapital eröffnen."""
        n = (await s.execute(select(func.count()).select_from(LedgerEntry).where(LedgerEntry.mode == self.mode)))
        if n.scalar_one() == 0:
            s.add(LedgerEntry(ts=now, mode=self.mode, kind="deposit",
                              amount_eur=float(self.cfg.trading.capital.trading_eur), note="Startkapital (Handel)"))
            await s.flush()

    async def cash(self, s: AsyncSession) -> Decimal:
        v = (await s.execute(select(func.coalesce(func.sum(LedgerEntry.amount_eur), 0.0))
                             .where(LedgerEntry.mode == self.mode))).scalar_one()
        return dec(v)

    async def open_positions(self, s: AsyncSession) -> list[Position]:
        return list((await s.execute(
            select(Position).where(Position.mode == self.mode, Position.status.in_(OPEN_STATUSES))
        )).scalars().all())

    async def realized_total(self, s: AsyncSession) -> Decimal:
        v = (await s.execute(select(func.coalesce(func.sum(Position.realized_pnl_eur), 0.0))
                             .where(Position.mode == self.mode))).scalar_one()
        return dec(v)

    async def equity(self, s: AsyncSession, usdc_eur: Decimal) -> tuple[Decimal, Decimal, Decimal]:
        """(freies Kapital, Positionswert, Kontowert auf Basis des Startkapitals)."""
        cash = await self.cash(s)
        pos = await self.open_positions(s)
        unsellable = (await s.execute(select(Position).where(
            Position.mode == self.mode, Position.status == "unsellable"))).scalars().all()
        pending = sum((dec(p.planned_size_eur) for p in pos if p.status == "pending"), D0)
        value = sum((position_value_eur(p, usdc_eur) for p in [*pos, *unsellable]), D0)
        reserve = self.cfg.trading.capital.start_eur - self.cfg.trading.capital.trading_eur
        # pending: Kapital ist reserviert, aber noch nicht vom Kassenbuch abgebucht
        return cash - pending, value, cash + value - pending + reserve

    async def _equity_at(self, s: AsyncSession, since: datetime, fallback: Decimal) -> Decimal:
        row = (await s.execute(select(EquitySnapshot.equity_eur).where(
            EquitySnapshot.mode == self.mode, EquitySnapshot.ts >= since).order_by(EquitySnapshot.ts).limit(1)
        )).scalar_one_or_none()
        return dec(row) if row is not None else fallback

    async def record_equity(self, s: AsyncSession, now: datetime, usdc_eur: Decimal) -> Decimal:
        cash, value, eq = await self.equity(s, usdc_eur)
        s.add(EquitySnapshot(ts=now, mode=self.mode, cash_eur=float(cash), positions_eur=float(value),
                             equity_eur=float(eq), realized_total_eur=float(await self.realized_total(s))))
        return eq

    async def loss_stats(self, s: AsyncSession, now: datetime) -> tuple[int, datetime | None, int]:
        closed = (await s.execute(select(Position).where(
            Position.mode == self.mode, Position.status.in_(("closed", "unsellable")),
            Position.closed_at.is_not(None)).order_by(Position.closed_at.desc()).limit(50)
        )).scalars().all()
        consecutive = 0
        last_loss: datetime | None = None
        for p in closed:
            if p.realized_pnl_eur < 0:
                consecutive += 1
                if last_loss is None and p.closed_at is not None:
                    last_loss = as_utc(p.closed_at)
            else:
                break
        today = day_start(now)
        losses_today = sum(1 for p in closed if p.realized_pnl_eur < 0 and p.closed_at and as_utc(p.closed_at) >= today)
        return consecutive, last_loss, losses_today

    async def snapshot(self, s: AsyncSession, now: datetime, usdc_eur: Decimal) -> PortfolioSnapshot:
        await self.ensure_funded(s, now)
        cash, _, eq = await self.equity(s, usdc_eur)
        positions = await self.open_positions(s)
        opens = tuple(
            OpenPosition(p.mint, dec(p.planned_size_eur) if p.status == "pending" else dec(p.cost_remaining_eur),
                         D0 if p.status == "pending" else position_value_eur(p, usdc_eur) - dec(p.cost_remaining_eur))
            for p in positions
        )
        realized = await self.realized_total(s)
        consecutive, last_loss, losses_today = await self.loss_stats(s, now)
        st = await state.get_state(s)
        return PortfolioSnapshot(
            now=now, start_eur=self.cfg.trading.capital.start_eur, trading_eur=self.cfg.trading.capital.trading_eur,
            cash_free_eur=cash, realized_total_eur=realized, positions=opens,
            day_start_equity=await self._equity_at(s, day_start(now), eq),
            week_start_equity=await self._equity_at(s, week_start(now), eq),
            consecutive_losses=consecutive, last_loss_at=last_loss, losses_today=losses_today,
            can_open_positions=st.can_open_positions,
            session_end_at=as_utc(st.session_end_at) if st.session_end_at else None,
        )
