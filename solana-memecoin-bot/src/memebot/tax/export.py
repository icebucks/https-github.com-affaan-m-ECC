"""CSV-Export aller Veräußerungen nach FIFO (Plan 7.11).

Hinweis (keine Steuerberatung): Private Veräußerungsgeschäfte mit Haltedauer bis zu einem Jahr sind
nach § 23 EStG steuerpflichtig; Freigrenze 1.000 € pro Jahr (seit 2024). Jeder Swap ist ein Tausch.
Bitte das Ergebnis von einer Steuerberatung prüfen lassen.

Vereinfachung, die im Export ausdrücklich steht: USDC wird als Zahlungsmittel zum EUR-Kurs im
Zeitpunkt behandelt; Kursdifferenzen von USDC selbst werden nicht als eigene Veräußerung ausgewiesen.
"""

from __future__ import annotations

import csv
import io
from collections import defaultdict, deque
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from memebot.database.models import Order, Position
from memebot.scanner.filters import as_utc

D0 = Decimal(0)
Q2 = Decimal("0.01")

HEADER = ["Datum Veräußerung", "Token", "Mint", "Menge", "Erwerbsdatum", "Haltedauer Tage", "Anschaffungskosten EUR",
          "Veräußerungserlös EUR", "Gewinn/Verlust EUR", "Innerhalb 1 Jahr", "Gebühren im Erlös EUR", "Modus",
          "Signatur", "Hinweis"]


@dataclass(frozen=True)
class TaxEvent:
    ts: datetime
    mint: str
    symbol: str | None
    side: str              # buy | sell | unsellable | failed_fee
    qty: Decimal           # UI-Einheiten
    eur: Decimal           # buy: Kosten inkl. Gebühr; sell: Erlös nach Gebühr; failed_fee: Gebühr
    fee: Decimal
    mode: str
    signature: str | None = None


@dataclass(frozen=True)
class TaxRow:
    sold_at: datetime
    symbol: str | None
    mint: str
    qty: Decimal
    acquired_at: datetime | None
    cost: Decimal
    proceeds: Decimal
    fee: Decimal
    mode: str
    signature: str | None
    note: str = ""

    @property
    def gain(self) -> Decimal:
        return self.proceeds - self.cost

    @property
    def holding_days(self) -> int | None:
        return None if self.acquired_at is None else (self.sold_at - self.acquired_at).days

    @property
    def within_year(self) -> bool:
        d = self.holding_days
        return d is not None and d <= 365


@dataclass
class _Lot:
    ts: datetime
    qty: Decimal
    cost: Decimal


def fifo(events: Iterable[TaxEvent]) -> list[TaxRow]:
    lots: dict[str, deque[_Lot]] = defaultdict(deque)
    rows: list[TaxRow] = []
    for ev in sorted(events, key=lambda e: (e.ts, 0 if e.side == "buy" else 1)):
        if ev.side == "buy":
            lots[ev.mint].append(_Lot(ev.ts, ev.qty, ev.eur))
            continue
        if ev.side == "failed_fee":
            rows.append(TaxRow(ev.ts, ev.symbol, ev.mint, D0, None, ev.eur, D0, ev.eur, ev.mode, ev.signature,
                               "Gebühr einer gescheiterten Transaktion (Abzugsfähigkeit mit Steuerberatung klären)"))
            continue
        remaining = ev.qty
        q = lots[ev.mint]
        if ev.side == "unsellable":
            for lot in list(q):
                rows.append(TaxRow(ev.ts, ev.symbol, ev.mint, lot.qty, lot.ts, lot.cost, D0, D0, ev.mode, None,
                                   "nicht verkaufbar – keine Veräußerung; Behandlung mit Steuerberatung klären"))
            q.clear()
            continue
        eur_left, fee_left = ev.eur, ev.fee           # letzte Teilzeile erhält den Rest -> Summe exakt
        while remaining > 0 and q:
            lot = q[0]
            take = min(lot.qty, remaining)
            last = take == remaining
            proceeds = eur_left if last else ev.eur * take / ev.qty
            fee = fee_left if last else ev.fee * take / ev.qty
            cost = lot.cost if take == lot.qty else lot.cost * take / lot.qty
            rows.append(TaxRow(ev.ts, ev.symbol, ev.mint, take, lot.ts, cost, proceeds, fee, ev.mode, ev.signature))
            lot.qty -= take
            lot.cost -= cost
            remaining -= take
            eur_left -= proceeds
            fee_left -= fee
            if lot.qty <= 0:
                q.popleft()
        if remaining > 0:
            rows.append(TaxRow(ev.ts, ev.symbol, ev.mint, remaining, None, D0, eur_left, fee_left,
                               ev.mode, ev.signature, "kein Erwerb gefunden – Daten prüfen"))
    return rows


def to_csv(rows: Sequence[TaxRow]) -> str:
    """Semikolon-getrennt mit deutschem Dezimalkomma (öffnet direkt in Excel DE)."""
    def n(x: Decimal, q: Decimal = Q2) -> str:
        return str(x.quantize(q)).replace(".", ",")

    buf = io.StringIO()
    w = csv.writer(buf, delimiter=";", lineterminator="\r\n")
    w.writerow(HEADER)
    for r in rows:
        w.writerow([
            r.sold_at.strftime("%Y-%m-%d %H:%M:%S"), r.symbol or "", r.mint, n(r.qty, Decimal("0.000001")),
            r.acquired_at.strftime("%Y-%m-%d %H:%M:%S") if r.acquired_at else "",
            "" if r.holding_days is None else r.holding_days, n(r.cost), n(r.proceeds), n(r.gain),
            "ja" if r.within_year else ("nein" if r.acquired_at else ""), n(r.fee), r.mode, r.signature or "", r.note,
        ])
    total = sum((r.gain for r in rows if r.within_year), D0)
    w.writerow([])
    w.writerow(["Summe Gewinn/Verlust innerhalb 1 Jahr (alle Zeilen)", "", "", "", "", "", "", "", n(total)])
    w.writerow(["Hinweis: keine Steuerberatung. § 23 EStG, Freigrenze 1.000 €/Jahr (seit 2024). USDC als "
                "Zahlungsmittel zum EUR-Kurs behandelt. Paper-Trades sind keine echten Geschäfte."])
    return "﻿" + buf.getvalue()


async def load_events(sessions: async_sessionmaker[AsyncSession], mode: str | None = None) -> list[TaxEvent]:
    async with sessions() as s:
        pos = {p.id: p for p in (await s.execute(select(Position))).scalars()}
        q = select(Order).order_by(Order.updated_at)
        if mode:
            q = q.where(Order.mode == mode)
        orders = list((await s.execute(q)).scalars())
    out: list[TaxEvent] = []
    for o in orders:
        p = pos.get(o.position_id)
        if p is None:
            continue
        ts = as_utc(o.updated_at)
        scale = Decimal(10) ** p.decimals
        fee = Decimal(str(o.fee_eur or 0))
        if o.state == "RECONCILED" and o.value_eur is not None:
            if o.side == "buy" and o.actual_out_raw:
                out.append(TaxEvent(ts, p.mint, p.symbol, "buy", Decimal(o.actual_out_raw) / scale,
                                    Decimal(str(o.value_eur)) + fee, fee, o.mode, o.signature))
            elif o.side == "sell" and o.actual_in_raw:
                out.append(TaxEvent(ts, p.mint, p.symbol, "sell", Decimal(o.actual_in_raw) / scale,
                                    Decimal(str(o.value_eur)) - fee, fee, o.mode, o.signature))
        elif o.state == "FAILED" and fee > 0:
            out.append(TaxEvent(ts, p.mint, p.symbol, "failed_fee", D0, fee, fee, o.mode, o.signature))
    for p in pos.values():
        if p.status == "unsellable" and p.closed_at is not None and (mode is None or p.mode == mode):
            out.append(TaxEvent(as_utc(p.closed_at), p.mint, p.symbol, "unsellable", D0, D0, D0, p.mode))
    return out


async def export_csv(sessions: async_sessionmaker[AsyncSession], mode: str | None = None,
                     year: int | None = None) -> str:
    rows = fifo(await load_events(sessions, mode))
    # Erwerbe aus Vorjahren werden für FIFO gebraucht – gefiltert wird erst auf die Veräußerungen.
    if year is not None:
        rows = [r for r in rows if r.sold_at.year == year]
    return to_csv(rows)
