"""Scanner-Dienst: Entdeckung, Aufzeichnung, Lebenszyklus und Verkaufbarkeitstest.

Lebenszyklus eines Tokens::

    launched ──(Migration / andere Quelle)──► discovered ──(Aktivität)──► tracking ──► candidate
                                                 │                          │  ▲          │
                                                 └──(keine Aktivität)──► ignored  └──────────┘
                                                                            (Filter verletzt)
    tracking/candidate ──(inaktiv / zu alt)──► dropped

Eingebrochene Tokens (Rugpull, -90 %) werden weiter aufgezeichnet, damit Backtests nicht nur die
„Überlebenden“ sehen. Der Scanner erzeugt niemals Transaktionen – Jupiter wird nur nach Quotes
gefragt.
"""

from __future__ import annotations

import asyncio
import contextlib
import time
from collections.abc import AsyncIterator, Callable
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from typing import Any, Protocol

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from memebot.config import AppConfig
from memebot.database.models import MarketSnapshot, Pool, RecorderCycle, Token, TokenEvent
from memebot.market_data.http import ApiError
from memebot.market_data.models import PairSnapshot, SwapQuote
from memebot.market_data.pumpportal import PumpEvent
from memebot.monitoring.logging import get_logger
from memebot.scanner import filters as f

SOL_MINT = "So11111111111111111111111111111111111111112"
LAMPORTS_PER_SOL = 1_000_000_000
ACTIVE = ("discovered", "tracking", "candidate")
SELLABILITY_RECHECK = timedelta(minutes=30)
SOL_PRICE_TTL = timedelta(minutes=5)

log = get_logger("scanner")
Clock = Callable[[], datetime]


def utc_now() -> datetime:
    return datetime.now(UTC)


# ------------------------------------------------------------------ Schnittstellen der Quellen
class PairSource(Protocol):
    async def token_pairs(self, mints: list[str], chain: str = ...) -> dict[str, list[PairSnapshot]]: ...
    async def latest_profiles(self, chain: str = ...) -> list[str]: ...


class PoolSource(Protocol):
    async def new_pools(self, network: str = ..., page: int = ...) -> list[PairSnapshot]: ...


class QuoteSource(Protocol):
    async def quote(self, input_mint: str, output_mint: str, amount_raw: int) -> SwapQuote | None: ...


class PriceSource(Protocol):
    async def eur_prices(self, ids: tuple[str, ...] = ...) -> dict[str, float]: ...


@dataclass
class CycleResult:
    tokens_polled: int = 0
    snapshots_written: int = 0
    errors: int = 0
    transitions: dict[str, int] = field(default_factory=dict)

    def count(self, status: str) -> None:
        self.transitions[status] = self.transitions.get(status, 0) + 1


class Scanner:
    def __init__(
        self,
        config: AppConfig,
        sessions: async_sessionmaker[AsyncSession],
        *,
        pairs: PairSource,
        pools: PoolSource,
        quotes: QuoteSource,
        prices: PriceSource,
        clock: Clock = utc_now,
    ) -> None:
        self.cfg = config.trading.scanner
        self.max_roundtrip_loss = float(config.risk.execution.max_roundtrip_loss_pct)
        self.sessions = sessions
        self.pairs, self.pools, self.quotes, self.prices = pairs, pools, quotes, prices
        self.clock = clock
        self._sol_eur: tuple[float, datetime] | None = None
        self._tracked_count = 0

    # -------------------------------------------------------------- Entdeckung
    async def register_launch(self, ev: PumpEvent) -> bool:
        """Neuer pump.fun-Launch: nur registrieren (Bonding-Curve – keine Liquiditätsdaten)."""
        if ev.kind != "create":
            return False
        async with self.sessions() as s, s.begin():
            if await s.get(Token, ev.mint) is not None:
                return False
            now = self.clock()
            s.add(Token(
                mint=ev.mint, symbol=_short(ev.symbol, 64), name=_short(ev.raw.get("name"), 128),
                first_seen_at=now, first_source="pumpportal", launch_source="pumpfun",
                status="launched", status_changed_at=now,
            ))
            return True

    async def register_discovered(
        self, mint: str, source: str, *, symbol: str | None = None, name: str | None = None,
        pair: PairSnapshot | None = None,
    ) -> bool:
        """Token zur Beobachtung vormerken. ``launched`` wird dabei zu ``discovered`` befördert.

        Gibt True zurück, wenn das Token neu in die Beobachtung aufgenommen wurde.
        """
        now = self.clock()
        async with self.sessions() as s, s.begin():
            tok = await s.get(Token, mint)
            if pair is not None:
                await _upsert_pool(s, pair, source, now)
            if tok is None:
                s.add(Token(
                    mint=mint, symbol=_short(symbol, 64), name=_short(name, 128), first_seen_at=now,
                    first_source=source, status="discovered", status_changed_at=now,
                    pair_created_at=pair.pair_created_at if pair else None,
                ))
                s.add(TokenEvent(mint=mint, ts=now, kind="discovered", data={"source": source}))
                return True
            if tok.status == "launched":
                _transition(s, tok, "discovered", f"entdeckt über {source}", now)
                return True
            return False

    async def handle_pump_event(self, ev: PumpEvent) -> None:
        if ev.kind == "create":
            await self.register_launch(ev)
        elif ev.kind == "migrate":
            await self.register_discovered(ev.mint, "pumpportal_migration", symbol=ev.symbol)
            async with self.sessions() as s, s.begin():
                s.add(TokenEvent(mint=ev.mint, ts=self.clock(), kind="migration",
                                 data={"pool": ev.pool, "signature": ev.signature}))

    async def poll_new_pools(self) -> int:
        new = 0
        for p in await self.pools.new_pools():
            if p.chain == "solana" and await self.register_discovered(
                p.mint, "geckoterminal", symbol=p.symbol, name=p.name, pair=p
            ):
                new += 1
        return new

    async def poll_profiles(self) -> int:
        new = 0
        for mint in await self.pairs.latest_profiles():
            if await self.register_discovered(mint, "dexscreener_profile"):
                new += 1
        return new

    # -------------------------------------------------------------- Aufzeichnung
    def _interval(self, tok: Token, now: datetime) -> timedelta:
        created = tok.pair_created_at
        young = created is not None and now - f.as_utc(created) < timedelta(minutes=self.cfg.young_age_min)
        sec = self.cfg.snapshot_interval_young_sec if young else self.cfg.snapshot_interval_sec
        return timedelta(seconds=sec)

    async def due_tokens(self) -> list[str]:
        now = self.clock()
        async with self.sessions() as s:
            rows = (await s.execute(select(Token).where(Token.status.in_(ACTIVE)))).scalars().all()
        due = [
            t for t in rows
            if t.last_snapshot_at is None or now - f.as_utc(t.last_snapshot_at) >= self._interval(t, now)
        ]
        # Bereits verfolgte Tokens zuerst, dann die ältesten Snapshots.
        never = datetime.min.replace(tzinfo=UTC)
        due.sort(key=lambda t: (
            t.status == "discovered", f.as_utc(t.last_snapshot_at) if t.last_snapshot_at else never,
        ))
        return [t.mint for t in due]

    async def record_cycle(self) -> CycleResult:
        """Ein Aufzeichnungszyklus: fällige Tokens abfragen, Snapshots schreiben, Status pflegen."""
        started = time.monotonic()
        res = CycleResult()
        await self._refresh_tracked_count()
        mints = await self.due_tokens()
        res.tokens_polled = len(mints)
        pairs: dict[str, list[PairSnapshot]] = {}
        if mints:
            try:
                pairs = await self.pairs.token_pairs(mints)
            except ApiError as e:
                res.errors += 1
                log.warning("recorder_fetch_failed", error=str(e), tokens=len(mints))
        for mint in mints if pairs else []:
            try:
                await self._process(mint, pairs.get(mint, []), res)
            except ApiError as e:
                res.errors += 1
                log.warning("recorder_token_failed", mint=mint, error=str(e))
        async with self.sessions() as s, s.begin():
            s.add(RecorderCycle(
                ts=self.clock(), tokens_polled=res.tokens_polled, snapshots_written=res.snapshots_written,
                errors=res.errors, duration_ms=int((time.monotonic() - started) * 1000),
            ))
        return res

    async def _process(self, mint: str, pairs: list[PairSnapshot], res: CycleResult) -> None:
        now = self.clock()
        snap = f.best_pair(pairs, self.cfg.min_filter.quote_mints)
        async with self.sessions() as s, s.begin():
            tok = await s.get(Token, mint)
            if tok is None or tok.status not in ACTIVE:
                return
            tok.last_snapshot_at = now
            if snap is not None:
                await _upsert_pool(s, snap, snap.source, now)
                s.add(_snapshot_row(snap, now))
                res.snapshots_written += 1
                tok.symbol = tok.symbol or _short(snap.symbol, 64)
                tok.name = tok.name or _short(snap.name, 128)
                tok.pair_created_at = tok.pair_created_at or snap.pair_created_at
                if f.is_active_now(snap):
                    tok.last_active_at = now
            new_status = self._lifecycle(s, tok, snap, now)
        if new_status == "check_sellability" and snap is not None:
            await self._check_sellability(mint, snap, res)
        elif new_status:
            res.count(new_status)

    def _lifecycle(self, s: AsyncSession, tok: Token, snap: PairSnapshot | None, now: datetime) -> str | None:
        """Entscheidet den Statusübergang. Gibt den neuen Status zurück (oder eine Aufgabe)."""
        age_seen = now - f.as_utc(tok.first_seen_at)
        last_active = f.as_utc(tok.last_active_at) if tok.last_active_at else f.as_utc(tok.first_seen_at)
        inactive_for = now - last_active
        inactive_limit = timedelta(minutes=self.cfg.drop_after_inactive_min)

        if tok.status == "discovered":
            if snap is not None and f.has_activity(snap, self.cfg.min_activity):
                if self._tracked_count >= self.cfg.max_tracked:
                    return None
                self._tracked_count += 1
                _transition(s, tok, "tracking", "Mindestaktivität erreicht", now)
                return "tracking"
            if age_seen >= inactive_limit:
                _transition(s, tok, "ignored", "keine ausreichende Aktivität", now)
                return "ignored"
            return None

        # tracking / candidate
        if age_seen >= timedelta(hours=self.cfg.max_track_hours):
            _transition(s, tok, "dropped", "maximale Beobachtungsdauer erreicht", now)
            return "dropped"
        if inactive_for >= inactive_limit:
            _transition(s, tok, "dropped", "inaktiv", now)
            return "dropped"
        if snap is None:
            return None

        reason = f.collapse_reason(snap, tok.peak_price_usd, tok.peak_liquidity_usd, self.cfg.collapse)
        if reason and tok.collapsed_at is None:
            tok.collapsed_at = now
            s.add(TokenEvent(mint=tok.mint, ts=now, kind="collapse", data={
                "reason": reason, "price_usd": snap.price_usd, "liquidity_usd": snap.liquidity_usd,
                "peak_price_usd": tok.peak_price_usd, "peak_liquidity_usd": tok.peak_liquidity_usd,
            }))
        if snap.price_usd is not None and snap.price_usd > (tok.peak_price_usd or 0):
            tok.peak_price_usd = snap.price_usd
        if snap.liquidity_usd is not None and snap.liquidity_usd > (tok.peak_liquidity_usd or 0):
            tok.peak_liquidity_usd = snap.liquidity_usd

        flt = f.min_filter(snap, self.cfg.min_filter, now)
        if tok.collapsed_at is not None:
            flt = f.FilterResult(ok=False, reasons=[*flt.reasons, "eingebrochen"])
        if tok.status == "candidate":
            if not flt.ok:
                _transition(s, tok, "tracking", "Mindestfilter verletzt: " + ", ".join(flt.reasons), now)
                return "tracking"
            return None
        if flt.ok:
            checked = tok.sellability_checked_at
            if checked is None or now - f.as_utc(checked) >= SELLABILITY_RECHECK:
                return "check_sellability"
        return None

    async def _sol_eur_price(self) -> float:
        now = self.clock()
        if self._sol_eur and now - self._sol_eur[1] < SOL_PRICE_TTL:
            return self._sol_eur[0]
        price = (await self.prices.eur_prices(("solana",))).get("solana")
        if not price or price <= 0:
            raise ApiError("coingecko", "kein gültiger SOL/EUR-Kurs")
        self._sol_eur = (price, now)
        return price

    async def _check_sellability(self, mint: str, snap: PairSnapshot, res: CycleResult) -> None:
        """Kauf-Quote SOL→Token und Verkaufs-Quote Token→SOL der erhaltenen Menge (nur Quotes)."""
        now = self.clock()
        eur = float(self.cfg.sellability_test_eur)
        lamports = int(Decimal(str(eur / await self._sol_eur_price())) * LAMPORTS_PER_SOL)
        data: dict[str, Any] = {"test_eur": eur, "lamports_in": lamports}
        loss: float | None = None
        buy = await self.quotes.quote(SOL_MINT, mint, lamports)
        if buy is None or buy.out_amount <= 0:
            data["result"] = "keine_kaufroute"
        else:
            sell = await self.quotes.quote(mint, SOL_MINT, buy.out_amount)
            data.update(token_amount=buy.out_amount, buy_impact=buy.price_impact_pct,
                        buy_route=list(buy.route_labels))
            if sell is None or sell.out_amount <= 0:
                data["result"] = "nicht_verkaufbar"
            else:
                loss = f.roundtrip_loss_pct(lamports, sell.out_amount)
                data.update(lamports_back=sell.out_amount, sell_impact=sell.price_impact_pct,
                            sell_route=list(sell.route_labels), roundtrip_loss_pct=round(loss, 4))
                data["result"] = "ok" if loss <= self.max_roundtrip_loss else "verlust_zu_hoch"
                if loss < 0:
                    # Rückweg liefert mehr als eingesetzt: Quotes über verschiedene Routen sind
                    # inkonsistent. Kein Gewinnsignal – nur zur Auswertung markiert.
                    data["warning"] = "negativer_roundtrip"
        async with self.sessions() as s, s.begin():
            tok = await s.get(Token, mint)
            if tok is None or tok.status != "tracking":
                return
            tok.sellability_checked_at = now
            tok.roundtrip_loss_pct = loss
            s.add(TokenEvent(mint=mint, ts=now, kind="sellability_check", data=data))
            if data["result"] == "ok":
                _transition(s, tok, "candidate", f"Mindestfilter + Roundtrip {loss:.2f} %", now)
                res.count("candidate")
            else:
                tok.status_reason = f"Verkaufbarkeit: {data['result']}"

    # -------------------------------------------------------------- Laufzeit
    async def _refresh_tracked_count(self) -> None:
        async with self.sessions() as s:
            self._tracked_count = (await s.execute(
                select(func.count()).select_from(Token).where(Token.status.in_(("tracking", "candidate")))
            )).scalar_one()

    async def run(
        self, duration: timedelta, pump_events: AsyncIterator[PumpEvent] | None = None,
        cycle_sec: float = 15.0,
    ) -> None:
        """Läuft für ``duration``; alle Teilaufgaben werden am Ende sauber beendet."""
        c = self.cfg
        tasks = [
            asyncio.create_task(self._every(c.geckoterminal_poll_sec, self.poll_new_pools, "gecko")),
            asyncio.create_task(self._every(c.dexscreener_profiles_poll_sec, self.poll_profiles, "profiles")),
            asyncio.create_task(self._every(cycle_sec, self.record_cycle, "recorder")),
        ]
        if pump_events is not None:
            tasks.append(asyncio.create_task(self._consume(pump_events)))
        try:
            await asyncio.sleep(duration.total_seconds())
        finally:
            for t in tasks:
                t.cancel()
            for t in tasks:
                with contextlib.suppress(asyncio.CancelledError):
                    await t

    async def _every(self, seconds: float, fn: Callable[[], Any], name: str) -> None:
        while True:
            try:
                await fn()
            except ApiError as e:
                log.warning("scanner_task_failed", task=name, error=str(e))
            await asyncio.sleep(seconds)

    async def _consume(self, events: AsyncIterator[PumpEvent]) -> None:
        async for ev in events:
            await self.handle_pump_event(ev)


# ------------------------------------------------------------------ Hilfsfunktionen
def _short(v: object, n: int) -> str | None:
    return None if v is None else str(v)[:n]


def _transition(s: AsyncSession, tok: Token, status: str, reason: str, now: datetime) -> None:
    old = tok.status
    tok.status, tok.status_reason, tok.status_changed_at = status, reason, now
    s.add(TokenEvent(mint=tok.mint, ts=now, kind="status_change",
                     data={"from": old, "to": status, "reason": reason}))
    log.info("token_status", mint=tok.mint, old=old, new=status, reason=reason)


async def _upsert_pool(s: AsyncSession, p: PairSnapshot, source: str, now: datetime) -> None:
    if await s.get(Pool, p.pair_address) is None:
        s.add(Pool(address=p.pair_address, mint=p.mint, dex=p.dex, quote_mint=p.quote_mint,
                   created_at_chain=p.pair_created_at, first_seen_at=now, source=source))
        await s.flush()


def _snapshot_row(p: PairSnapshot, now: datetime) -> MarketSnapshot:
    w = p.windows
    m5, h1, h6, h24 = (w.get(k) for k in ("m5", "h1", "h6", "h24"))
    return MarketSnapshot(
        mint=p.mint, ts=now, source=p.source, pair_address=p.pair_address, dex=p.dex,
        price_usd=p.price_usd, price_native=p.price_native, liquidity_usd=p.liquidity_usd,
        market_cap_usd=p.market_cap_usd, fdv_usd=p.fdv_usd,
        buys_m5=m5.buys if m5 else None, sells_m5=m5.sells if m5 else None,
        vol_m5=m5.volume_usd if m5 else None, chg_m5=m5.price_change_pct if m5 else None,
        buys_h1=h1.buys if h1 else None, sells_h1=h1.sells if h1 else None,
        vol_h1=h1.volume_usd if h1 else None, chg_h1=h1.price_change_pct if h1 else None,
        vol_h6=h6.volume_usd if h6 else None, chg_h6=h6.price_change_pct if h6 else None,
        vol_h24=h24.volume_usd if h24 else None, chg_h24=h24.price_change_pct if h24 else None,
        windows_distinct=p.windows_distinct, quality_flags=f.plausibility_flags(p),
    )


async def recorder_gaps(
    sessions: async_sessionmaker[AsyncSession], since: datetime, max_gap: timedelta
) -> list[tuple[datetime, datetime]]:
    """Zeiträume ohne Aufzeichnungszyklus (z. B. App geschlossen). Backtests müssen sie kennen."""
    async with sessions() as s:
        ts = (await s.execute(
            select(RecorderCycle.ts).where(RecorderCycle.ts >= since).order_by(RecorderCycle.ts)
        )).scalars().all()
    out: list[tuple[datetime, datetime]] = []
    for a, b in zip(ts, ts[1:], strict=False):
        a_, b_ = f.as_utc(a), f.as_utc(b)
        if b_ - a_ > max_gap:
            out.append((a_, b_))
    return out
