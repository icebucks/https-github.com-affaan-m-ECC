"""Reine Filterfunktionen des Scanners (ohne I/O, vollständig testbar).

Grundsatz: Fehlende Daten sind „unbekannt“ und führen nie zu einem positiven Ergebnis.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta

from memebot.config.models import Collapse, MinActivity, MinFilter
from memebot.market_data.models import PairSnapshot

# Flags, die eine Kandidatur verhindern (die Daten sind dann nicht vertrauenswürdig).
BLOCKING_FLAGS = frozenset({
    "no_price", "no_liquidity", "nonpositive_price", "negative_value", "windows_identical",
    "liquidity_exceeds_fdv", "no_pair_created_at",
})


def as_utc(dt: datetime) -> datetime:
    """SQLite liefert naive Zeitstempel zurück – sie sind immer UTC gespeichert."""
    return dt.replace(tzinfo=UTC) if dt.tzinfo is None else dt.astimezone(UTC)


def best_pair(pairs: list[PairSnapshot], quote_mints: tuple[str, ...] | None = None) -> PairSnapshot | None:
    """Referenzpaar eines Tokens: höchste bekannte Liquidität, sonst höchstes 24h-Volumen.

    Bevorzugt Paare gegen erlaubte Quote-Mints (SOL/USDC), falls vorhanden.
    """
    if not pairs:
        return None
    pool = [p for p in pairs if quote_mints and p.quote_mint in quote_mints] or pairs
    with_liq = [p for p in pool if p.liquidity_usd is not None]
    if with_liq:
        return max(with_liq, key=lambda p: p.liquidity_usd or 0.0)

    def vol(p: PairSnapshot) -> float:
        w = p.windows.get("h24")
        return (w.volume_usd if w and w.volume_usd is not None else 0.0)

    return max(pool, key=vol)


def plausibility_flags(s: PairSnapshot) -> list[str]:
    flags: list[str] = []
    if s.price_usd is None:
        flags.append("no_price")
    elif s.price_usd <= 0:
        flags.append("nonpositive_price")
    if s.liquidity_usd is None:
        flags.append("no_liquidity")
    if s.pair_created_at is None:
        flags.append("no_pair_created_at")
    numbers = [s.liquidity_usd, s.market_cap_usd, s.fdv_usd]
    for w in s.windows.values():
        numbers += [w.volume_usd, w.buys, w.sells]
    if any(n is not None and n < 0 for n in numbers):
        flags.append("negative_value")
    if not s.windows_distinct:
        flags.append("windows_identical")
    liq, fdv = s.liquidity_usd, s.fdv_usd
    if liq is not None and fdv is not None and fdv > 0 and liq > fdv:
        flags.append("liquidity_exceeds_fdv")
    return flags


def txns(s: PairSnapshot, window: str) -> int | None:
    w = s.windows.get(window)
    if w is None or w.buys is None or w.sells is None:
        return None
    return w.buys + w.sells


def has_activity(s: PairSnapshot, cfg: MinActivity) -> bool:
    """Genug Handel, um das Token ausführlich aufzuzeichnen."""
    w = s.windows.get("h1")
    n = txns(s, "h1")
    if w is None or w.volume_usd is None or n is None:
        return False
    return w.volume_usd >= cfg.volume_h1_usd and n >= cfg.txns_h1


def is_active_now(s: PairSnapshot) -> bool:
    """Mindestens ein Trade in den letzten 5 Minuten."""
    n = txns(s, "m5")
    return n is not None and n > 0


def pair_age(s: PairSnapshot, now: datetime) -> timedelta | None:
    return None if s.pair_created_at is None else now - as_utc(s.pair_created_at)


@dataclass(frozen=True)
class FilterResult:
    ok: bool
    reasons: list[str] = field(default_factory=list)


def min_filter(s: PairSnapshot, cfg: MinFilter, now: datetime) -> FilterResult:
    """Mindestfilter für eine Kandidatur. Jeder Grund wird gemeldet, nicht nur der erste."""
    reasons: list[str] = [f"daten:{f}" for f in plausibility_flags(s) if f in BLOCKING_FLAGS]
    if s.quote_mint not in cfg.quote_mints:
        reasons.append("quote_nicht_erlaubt")
    if s.liquidity_usd is not None and s.liquidity_usd < cfg.min_liquidity_usd:
        reasons.append("liquiditaet_zu_gering")
    age = pair_age(s, now)
    if age is not None and age < timedelta(minutes=cfg.min_age_min):
        reasons.append("zu_jung")
    return FilterResult(ok=not reasons, reasons=reasons)


def collapse_reason(
    s: PairSnapshot, peak_price: float | None, peak_liq: float | None, cfg: Collapse
) -> str | None:
    """Starker Einbruch gegenüber dem bisherigen Höchststand (z. B. Rugpull)."""
    if peak_price and s.price_usd is not None:
        if s.price_usd <= peak_price * (1 - cfg.price_drop_from_peak_pct / 100):
            return "preis_einbruch"
    if peak_liq and s.liquidity_usd is not None:
        if s.liquidity_usd <= peak_liq * (1 - cfg.liquidity_drop_from_peak_pct / 100):
            return "liquiditaet_einbruch"
    return None


def roundtrip_loss_pct(amount_in: int, amount_back: int) -> float:
    """Verlust in % bei Kauf und sofortigem Verkauf (gleiche Einheit, z. B. Lamports)."""
    if amount_in <= 0:
        raise ValueError("amount_in muss > 0 sein")
    return (1 - amount_back / amount_in) * 100
