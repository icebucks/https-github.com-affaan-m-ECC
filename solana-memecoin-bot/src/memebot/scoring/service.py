"""Scoring- und Regime-Dienst: liest die Aufzeichnung, bewertet das Universum, speichert Ergebnisse."""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from datetime import timedelta

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from memebot.config import AppConfig
from memebot.database.models import (
    MarketSnapshot,
    RegimeHistory,
    SecurityReportRow,
    Token,
    TokenEvent,
    TokenScore,
)
from memebot.monitoring.logging import get_logger
from memebot.scanner.filters import as_utc, best_pair
from memebot.scanner.service import SOL_MINT, Clock, PairSource, utc_now
from memebot.scoring.engine import ScoreResult, Universe, score
from memebot.scoring.features import Features, Point, compute
from memebot.scoring.regime import RegimeInputs, RegimeName, RegimeReading, RegimeTracker, classify

log = get_logger("scoring")
HISTORY = timedelta(minutes=120)
WalletScoreFn = Callable[[str], Awaitable[float | None]]


def to_point(r: MarketSnapshot) -> Point:
    return Point(
        ts=as_utc(r.ts), price=r.price_usd, liquidity=r.liquidity_usd, buys_m5=r.buys_m5,
        sells_m5=r.sells_m5, vol_m5=r.vol_m5, chg_m5=r.chg_m5, buys_h1=r.buys_h1, sells_h1=r.sells_h1,
        vol_h1=r.vol_h1, chg_h1=r.chg_h1, windows_distinct=r.windows_distinct,
    )


@dataclass(frozen=True)
class Scored:
    mint: str
    status: str
    features: Features
    result: ScoreResult


class ScoringService:
    def __init__(
        self, config: AppConfig, sessions: async_sessionmaker[AsyncSession], *,
        pairs: PairSource | None = None, wallet_score: WalletScoreFn | None = None, clock: Clock = utc_now,
    ) -> None:
        self.cfg = config
        self.weights = config.strategies.scoring.weights
        self.sessions = sessions
        self.pairs = pairs
        self.wallet_score = wallet_score
        self.clock = clock
        self.tracker = RegimeTracker(config.strategies.regime)
        self.last_reading: RegimeReading | None = None

    async def _holders(self, s: AsyncSession, mint: str) -> tuple[int | None, int | None, float | None]:
        rows = (await s.execute(
            select(SecurityReportRow.ts, SecurityReportRow.total_holders)
            .where(SecurityReportRow.mint == mint, SecurityReportRow.total_holders.is_not(None))
            .order_by(SecurityReportRow.id.desc()).limit(12)
        )).all()
        if len(rows) < 2:
            return (rows[0][1] if rows else None), None, None
        now_ts, now_h = as_utc(rows[0][0]), rows[0][1]
        for ts, h in rows[1:]:
            minutes = (now_ts - as_utc(ts)).total_seconds() / 60
            if minutes >= 20:
                return now_h, h, minutes
        return now_h, None, None

    async def features_for(self, s: AsyncSession, tok: Token, wallet_score: float | None = None) -> Features:
        since = self.clock() - HISTORY
        rows = (await s.execute(
            select(MarketSnapshot).where(MarketSnapshot.mint == tok.mint, MarketSnapshot.ts >= since)
            .order_by(MarketSnapshot.ts)
        )).scalars().all()
        h_now, h_before, h_min = await self._holders(s, tok.mint)
        return compute(
            [to_point(r) for r in rows], roundtrip_loss_pct=tok.roundtrip_loss_pct,
            holders_now=h_now, holders_before=h_before, holders_minutes=h_min, wallet_score=wallet_score,
        )

    async def score_all(self, persist_statuses: tuple[str, ...] = ("candidate",)) -> list[Scored]:
        """Bewertet alle beobachteten Tokens im gemeinsamen Universum."""
        now = self.clock()
        async with self.sessions() as s:
            mints = list((await s.execute(
                select(Token.mint).where(Token.status.in_(("tracking", "candidate")))
            )).scalars())
        # Wallet-Werte VOR der nächsten Sitzung holen: wallet_score öffnet eine eigene Sitzung, und jede
        # Sitzung hält ab dem ersten Zugriff die Schreibsperre (BEGIN IMMEDIATE). Verschachtelt wäre das
        # eine Selbstblockade bis zum Busy-Timeout.
        wallet = {m: await self.wallet_score(m) for m in mints} if self.wallet_score else {}
        async with self.sessions() as s:
            toks = (await s.execute(select(Token).where(Token.mint.in_(mints)))).scalars().all()
            feats = [(t, await self.features_for(s, t, wallet.get(t.mint))) for t in toks]
        universe = Universe([f for _, f in feats])
        out = [Scored(t.mint, t.status, f, score(f, self.weights, universe)) for t, f in feats]
        async with self.sessions() as s, s.begin():
            for sc in out:
                tok = await s.get(Token, sc.mint)
                if tok is None:
                    continue
                tok.last_score, tok.last_data_quality = sc.result.score, sc.result.data_quality
                if sc.status in persist_statuses:
                    s.add(TokenScore(
                        mint=sc.mint, ts=now, score=sc.result.score, data_quality=sc.result.data_quality,
                        category=sc.result.category, detail=sc.result.to_json(),
                    ))
        return out

    # ------------------------------------------------------------------ Regime
    async def regime_inputs(self, scored: list[Scored] | None = None) -> RegimeInputs:
        now = self.clock()
        sol_h1 = sol_h24 = None
        if self.pairs is not None:
            pairs = (await self.pairs.token_pairs([SOL_MINT])).get(SOL_MINT, [])
            usdc = [p for p in pairs if p.quote_mint == "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v"]
            ref = best_pair(usdc or pairs)
            if ref is not None:
                h1, h24 = ref.windows.get("h1"), ref.windows.get("h24")
                sol_h1 = h1.price_change_pct if h1 else None
                sol_h24 = h24.price_change_pct if h24 else None
        changes = []
        for sc in scored or []:
            m = sc.features.values.get("momentum")
            if m and "chg_h1" in m:
                changes.append(m["chg_h1"])
        breadth = sum(1 for c in changes if c > 0) / len(changes) if changes else None
        since = now - timedelta(hours=24)
        async with self.sessions() as s:
            checked = (await s.execute(
                select(func.count()).select_from(Token).where(Token.security_checked_at >= since)
            )).scalar_one()
            bad = (await s.execute(
                select(func.count()).select_from(Token).where(
                    Token.security_checked_at >= since, Token.security_class == "DANGEROUS")
            )).scalar_one()
            collapsed = (await s.execute(
                select(func.count(func.distinct(TokenEvent.mint))).where(
                    TokenEvent.kind == "collapse", TokenEvent.ts >= since)
            )).scalar_one()
            tracked = (await s.execute(
                select(func.count()).select_from(Token).where(
                    Token.status.in_(("tracking", "candidate", "dropped")), Token.first_seen_at >= since)
            )).scalar_one()
        n = max(checked, tracked)
        rug = min(1.0, (bad + collapsed) / n) if n else None
        return RegimeInputs(sol_h1, sol_h24, breadth, len(changes), rug, n)

    async def update_regime(self, scored: list[Scored] | None = None) -> RegimeName:
        inp = await self.regime_inputs(scored)
        reading = classify(inp, self.cfg.strategies.regime)
        before = self.tracker.current
        eff = self.tracker.update(reading)
        self.last_reading = reading
        async with self.sessions() as s, s.begin():
            s.add(RegimeHistory(ts=self.clock(), raw=reading.regime, effective=eff, inputs={
                "sol_h1_pct": inp.sol_h1_pct, "sol_h24_pct": inp.sol_h24_pct, "breadth": inp.breadth,
                "breadth_n": inp.breadth_n, "rug_rate": inp.rug_rate, "rug_n": inp.rug_n,
                "reasons": reading.reasons,
            }))
        if eff != before:
            log.warning("regime_change", old=before, new=eff, reasons=reading.reasons)
        return eff
