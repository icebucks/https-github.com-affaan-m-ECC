from __future__ import annotations

from dataclasses import dataclass, field, replace
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from memebot.backtest.engine import CostModel, Series, run
from memebot.backtest.metrics import folds, gate, metrics, walk_forward
from memebot.config import load_config
from memebot.strategies.bars import BAR, Bar
from memebot.strategies.base import Context, Signal

CFG = load_config(Path(__file__).resolve().parents[2] / "config")
EX, SL, GATE = CFG.risk.exits, CFG.risk.stop_loss, CFG.strategies.profitability_gate
T0 = datetime(2026, 1, 5, 12, 0, tzinfo=UTC)
NOFAIL = CostModel(fail_rate=0.0)


def b(i: int, o: float, h: float, lo: float, c: float) -> Bar:
    return Bar(T0 + BAR * i, o, h, lo, c, 1000.0, 50, 50, 50_000.0)


@dataclass(frozen=True)
class FireAt:
    """Test-Strategie: feuert, wenn die letzte Kerze den Index ``at`` hat."""

    at: tuple[int, ...]
    reward: float = 60.0
    name: str = "test"
    params: dict[str, float] = field(default_factory=dict)

    @property
    def version(self) -> str:
        return "vtest"

    def evaluate(self, bars, ctx: Context) -> Signal | None:  # type: ignore[no-untyped-def]
        i = round((bars[-1].ts - T0) / BAR)
        return Signal(self.name, self.version, self.reward, 5.0) if i in self.at else None


def flat(n: int, p: float = 1.0) -> list[Bar]:
    return [b(i, p, p, p, p) for i in range(n)]


def test_entry_at_next_open_with_slippage_and_stop_exit() -> None:
    bars = flat(3) + [b(3, 1.10, 1.10, 1.10, 1.10)] + [b(4, 1.0, 1.0, 0.5, 0.6)] + flat(3, 0.6)
    bars = [replace(x, ts=T0 + BAR * i) for i, x in enumerate(bars)]
    r = run([Series("M", tuple(bars))], [FireAt((2,))], exits=EX, stop=SL, costs=NOFAIL, size_eur=20)
    assert len(r.trades) == 1
    t = r.trades[0]
    assert t.entry_ts == T0 + BAR * 3                       # nächste Kerze, nicht die Signalkerze
    assert t.entry_price == pytest.approx(1.10 * 1.015)     # Eröffnung + 1,5 % Slippage
    assert t.exit_reasons == ("stop_loss",)
    # Stop: ATR 5 % × 3 = 15 % unter Einstieg, Lücke -> Ausführung zum Eröffnungskurs, falls tiefer
    stop = 1.10 * 1.015 * 0.85
    px = min(stop, 1.0) * (1 - 0.03)
    assert t.pnl_eur == pytest.approx(20 * px / (1.10 * 1.015) - 20 - 2 * 0.02)


def test_take_profit_ladder_then_end_mark() -> None:
    up = [b(0, 1, 1, 1, 1), b(1, 1, 1, 1, 1), b(2, 1, 1.25, 1, 1.25), b(3, 1.25, 1.5, 1.25, 1.5)]
    r = run([Series("M", tuple(up))], [FireAt((0,))], exits=EX, stop=SL, costs=NOFAIL)
    (t,) = r.trades
    assert t.exit_reasons[-1] == "backtest_ende"
    assert any(x.startswith("tp1") or "tp1" in x for x in t.exit_reasons)
    assert t.pnl_eur > 0


def test_reward_risk_rule_blocks_weak_signals() -> None:
    r = run([Series("M", tuple(flat(10)))], [FireAt((2,), reward=20.0)], exits=EX, stop=SL, costs=NOFAIL)
    assert r.trades == ()


def test_blocked_regime_and_max_positions() -> None:
    series = [Series(f"M{k}", tuple(flat(10))) for k in range(5)]
    r = run(series, [FireAt((2,))], exits=EX, stop=SL, costs=NOFAIL, max_positions=3)
    assert len(r.trades) == 3
    r2 = run(series, [FireAt((2,))], exits=EX, stop=SL, costs=NOFAIL, regimes=[(T0, "RISK_OFF")])
    assert r2.trades == ()


def test_deterministic_with_seed_and_failures_counted() -> None:
    series = [Series(f"M{k}", tuple(flat(12))) for k in range(30)]
    costs = CostModel(fail_rate=0.5)
    a = run(series, [FireAt((2, 6))], exits=EX, stop=SL, costs=costs, max_positions=30, seed=1)
    c = run(series, [FireAt((2, 6))], exits=EX, stop=SL, costs=costs, max_positions=30, seed=1)
    assert a == c and a.failed_buys > 0


def test_no_lookahead_truncating_future_keeps_past_trades() -> None:
    import random
    rnd = random.Random(3)
    bars, p = [], 1.0
    for i in range(200):
        o = p
        p *= 1 + rnd.uniform(-0.08, 0.09)
        bars.append(b(i, o, max(o, p) * 1.02, min(o, p) * 0.98, p))
    strat = FireAt(tuple(range(0, 200, 7)))
    full = run([Series("M", tuple(bars))], [strat], exits=EX, stop=SL, costs=NOFAIL)
    cut = T0 + BAR * 120
    part = run([Series("M", tuple(x for x in bars if x.ts < cut))], [strat], exits=EX, stop=SL, costs=NOFAIL)
    closed_before = [t for t in full.trades if t.exit_ts <= cut and "backtest_ende" not in t.exit_reasons]
    assert closed_before
    assert closed_before == [t for t in part.trades if t.exit_ts <= cut and "backtest_ende" not in t.exit_reasons]


def test_metrics_and_gate() -> None:
    from memebot.backtest.engine import Trade

    def tr(pnl: float, k: int, regime: str = "NEUTRAL") -> Trade:
        ts = T0 + timedelta(hours=k)
        return Trade("M", "s", "v", ts, ts, 1.0, 20.0, pnl, pnl / 20 * 100, ("x",), regime, -5.0, 10.0)

    m = metrics([tr(4, 1), tr(-2, 2), tr(-2, 3), tr(6, 4)])
    assert m.profit_factor == pytest.approx(2.5) and m.win_rate == 0.5
    assert m.max_drawdown_pct == pytest.approx(4 / 404 * 100)
    g = gate(m, GATE)
    assert not g.passed and any("OOS-Trades" in r for r in g.reasons) and any("Regime" in r for r in g.reasons)
    many = [tr(3 if k % 2 else -1, k, "NEUTRAL" if k < 30 else "RISK_ON") for k in range(60)]
    assert gate(metrics(many), GATE).passed
    assert metrics([tr(1, 1)]).profit_factor is None


def test_folds_and_walk_forward_use_only_past_for_choice() -> None:
    end = T0 + timedelta(hours=10)
    fs = folds(T0, end, 2)
    assert fs[0][1] == T0 + timedelta(hours=6) and fs[-1][2] == end
    calls = []

    def go(v, s, e):  # type: ignore[no-untyped-def]
        from memebot.backtest.engine import Result, Trade
        calls.append((v, s, e))
        pnl = 1.0 if v == "gut" else -1.0
        tt = tuple(Trade("M", "s", v, s, s, 1, 20, pnl, 5, ("x",), "NEUTRAL", 0, 0) for _ in range(12))
        return Result(tt, 0, s, e)

    out, oos = walk_forward(go, ["schlecht", "gut"], T0, end, n_folds=2)
    assert [f.chosen for f in out] == ["gut", "gut"]
    assert oos.trades == 24
    # Test-Fenster beginnt jeweils am Ende des Trainings
    assert all(f.test[0] == f.train[1] for f in out)
