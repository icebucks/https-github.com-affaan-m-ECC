"""Kennzahlen, Walk-Forward und Profitabilitäts-Gate (Plan 7.7)."""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass
from datetime import datetime

from memebot.backtest.engine import Result, Trade
from memebot.config.models import ProfitabilityGate


@dataclass(frozen=True)
class Metrics:
    trades: int
    wins: int
    win_rate: float
    profit_factor: float | None       # None = keine Verluste (nicht ∞ ausweisen)
    expectancy_eur: float
    expectancy_pct: float
    total_pnl_eur: float
    max_drawdown_pct: float           # bezogen auf das Startkapital
    avg_win_pct: float
    avg_loss_pct: float
    regimes: tuple[str, ...]
    avg_mae_pct: float
    avg_mfe_pct: float


def metrics(trades: Sequence[Trade], capital_eur: float = 400.0) -> Metrics:
    n = len(trades)
    wins = [t for t in trades if t.pnl_eur > 0]
    losses = [t for t in trades if t.pnl_eur <= 0]
    gp = sum(t.pnl_eur for t in wins)
    gl = -sum(t.pnl_eur for t in losses)
    eq = peak = capital_eur
    dd = 0.0
    for t in sorted(trades, key=lambda x: x.exit_ts):
        eq += t.pnl_eur
        peak = max(peak, eq)
        dd = max(dd, (peak - eq) / peak * 100)
    def avg(xs: Sequence[float]) -> float:
        return sum(xs) / len(xs) if xs else 0.0
    return Metrics(
        trades=n, wins=len(wins), win_rate=len(wins) / n if n else 0.0,
        profit_factor=(gp / gl) if gl > 0 else None,
        expectancy_eur=avg([t.pnl_eur for t in trades]), expectancy_pct=avg([t.pnl_pct for t in trades]),
        total_pnl_eur=gp - gl, max_drawdown_pct=dd,
        avg_win_pct=avg([t.pnl_pct for t in wins]), avg_loss_pct=avg([t.pnl_pct for t in losses]),
        regimes=tuple(sorted({t.regime for t in trades})),
        avg_mae_pct=avg([t.mae_pct for t in trades]), avg_mfe_pct=avg([t.mfe_pct for t in trades]))


@dataclass(frozen=True)
class GateResult:
    passed: bool
    reasons: tuple[str, ...]


def gate(oos: Metrics, g: ProfitabilityGate) -> GateResult:
    """Gate wird ausschließlich auf Out-of-Sample-Trades geprüft."""
    r: list[str] = []
    if oos.trades < g.min_trades:
        r.append(f"nur {oos.trades} OOS-Trades < {g.min_trades}")
    if oos.profit_factor is not None and oos.profit_factor < float(g.min_profit_factor):
        r.append(f"Profit-Faktor {oos.profit_factor:.2f} < {g.min_profit_factor}")
    if oos.max_drawdown_pct > float(g.max_drawdown_pct):
        r.append(f"Drawdown {oos.max_drawdown_pct:.1f} % > {g.max_drawdown_pct} %")
    if g.require_positive_oos_expectancy and oos.expectancy_eur <= 0:
        r.append(f"OOS-Erwartungswert {oos.expectancy_eur:.3f} € ≤ 0")
    if len(oos.regimes) < g.min_regimes:
        r.append(f"nur {len(oos.regimes)} Regime(s) getestet < {g.min_regimes}")
    return GateResult(not r, tuple(r))


@dataclass(frozen=True)
class Fold:
    train: tuple[datetime, datetime]
    test: tuple[datetime, datetime]
    chosen: str
    in_sample: Metrics
    out_of_sample: Metrics


def folds(start: datetime, end: datetime, n: int, train_frac: float = 0.6) -> list[tuple[datetime, datetime,
                                                                                          datetime]]:
    """Rollierende (anchored) Walk-Forward-Fenster: Training wächst, Test ist das jeweils nächste Stück."""
    total = end - start
    first_train = total * train_frac
    step = (total - first_train) / n
    out = []
    for k in range(n):
        train_end = start + first_train + step * k
        out.append((start, train_end, min(end, train_end + step)))
    return out


def walk_forward(run_variant: Callable[[str, datetime, datetime], Result], variants: Sequence[str],
                 start: datetime, end: datetime, n_folds: int = 3, min_is_trades: int = 10,
                 capital_eur: float = 400.0) -> tuple[list[Fold], Metrics]:
    """Wählt je Fold die Variante mit der besten In-Sample-Erwartung, misst sie danach Out-of-Sample."""
    out: list[Fold] = []
    oos_trades: list[Trade] = []
    for s, tr_end, te_end in folds(start, end, n_folds):
        scored = []
        for v in variants:
            m = metrics(run_variant(v, s, tr_end).trades, capital_eur)
            if m.trades >= min_is_trades:
                scored.append((m.expectancy_eur, v, m))
        if not scored:
            continue
        _, best, ism = max(scored, key=lambda x: (x[0], x[1]))
        oos = run_variant(best, tr_end, te_end).trades
        oos_trades.extend(oos)
        out.append(Fold((s, tr_end), (tr_end, te_end), best, ism, metrics(oos, capital_eur)))
    return out, metrics(oos_trades, capital_eur)

