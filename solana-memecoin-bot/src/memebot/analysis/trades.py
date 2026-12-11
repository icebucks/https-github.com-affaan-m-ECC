"""Ordnet jedem abgeschlossenen Trade nachvollziehbare Kategorien zu (reine Regeln, kein Sprachmodell).

Benutzt werden nur Daten, die zum Analysezeitpunkt vorliegen: Kursverlauf vor dem Einstieg, während
der Haltedauer und bis zu ``after`` nach dem Ausstieg (für „zu früh verkauft“ und „Stop zu eng“).
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, field
from datetime import datetime, timedelta

NEGATIVE = {"rug_oder_einbruch", "stop_zu_eng", "fomo_einstieg", "gewinn_verschenkt", "zu_frueh_verkauft",
            "kosten_frassen_gewinn", "regime_verschlechtert", "schwaches_signal", "zeitablauf"}

TEXT = {
    "rug_oder_einbruch": "Sicherheitsalarm, Einbruch oder keine Verkaufsroute – Ausstieg erzwungen.",
    "stop_zu_eng": "Stop ausgelöst, danach stieg der Kurs über den Einstieg: Stop womöglich zu eng.",
    "fomo_einstieg": "Einstieg nach starkem Anstieg in der Stunde davor (FOMO).",
    "gewinn_verschenkt": "Zwischenzeitlich deutlich im Gewinn, am Ende Verlust.",
    "zu_frueh_verkauft": "Nach dem Verkauf stieg der Kurs noch kräftig weiter.",
    "kosten_frassen_gewinn": "Kursbewegung positiv, Gebühren und Slippage machten daraus Verlust.",
    "regime_verschlechtert": "Marktregime verschlechterte sich während der Haltedauer.",
    "schwaches_signal": "Verlust bei niedrigem Score zum Einstieg.",
    "zeitablauf": "Maximale Haltedauer erreicht.",
    "momentum_verfall": "Ausstieg wegen nachlassendem Kaufdruck.",
    "sauber": "Gewinn ohne erkennbare Fehler.",
    "verlust_ohne_muster": "Verlust ohne eindeutige Ursache (normales Risiko).",
}


@dataclass(frozen=True)
class TradeFacts:
    entry_ts: datetime
    exit_ts: datetime
    entry_price: float
    pnl_eur: float
    cost_eur: float
    exit_reason: str
    mfe_pct: float
    mae_pct: float
    roundtrip_cost_pct: float
    score_at_entry: float | None
    tp1_pct: float
    path: Sequence[tuple[datetime, float]]                   # Kursverlauf (USD), aufsteigend
    regimes: Sequence[tuple[datetime, str]] = field(default_factory=tuple)


@dataclass(frozen=True)
class Analysis:
    categories: tuple[str, ...]
    metrics: dict[str, float | None]
    explanation: str


def _window(path: Sequence[tuple[datetime, float]], a: datetime, b: datetime) -> list[float]:
    return [p for t, p in path if a <= t <= b]


def analyse(f: TradeFacts, *, fomo_runup_pct: float = 50, after: timedelta = timedelta(hours=2),
            weak_score: float = 70) -> Analysis:
    cats: list[str] = []
    pnl_pct = f.pnl_eur / f.cost_eur * 100 if f.cost_eur else 0.0
    before = _window(f.path, f.entry_ts - timedelta(hours=1), f.entry_ts)
    runup = (f.entry_price / min(before) - 1) * 100 if before and min(before) > 0 else None
    post = _window(f.path, f.exit_ts, f.exit_ts + after)
    exit_px = post[0] if post else None
    post_max = max(post) if post else None
    post_vs_entry = (post_max / f.entry_price - 1) * 100 if post_max else None
    post_vs_exit = (post_max / exit_px - 1) * 100 if post_max and exit_px else None
    r = f.exit_reason
    if r.startswith(("sicherheitsalarm", "liquiditaet_oder_preis_eingebrochen", "nicht_verkaufbar")):
        cats.append("rug_oder_einbruch")
    if r == "stop_loss" and post_vs_entry is not None and post_vs_entry >= 10:
        cats.append("stop_zu_eng")
    if runup is not None and runup >= fomo_runup_pct and pnl_pct < 0:
        cats.append("fomo_einstieg")
    if f.mfe_pct >= f.tp1_pct and pnl_pct < 0:
        cats.append("gewinn_verschenkt")
    if pnl_pct > 0 and post_vs_exit is not None and post_vs_exit >= 50:
        cats.append("zu_frueh_verkauft")
    if pnl_pct <= 0 and f.mfe_pct > 0 and f.roundtrip_cost_pct >= abs(pnl_pct):
        cats.append("kosten_frassen_gewinn")
    if any(f.entry_ts <= t <= f.exit_ts and reg in ("RISK_OFF", "CRASH") for t, reg in f.regimes):
        cats.append("regime_verschlechtert")
    if pnl_pct < 0 and f.score_at_entry is not None and f.score_at_entry < weak_score:
        cats.append("schwaches_signal")
    if r == "max_haltedauer":
        cats.append("zeitablauf")
    if r == "momentum_verfall":
        cats.append("momentum_verfall")
    if not any(c in NEGATIVE for c in cats):
        cats.append("sauber" if pnl_pct > 0 else "verlust_ohne_muster")
    metrics: dict[str, float | None] = {
        "pnl_pct": round(pnl_pct, 2), "anstieg_1h_vor_einstieg_pct": None if runup is None else round(runup, 2),
        "max_nach_ausstieg_vs_einstieg_pct": None if post_vs_entry is None else round(post_vs_entry, 2),
        "max_nach_ausstieg_vs_ausstieg_pct": None if post_vs_exit is None else round(post_vs_exit, 2),
        "mfe_pct": f.mfe_pct, "mae_pct": f.mae_pct,
        "haltedauer_min": round((f.exit_ts - f.entry_ts).total_seconds() / 60),
    }
    return Analysis(tuple(cats), metrics, " ".join(TEXT[c] for c in cats))
