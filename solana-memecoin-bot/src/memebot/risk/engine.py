"""Unabhängige Risk Engine – letzte Instanz vor jeder Order (Plan 7.5).

Dieses Modul importiert absichtlich nichts aus Strategien, Scoring oder Ausführung (durch einen
Architekturtest abgesichert). Es bekommt eine ``OrderIntent`` und einen Portfolio-Schnappschuss und
liefert ``Decision``: Freigabe mit Größe oder Ablehnung mit allen Gründen.

Bezugsgrößen:
- Kontowert (``account_equity``): Startkapital 500 € + realisierte + unrealisierte Ergebnisse.
  Basis für Risiko pro Trade sowie Tages- und Wochenlimit.
- Handelskapital (``trading_equity``): 400 € + Ergebnisse. Basis für Investitionsquote und Coin-Limit.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from decimal import ROUND_DOWN, Decimal

from memebot.config import hard_limits as hl
from memebot.config.models import RiskConfig

D0 = Decimal(0)
CENT = Decimal("0.01")
SLIPPAGE_BUFFER_PCT = Decimal("1.0")   # Puffer für Slippage über den Quote hinaus


@dataclass(frozen=True)
class OrderIntent:
    mint: str
    strategy: str
    security_class: str
    risk_score: int
    data_quality: Decimal
    stop_pct: Decimal                  # Abstand des initialen Stops in %
    roundtrip_cost_pct: Decimal        # Roundtrip-Verlust laut Quotes + Gebühren in %
    expected_reward_pct: Decimal       # erwarteter Bruttogewinn laut Strategie in %
    liquidity_cap_eur: Decimal | None  # max. Größe bei Preiswirkung ≤ Limit (None = unbekannt)
    is_buy: bool = True
    manual_approval: bool = False      # vom Menschen freigegeben (nur WARNING, siehe hard_limits)


@dataclass(frozen=True)
class OpenPosition:
    mint: str
    cost_eur: Decimal
    unrealized_eur: Decimal


@dataclass(frozen=True)
class PortfolioSnapshot:
    now: datetime
    start_eur: Decimal
    trading_eur: Decimal
    cash_free_eur: Decimal
    realized_total_eur: Decimal
    positions: tuple[OpenPosition, ...]
    day_start_equity: Decimal
    week_start_equity: Decimal
    consecutive_losses: int
    last_loss_at: datetime | None
    losses_today: int
    can_open_positions: bool           # Handel an, Käufe nicht blockiert, kein Notfall
    session_end_at: datetime | None = None

    @property
    def unrealized_eur(self) -> Decimal:
        return sum((p.unrealized_eur for p in self.positions), D0)

    @property
    def invested_eur(self) -> Decimal:
        return sum((p.cost_eur for p in self.positions), D0)

    @property
    def account_equity(self) -> Decimal:
        return self.start_eur + self.realized_total_eur + self.unrealized_eur

    @property
    def trading_equity(self) -> Decimal:
        return self.trading_eur + self.realized_total_eur + self.unrealized_eur


@dataclass(frozen=True)
class Decision:
    approved: bool
    size_eur: Decimal = D0
    risk_eur: Decimal = D0
    reasons: list[str] = field(default_factory=list)
    limits: dict[str, str] = field(default_factory=dict)
    kill_switch: str | None = None     # gesetzt, wenn ein Verlustlimit erreicht ist


def loss_limit_breach(snap: PortfolioSnapshot, cfg: RiskConfig) -> str | None:
    eq = snap.account_equity
    if snap.day_start_equity > 0:
        day = (eq / snap.day_start_equity - 1) * 100
        if day <= -cfg.daily_loss_limit_pct:
            return f"Tagesverlust {day:.2f} % ≤ −{cfg.daily_loss_limit_pct} %"
    if snap.week_start_equity > 0:
        week = (eq / snap.week_start_equity - 1) * 100
        if week <= -cfg.weekly_loss_limit_pct:
            return f"Wochenverlust {week:.2f} % ≤ −{cfg.weekly_loss_limit_pct} %"
    return None


def evaluate(  # noqa: C901 - bewusst eine lineare Prüfliste
    intent: OrderIntent, snap: PortfolioSnapshot, cfg: RiskConfig, *,
    regime_factor: Decimal, regime_max_positions: int, buy_stop_before_end: timedelta,
) -> Decision:
    reasons: list[str] = []
    limits: dict[str, str] = {}
    if not intent.is_buy:
        return Decision(False, reasons=["Risk Engine gibt nur Käufe frei; Verkäufe laufen über die Exit Engine"])

    # ---------------------------------------------------------------- Zustand
    if not snap.can_open_positions:
        reasons.append("Handel aus, Käufe blockiert oder Notfall aktiv")
    if snap.session_end_at is not None and snap.now >= snap.session_end_at - buy_stop_before_end:
        reasons.append("Sitzungsende naht – keine neuen Käufe")
    breach = loss_limit_breach(snap, cfg)
    if breach:
        reasons.append(breach)

    # ---------------------------------------------------------------- Sicherheit / Daten
    manual = intent.manual_approval and intent.security_class in hl.MANUAL_APPROVAL_CLASSES
    if manual:
        if intent.risk_score > hl.MANUAL_APPROVAL_MAX_RISK_SCORE:
            reasons.append(f"Rug-Risk-Score {intent.risk_score} > {hl.MANUAL_APPROVAL_MAX_RISK_SCORE} "
                           "(Grenze für manuelle Freigabe)")
    else:
        if intent.security_class in hl.NEVER_AUTO_BUY or intent.security_class != "SAFE":
            reasons.append(f"Sicherheitsklasse {intent.security_class} – kein automatischer Kauf")
        if intent.risk_score > cfg.security.max_risk_score:
            reasons.append(f"Rug-Risk-Score {intent.risk_score} > {cfg.security.max_risk_score}")
    if intent.data_quality < cfg.security.min_data_quality:
        reasons.append(f"Datenqualität {intent.data_quality:.2f} < {cfg.security.min_data_quality}")

    # ---------------------------------------------------------------- Portfolio
    max_pos = min(cfg.max_open_positions, regime_max_positions, hl.MAX_OPEN_POSITIONS)
    if regime_factor <= 0 or max_pos <= 0:
        reasons.append("Marktregime erlaubt keine Käufe")
    elif len(snap.positions) >= max_pos:
        reasons.append(f"{len(snap.positions)} offene Positionen ≥ Maximum {max_pos}")
    if any(p.mint == intent.mint for p in snap.positions):
        reasons.append("Position in diesem Token besteht bereits (kein Nachkauf)")

    # ---------------------------------------------------------------- Cooldown
    cd = cfg.cooldown
    if snap.losses_today >= cd.stop_for_day_after_losses:
        reasons.append(f"{snap.losses_today} Verluste heute – Pause bis morgen")
    elif (snap.consecutive_losses >= cd.after_consecutive_losses and snap.last_loss_at is not None
          and snap.now - snap.last_loss_at < timedelta(minutes=cd.pause_min)):
        reasons.append(f"{snap.consecutive_losses} Verluste in Folge – Pause {cd.pause_min} min")

    # ---------------------------------------------------------------- Stop / Chance-Risiko
    if not (cfg.stop_loss.min_pct <= intent.stop_pct <= cfg.stop_loss.max_pct):
        reasons.append(f"Stop {intent.stop_pct} % außerhalb [{cfg.stop_loss.min_pct}, {cfg.stop_loss.max_pct}] %")
    if intent.roundtrip_cost_pct > cfg.execution.max_roundtrip_loss_pct:
        reasons.append(f"Roundtrip-Kosten {intent.roundtrip_cost_pct:.2f} % über Limit")
    net_risk = intent.stop_pct + intent.roundtrip_cost_pct + SLIPPAGE_BUFFER_PCT
    net_reward = intent.expected_reward_pct - intent.roundtrip_cost_pct
    rr = net_reward / net_risk if net_risk > 0 else D0
    limits["chance_risiko"] = f"{rr:.2f}"
    if rr < cfg.min_reward_risk_ratio:
        reasons.append(f"Netto-Chance/Risiko {rr:.2f} < {cfg.min_reward_risk_ratio}")

    # ---------------------------------------------------------------- Größe
    acct = snap.account_equity
    risk_budget = min(cfg.max_risk_per_trade_eur, hl.MAX_RISK_PER_TRADE_EUR,
                      acct * cfg.risk_per_trade_pct / 100)
    caps: dict[str, Decimal] = {
        "risiko": risk_budget / (net_risk / 100) if net_risk > 0 else D0,
        "max_position": min(cfg.max_position_eur, hl.MAX_POSITION_EUR),
        "freies_kapital": snap.cash_free_eur,
        "investitionsquote": snap.trading_equity * cfg.max_total_invested_pct / 100 - snap.invested_eur,
        "pro_coin": snap.trading_equity * cfg.max_per_coin_pct / 100,
    }
    if intent.liquidity_cap_eur is not None:
        caps["liquiditaet"] = intent.liquidity_cap_eur
    else:
        reasons.append("Liquiditätsgrenze unbekannt")
    binding = min(caps, key=lambda k: caps[k])
    size = max(D0, caps[binding]) * min(Decimal(1), regime_factor)
    size = size.quantize(CENT, rounding=ROUND_DOWN)
    for k, v in caps.items():
        limits[k] = f"{v:.2f}"
    limits["bindend"] = binding
    limits["regime_faktor"] = str(regime_factor)
    if size < cfg.min_position_eur:
        reasons.append(f"Positionsgröße {size} € < Minimum {cfg.min_position_eur} € (bindend: {binding})")
    risk_eur = (size * net_risk / 100).quantize(CENT)

    if reasons:
        return Decision(False, reasons=reasons, limits=limits,
                        kill_switch=breach if breach else None)
    return Decision(True, size_eur=size, risk_eur=risk_eur, reasons=[f"freigegeben, bindend: {binding}"],
                    limits=limits)
