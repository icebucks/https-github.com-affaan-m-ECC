"""Erkennt, wenn eine Strategie-Version im Paper-/Live-Betrieb schlechter wird (reine Funktion)."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass


@dataclass(frozen=True)
class Health:
    status: str                  # zu_wenig_daten | ok | warnung | degradiert
    reasons: tuple[str, ...]
    recent_trades: int
    recent_expectancy_eur: float | None
    recent_profit_factor: float | None
    recent_win_rate: float | None


def _pf(pnls: Sequence[float]) -> float | None:
    gl = -sum(p for p in pnls if p <= 0)
    return sum(p for p in pnls if p > 0) / gl if gl > 0 else None


def check(pnls: Sequence[float], *, window: int = 20, baseline_expectancy_eur: float | None = None) -> Health:
    """``pnls`` chronologisch (älteste zuerst). Bewertet die letzten ``window`` Trades."""
    if len(pnls) < window:
        return Health("zu_wenig_daten", (f"{len(pnls)} von {window} Trades",), len(pnls), None, None, None)
    recent = list(pnls[-window:])
    exp = sum(recent) / window
    pf = _pf(recent)
    wr = sum(1 for p in recent if p > 0) / window
    reasons: list[str] = []
    status = "ok"
    if exp < 0 and pf is not None and pf < 0.8:
        status = "degradiert"
        reasons.append(f"letzte {window} Trades: Erwartungswert {exp:.3f} €, Profit-Faktor {pf:.2f}")
    elif exp < 0:
        status = "warnung"
        reasons.append(f"letzte {window} Trades im Minus (Ø {exp:.3f} €)")
    older = list(pnls[:-window])
    if len(older) >= window:
        wr_old = sum(1 for p in older if p > 0) / len(older)
        if wr_old - wr > 0.2:
            status = "degradiert" if status == "degradiert" else "warnung"
            reasons.append(f"Trefferquote gefallen: {wr_old:.0%} → {wr:.0%}")
    if baseline_expectancy_eur is not None and baseline_expectancy_eur > 0 and exp < baseline_expectancy_eur / 2:
        if status == "ok":
            status = "warnung"
        reasons.append(f"unter halber Backtest-Erwartung ({baseline_expectancy_eur:.3f} €)")
    return Health(status, tuple(reasons), window, round(exp, 3), None if pf is None else round(pf, 2), round(wr, 3))
