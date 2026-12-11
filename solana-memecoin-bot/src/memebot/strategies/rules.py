"""Die drei Einstiegsstrategien. Reine Funktionen über Kerzen *bis einschließlich* der aktuellen Kerze.

Das erwartete Kursziel (``expected_reward_pct``) ist eine Schätzung aus der Volatilität:
``atr_pct × target_atr_mult × sqrt(horizon_bars)`` begrenzt auf ``[target_min_pct, target_max_pct]``.
Es ist *kein* Gewinnversprechen; der Backtester misst, ob die Schätzung trägt (Plan 7.7). Die Risk Engine
verlangt darauf zusätzlich ein Netto-Chance/Risiko ≥ 2 nach Kosten.
"""

from __future__ import annotations

import math
import statistics
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field

from memebot.strategies.bars import Bar, atr_pct, ema, swings, vwap
from memebot.strategies.base import Context, Signal, version_of

BLOCKING = ("grosse_einzeltrades", "preis_sprung", "volumen_unplausibel")


def _target(atr: float, p: Mapping[str, float]) -> float:
    raw = atr * p["target_atr_mult"] * math.sqrt(p["horizon_bars"])
    return max(p["target_min_pct"], min(p["target_max_pct"], raw))


def _buy_share(b: Bar) -> float | None:
    if b.buys is None or b.sells is None or b.buys + b.sells == 0:
        return None
    return b.buys / (b.buys + b.sells)


def _common_block(bars: Sequence[Bar], ctx: Context, p: Mapping[str, float]) -> str | None:
    if any(f in ctx.flags for f in BLOCKING):
        return "datenflag"
    if ctx.score is None or ctx.score < p["min_score"]:
        return "score"
    if bars[-1].liquidity is None or bars[-1].liquidity < p["min_liquidity_usd"]:
        return "liquiditaet"
    return None


@dataclass(frozen=True)
class EarlyMomentum:
    """A: junge Tokens mit beschleunigtem Kaufdruck über VWAP."""

    params: Mapping[str, float] = field(default_factory=lambda: {
        "min_bars": 4, "max_age_bars": 36, "rising_bars": 3, "min_buy_share": 0.60, "vol_growth": 1.3,
        "min_score": 60, "min_liquidity_usd": 15_000, "max_extension_pct": 35,
        "target_atr_mult": 2.0, "horizon_bars": 12, "target_min_pct": 30, "target_max_pct": 80})
    name: str = "early_momentum"

    @property
    def version(self) -> str:
        return version_of(self.name, self.params)

    def evaluate(self, bars: Sequence[Bar], ctx: Context) -> Signal | None:
        p = self.params
        if not (p["min_bars"] <= len(bars) <= p["max_age_bars"]) or _common_block(bars, ctx, p):
            return None
        n = int(p["rising_bars"])
        closes = [b.close for b in bars[-(n + 1):]]
        if not all(b > a for a, b in zip(closes, closes[1:], strict=False)):
            return None
        last = bars[-1]
        share = _buy_share(last)
        vw = vwap(bars)
        vols = [b.volume for b in bars[-(n + 1):] if b.volume]
        if share is None or share < p["min_buy_share"] or vw is None or last.close <= vw:
            return None
        if len(vols) < 2 or vols[-1] < vols[0] * p["vol_growth"]:
            return None
        ext = (last.close / vw - 1) * 100
        if ext > p["max_extension_pct"]:          # zu weit gelaufen -> FOMO-Einstieg vermeiden
            return None
        atr = atr_pct(bars)
        if atr is None:
            return None
        return Signal(self.name, self.version, _target(atr, p), atr,
                      {"buy_share": round(share, 3), "ueber_vwap_pct": round(ext, 2), "atr_pct": round(atr, 2)})


@dataclass(frozen=True)
class Breakout:
    """B: Schlusskurs über dem Hoch der Konsolidierung mit Volumenschub."""

    params: Mapping[str, float] = field(default_factory=lambda: {
        "lookback_bars": 24, "buffer_pct": 1.0, "max_range_pct": 40, "vol_mult": 2.0, "min_buy_share": 0.55,
        "min_score": 55, "min_liquidity_usd": 20_000,
        "target_atr_mult": 2.5, "horizon_bars": 24, "target_min_pct": 30, "target_max_pct": 100})
    name: str = "breakout"

    @property
    def version(self) -> str:
        return version_of(self.name, self.params)

    def evaluate(self, bars: Sequence[Bar], ctx: Context) -> Signal | None:
        p = self.params
        lb = int(p["lookback_bars"])
        if len(bars) < lb + 1 or _common_block(bars, ctx, p):
            return None
        base, last = bars[-(lb + 1):-1], bars[-1]
        hi, lo = max(b.high for b in base), min(b.low for b in base)
        rng = (hi / lo - 1) * 100 if lo > 0 else math.inf
        if rng > p["max_range_pct"] or last.close < hi * (1 + p["buffer_pct"] / 100):
            return None
        vols = [b.volume for b in base if b.volume]
        if len(vols) < lb // 2 or not last.volume or last.volume < statistics.median(vols) * p["vol_mult"]:
            return None
        share = _buy_share(last)
        if share is None or share < p["min_buy_share"]:
            return None
        atr = atr_pct(bars)
        if atr is None:
            return None
        return Signal(self.name, self.version, _target(atr, p), atr,
                      {"range_pct": round(rng, 2), "vol_x": round(last.volume / statistics.median(vols), 2),
                       "buy_share": round(share, 3)})


@dataclass(frozen=True)
class TrendFollowing:
    """C: etablierter Aufwärtstrend (EMA schnell > langsam, höhere Tiefs), Einstieg nach Rücksetzer."""

    params: Mapping[str, float] = field(default_factory=lambda: {
        "min_bars": 48, "ema_fast": 9, "ema_slow": 21, "slope_bars": 6, "pullback_max_pct": 4,
        "min_score": 50, "min_liquidity_usd": 30_000,
        "target_atr_mult": 3.0, "horizon_bars": 36, "target_min_pct": 30, "target_max_pct": 100})
    name: str = "trend_following"

    @property
    def version(self) -> str:
        return version_of(self.name, self.params)

    def evaluate(self, bars: Sequence[Bar], ctx: Context) -> Signal | None:
        p = self.params
        if len(bars) < p["min_bars"] or _common_block(bars, ctx, p):
            return None
        closes = [b.close for b in bars]
        f, s = ema(closes, int(p["ema_fast"])), ema(closes, int(p["ema_slow"]))
        k = int(p["slope_bars"])
        if not (f[-1] > s[-1] and s[-1] > s[-1 - k] and f[-1] > f[-1 - k]):
            return None
        _, lows = swings([b.low for b in bars[-36:]])
        if len(lows) < 2 or not lows[-1] > lows[-2]:
            return None
        last, prev = bars[-1], bars[-2]
        dist = (last.close / f[-1] - 1) * 100
        touched = prev.low <= f[-2] * (1 + p["pullback_max_pct"] / 100)   # Rücksetzer an die schnelle EMA
        if not (0 <= dist <= p["pullback_max_pct"] and touched and last.close > prev.close):
            return None
        atr = atr_pct(bars)
        if atr is None:
            return None
        return Signal(self.name, self.version, _target(atr, p), atr,
                      {"abstand_ema_pct": round(dist, 2), "atr_pct": round(atr, 2)})


def default_strategies(enabled: Mapping[str, bool] | None = None) -> list[EarlyMomentum | Breakout | TrendFollowing]:
    all_: list[EarlyMomentum | Breakout | TrendFollowing] = [EarlyMomentum(), Breakout(), TrendFollowing()]
    return [s for s in all_ if enabled is None or enabled.get(s.name, False)]
