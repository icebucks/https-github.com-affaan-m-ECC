"""5-Minuten-Kerzen aus der eigenen Snapshot-Aufzeichnung und Indikatoren (reine Funktionen)."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime, timedelta

from memebot.scanner.filters import as_utc

BAR = timedelta(minutes=5)


@dataclass(frozen=True)
class Bar:
    ts: datetime              # Beginn der Kerze (UTC)
    open: float
    high: float
    low: float
    close: float
    volume: float | None      # USD-Volumen der letzten 5 min laut Quelle
    buys: int | None
    sells: int | None
    liquidity: float | None
    flags: tuple[str, ...] = ()   # Datenqualitäts-Flags des letzten Snapshots der Kerze


@dataclass(frozen=True)
class Tick:
    ts: datetime
    price: float | None
    vol_m5: float | None
    buys_m5: int | None
    sells_m5: int | None
    liquidity: float | None
    flags: tuple[str, ...] = ()


def floor_ts(ts: datetime) -> datetime:
    ts = as_utc(ts)
    return ts - timedelta(minutes=ts.minute % 5, seconds=ts.second, microseconds=ts.microsecond)


def to_bars(ticks: Sequence[Tick]) -> list[Bar]:
    """Gruppiert Snapshots (aufsteigend) zu 5-min-Kerzen. Snapshots ohne Preis werden übersprungen."""
    bars: list[Bar] = []
    cur: list[Tick] = []
    cur_ts: datetime | None = None

    def flush() -> None:
        if cur and cur_ts is not None:
            prices = [t.price for t in cur if t.price is not None]
            last = cur[-1]
            bars.append(Bar(cur_ts, prices[0], max(prices), min(prices), prices[-1], last.vol_m5, last.buys_m5,
                            last.sells_m5, last.liquidity, last.flags))

    for t in ticks:
        if t.price is None or t.price <= 0:
            continue
        b = floor_ts(t.ts)
        if b != cur_ts:
            flush()
            cur, cur_ts = [], b
        cur.append(t)
    flush()
    return bars


def ema(values: Sequence[float], n: int) -> list[float]:
    if not values:
        return []
    k = 2 / (n + 1)
    out = [values[0]]
    for v in values[1:]:
        out.append(v * k + out[-1] * (1 - k))
    return out


def atr_pct(bars: Sequence[Bar], n: int = 12) -> float | None:
    """Mittlere „True Range“ in % des Schlusskurses über ``n`` Kerzen."""
    if len(bars) < 3:
        return None
    seg = bars[-(n + 1):]
    trs = []
    for prev, b in zip(seg, seg[1:], strict=False):
        tr = max(b.high - b.low, abs(b.high - prev.close), abs(b.low - prev.close))
        trs.append(tr / b.close * 100 if b.close else 0.0)
    return sum(trs) / len(trs) if trs else None


def vwap(bars: Sequence[Bar]) -> float | None:
    num = den = 0.0
    for b in bars:
        if b.volume:
            num += (b.high + b.low + b.close) / 3 * b.volume
            den += b.volume
    return num / den if den else None


def swings(values: Sequence[float], k: int = 2) -> tuple[list[float], list[float]]:
    """Lokale Hochs und Tiefs (Punkt ist Extremum unter je ``k`` Nachbarn)."""
    highs, lows = [], []
    for i in range(k, len(values) - k):
        win = values[i - k: i + k + 1]
        if values[i] == max(win):
            highs.append(values[i])
        if values[i] == min(win):
            lows.append(values[i])
    return highs, lows
