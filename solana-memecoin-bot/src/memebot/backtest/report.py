"""Backtest-Bericht als Markdown (docs/backtests/) plus Eintrag in ``backtest_runs``."""

from __future__ import annotations

from dataclasses import asdict
from datetime import UTC, datetime
from pathlib import Path

from memebot.backtest.metrics import Fold, GateResult, Metrics


def _fmt(m: Metrics) -> list[str]:
    pf = "–" if m.profit_factor is None else f"{m.profit_factor:.2f}"
    return [
        f"| Trades | {m.trades} |", f"| Trefferquote | {m.win_rate:.1%} |", f"| Profit-Faktor | {pf} |",
        f"| Erwartungswert je Trade | {m.expectancy_eur:.3f} € ({m.expectancy_pct:.2f} %) |",
        f"| Summe | {m.total_pnl_eur:.2f} € |", f"| Max. Drawdown | {m.max_drawdown_pct:.2f} % |",
        f"| Ø Gewinner / Verlierer | {m.avg_win_pct:.2f} % / {m.avg_loss_pct:.2f} % |",
        f"| Ø MAE / MFE | {m.avg_mae_pct:.2f} % / {m.avg_mfe_pct:.2f} % |",
        f"| Regime | {', '.join(m.regimes) or '–'} |",
    ]


def render(title: str, data_info: dict[str, object], full: Metrics, folds: list[Fold], oos: Metrics,
           gate: GateResult, versions: dict[str, str]) -> str:
    lines = [f"# {title}", "", f"Erstellt: {datetime.now(UTC):%Y-%m-%d %H:%M} UTC", "",
             "> Ergebnisse aus der Vergangenheit sind keine Gewinnzusage. Kosten sind konservativ modelliert;",
             "> echte Ausführung kann schlechter sein.", "", "## Daten", ""]
    lines += [f"- {k}: {v}" for k, v in data_info.items()]
    lines += ["", "## Strategie-Versionen", ""] + [f"- {k}: `{v}`" for k, v in versions.items()]
    lines += ["", "## Gesamter Zeitraum (In-Sample, nur Orientierung)", "", "| Kennzahl | Wert |", "|---|---|"]
    lines += _fmt(full)
    lines += ["", "## Walk-Forward", ""]
    if not folds:
        lines.append("Kein Fold hatte genug In-Sample-Trades – keine Aussage möglich.")
    for i, f in enumerate(folds, 1):
        lines.append(f"- Fold {i}: Training {f.train[0]:%m-%d %H:%M}–{f.train[1]:%m-%d %H:%M}, "
                     f"Test bis {f.test[1]:%m-%d %H:%M}, gewählt `{f.chosen}`: IS {f.in_sample.trades} Trades "
                     f"/ {f.in_sample.expectancy_eur:.3f} €, OOS {f.out_of_sample.trades} Trades / "
                     f"{f.out_of_sample.expectancy_eur:.3f} €")
    lines += ["", "## Out-of-Sample gesamt", "", "| Kennzahl | Wert |", "|---|---|"] + _fmt(oos)
    lines += ["", "## Profitabilitäts-Gate", "", f"**{'BESTANDEN' if gate.passed else 'NICHT BESTANDEN'}**", ""]
    lines += [f"- {r}" for r in gate.reasons]
    return "\n".join(lines) + "\n"


def write(out_dir: Path, text: str) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    p = out_dir / f"backtest_{datetime.now(UTC):%Y%m%d_%H%M%S}.md"
    p.write_text(text, encoding="utf-8")
    return p


def metrics_json(m: Metrics) -> dict[str, object]:
    d = asdict(m)
    d["regimes"] = list(m.regimes)
    return d
