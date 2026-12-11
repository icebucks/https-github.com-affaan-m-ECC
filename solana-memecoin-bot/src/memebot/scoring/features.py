"""Rohkennzahlen je Kriterium aus der eigenen Aufzeichnung (reine Funktionen).

``None`` bedeutet „nicht berechenbar“ – das Kriterium zählt dann als fehlend.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, field
from datetime import datetime, timedelta

from memebot.scanner.filters import as_utc


@dataclass(frozen=True)
class Point:
    """Ein Snapshot in der für das Scoring nötigen Form."""

    ts: datetime
    price: float | None
    liquidity: float | None
    buys_m5: int | None
    sells_m5: int | None
    vol_m5: float | None
    chg_m5: float | None
    buys_h1: int | None
    sells_h1: int | None
    vol_h1: float | None
    chg_h1: float | None
    windows_distinct: bool


@dataclass(frozen=True)
class Features:
    """Rohwerte je Kriterium (Name -> Wert). Leere Kriterien fehlen im Dict."""

    values: dict[str, dict[str, float]] = field(default_factory=dict)
    flags: list[str] = field(default_factory=list)


def _ratio(a: float | None, b: float | None) -> float | None:
    if a is None or b is None or b <= 0:
        return None
    return a / b


def _at_or_before(points: Sequence[Point], t: datetime) -> Point | None:
    best = None
    for p in points:
        if as_utc(p.ts) <= t:
            best = p
    return best


def compute(
    points: Sequence[Point], *, roundtrip_loss_pct: float | None = None,
    holders_now: int | None = None, holders_before: int | None = None, holders_minutes: float | None = None,
    wallet_score: float | None = None,
) -> Features:
    """Berechnet Rohkennzahlen. ``points`` aufsteigend nach Zeit, letzter = aktuell."""
    vals: dict[str, dict[str, float]] = {}
    flags: list[str] = []
    if not points:
        return Features(vals, ["keine_daten"])
    cur = points[-1]
    now = as_utc(cur.ts)
    prices = [p.price for p in points if p.price is not None and p.price > 0]

    # ------------------------------------------------------------ Momentum (nur Preis)
    if cur.windows_distinct and cur.chg_m5 is not None and cur.chg_h1 is not None:
        m: dict[str, float] = {"chg_m5": cur.chg_m5, "chg_h1": cur.chg_h1}
        if len(prices) >= 4:
            steps = [b > a for a, b in zip(prices[-7:], prices[-6:], strict=False)]
            m["konsistenz"] = sum(steps) / len(steps)
        vals["momentum"] = m
    elif not cur.windows_distinct:
        flags.append("fenster_identisch")

    # ------------------------------------------------------------ Volumen
    if cur.windows_distinct and cur.vol_m5 is not None and cur.vol_h1:
        accel = min(5.0, cur.vol_m5 * 12 / cur.vol_h1)
        v: dict[str, float] = {"beschleunigung": accel}
        turnover = _ratio(cur.vol_h1, cur.liquidity)
        if turnover is not None:
            v["umschlag_h1"] = min(10.0, turnover)        # gedeckelt: gepumptes Volumen dominiert nicht
        vals["volume"] = v

    # ------------------------------------------------------------ Liquidität
    if cur.liquidity is not None:
        liq: dict[str, float] = {"liquiditaet_usd": cur.liquidity}
        past = _at_or_before(points, now - timedelta(minutes=55))
        if past is not None and past.liquidity:
            liq["trend_1h_pct"] = (cur.liquidity / past.liquidity - 1) * 100
        if roundtrip_loss_pct is not None:
            liq["roundtrip_verlust_pct"] = roundtrip_loss_pct
        vals["liquidity"] = liq

    # ------------------------------------------------------------ Käufer/Verkäufer
    bs: dict[str, float] = {}
    if cur.buys_h1 is not None and cur.sells_h1 is not None and cur.buys_h1 + cur.sells_h1 > 0:
        bs["kaufanteil_h1"] = cur.buys_h1 / (cur.buys_h1 + cur.sells_h1)
    if (cur.windows_distinct and cur.buys_m5 is not None and cur.sells_m5 is not None
            and cur.buys_m5 + cur.sells_m5 > 0):
        bs["kaufanteil_m5"] = cur.buys_m5 / (cur.buys_m5 + cur.sells_m5)
    if bs:
        vals["buy_sell_ratio"] = bs

    # ------------------------------------------------------------ Holder-Wachstum
    if holders_now is not None and holders_before and holders_minutes and holders_minutes >= 20:
        growth = (holders_now / holders_before - 1) * 100 * (60 / holders_minutes)
        vals["holder_growth"] = {"wachstum_pct_pro_h": growth, "holder": float(holders_now)}

    # ------------------------------------------------------------ Wallet-Analyse (M9)
    if wallet_score is not None:
        vals["wallet_analysis"] = {"smart_money": wallet_score}

    # ------------------------------------------------------------ Marktstruktur
    if len(prices) >= 6:
        seg = prices[-12:]
        half = len(seg) // 2
        a, b = seg[:half], seg[half:]
        hh = max(b) > max(a)
        hl = min(b) > min(a)
        peak = max(prices)
        rets = [y / x - 1 for x, y in zip(seg, seg[1:], strict=False)]
        vol = (sum(r * r for r in rets) / len(rets)) ** 0.5 * 100
        vals["market_structure"] = {
            "hoehere_hochs_tiefs": float(hh) + float(hl),       # 0..2
            "abstand_zum_hoch_pct": (1 - prices[-1] / peak) * 100,
            "volatilitaet_pct": vol,
        }

    # ------------------------------------------------------------ Manipulationsverdacht
    if cur.vol_h1 and cur.buys_h1 is not None and cur.sells_h1 is not None:
        n = cur.buys_h1 + cur.sells_h1
        if n > 0 and cur.liquidity and cur.vol_h1 / n > 0.05 * cur.liquidity:
            flags.append("grosse_einzeltrades")       # wenige Trades erzeugen das meiste Volumen
    return Features(vals, flags)
