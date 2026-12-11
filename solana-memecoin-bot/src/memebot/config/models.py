"""Pydantic-Modelle der Konfiguration inklusive Prüfung gegen die festen Grenzen."""

from __future__ import annotations

import re
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from memebot.config import hard_limits as hl


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


# ---------------------------------------------------------------- trading.yaml
class Capital(_Strict):
    start_eur: Decimal = Field(gt=0)
    trading_eur: Decimal = Field(ge=0)
    strategic_reserve_eur: Decimal = Field(ge=0)
    fee_reserve_eur: Decimal = Field(gt=0)
    free_capital_asset: Literal["USDC", "SOL", "EURC"] = "USDC"

    @model_validator(mode="after")
    def _sum_matches(self) -> Capital:
        total = self.trading_eur + self.strategic_reserve_eur + self.fee_reserve_eur
        if total != self.start_eur:
            raise ValueError(
                f"Kapitalaufteilung ({total} €) muss dem Startkapital ({self.start_eur} €) entsprechen"
            )
        return self


class Session(_Strict):
    buy_stop_before_end_min: int = Field(ge=0, le=240)


class Paper(_Strict):
    simulated_latency_sec: tuple[float, float]
    simulated_tx_failure_rate: float = Field(ge=0, le=0.5)
    slippage_surcharge_bps: int = Field(ge=0, le=500)
    priority_fee_lamports: int = Field(ge=0, le=10_000_000)
    seed: int | None = None

    @field_validator("simulated_latency_sec")
    @classmethod
    def _ordered(cls, v: tuple[float, float]) -> tuple[float, float]:
        if not 0 <= v[0] <= v[1] <= 60:
            raise ValueError("simulated_latency_sec muss [min, max] mit 0 <= min <= max <= 60 sein")
        return v


class MinActivity(_Strict):
    volume_h1_usd: float = Field(ge=0)
    txns_h1: int = Field(ge=0)


class MinFilter(_Strict):
    min_liquidity_usd: float = Field(gt=0)
    min_age_min: int = Field(ge=0)
    quote_mints: tuple[str, ...] = Field(min_length=1)


class Collapse(_Strict):
    price_drop_from_peak_pct: float = Field(gt=0, le=100)
    liquidity_drop_from_peak_pct: float = Field(gt=0, le=100)


class Scanner(_Strict):
    pumpportal_enabled: bool = True
    geckoterminal_poll_sec: int = Field(ge=15)
    dexscreener_profiles_poll_sec: int = Field(ge=15)
    snapshot_interval_young_sec: int = Field(ge=15)
    snapshot_interval_sec: int = Field(ge=30)
    young_age_min: int = Field(ge=1)
    max_tracked: int = Field(ge=1, le=2000)
    min_activity: MinActivity
    min_filter: MinFilter
    sellability_test_eur: Decimal = Field(gt=0, le=hl.MAX_POSITION_EUR)
    drop_after_inactive_min: int = Field(ge=5)
    max_track_hours: int = Field(ge=1)
    collapse: Collapse


class Runtime(_Strict):
    monitor_sec: int = Field(ge=5, le=120)
    security_loop_sec: int = Field(ge=10, le=600)
    security_max_per_loop: int = Field(ge=1, le=50)
    scoring_loop_sec: int = Field(ge=30, le=1800)
    strategy_history_hours: int = Field(ge=1, le=72)
    status_every_min: int = Field(ge=5, le=1440)
    wallet_loop_sec: int = Field(ge=60, le=3600)
    wallet_pools_per_loop: int = Field(ge=1, le=20)
    analysis_loop_sec: int = Field(ge=60, le=3600)


class Notify(_Strict):
    telegram_enabled: bool = False
    telegram_chat_id: int | None = None
    telegram_min_interval_sec: float = Field(ge=1, le=60)

    @model_validator(mode="after")
    def _chat(self) -> Notify:
        if self.telegram_enabled and self.telegram_chat_id is None:
            raise ValueError("notify: telegram_enabled braucht telegram_chat_id")
        return self


class Mobile(_Strict):
    """Handy-App (PWA). Der Server lauscht nur auf 127.0.0.1; Fernzugriff nur über ``tailscale serve``."""

    enabled: bool = False
    port: int = Field(default=8765, ge=1024, le=65535)
    hostname: str | None = None          # z. B. "mein-pc.tail1234.ts.net" (optional, sonst jede *.ts.net)
    tailscale_login: str | None = None   # z. B. "du@example.com": nur dieser Tailscale-Nutzer (empfohlen)
    pairing_ttl_min: int = Field(default=10, ge=1, le=30)
    device_days: int = Field(default=30, ge=1, le=90)

    @model_validator(mode="after")
    def _host(self) -> Mobile:
        if self.hostname is not None:
            h = self.hostname.strip().lower()
            if not re.fullmatch(r"[a-z0-9-]+(\.[a-z0-9-]+)*\.ts\.net", h):
                raise ValueError("mobile.hostname muss ein Tailscale-Name wie 'pc.tail1234.ts.net' sein")
            object.__setattr__(self, "hostname", h)
        if self.tailscale_login is not None:
            object.__setattr__(self, "tailscale_login", self.tailscale_login.strip().lower())
        return self


class TradingConfig(_Strict):
    mode: Literal["paper", "live"] = "paper"
    base_currency: Literal["EUR"] = "EUR"
    capital: Capital
    session: Session
    paper: Paper
    scanner: Scanner
    runtime: Runtime
    notify: Notify
    mobile: Mobile = Field(default_factory=Mobile)


# ---------------------------------------------------------------- risk.yaml
class Cooldown(_Strict):
    after_consecutive_losses: int = Field(ge=1)
    pause_min: int = Field(ge=0)
    stop_for_day_after_losses: int = Field(ge=1)


class StopLoss(_Strict):
    min_pct: Decimal = Field(ge=hl.MIN_STOP_LOSS_PCT, le=hl.MAX_STOP_LOSS_PCT)
    max_pct: Decimal = Field(ge=hl.MIN_STOP_LOSS_PCT, le=hl.MAX_STOP_LOSS_PCT)
    method: Literal["atr", "fixed"] = "atr"

    @model_validator(mode="after")
    def _ordered(self) -> StopLoss:
        if self.min_pct > self.max_pct:
            raise ValueError("stop_loss.min_pct darf nicht größer als max_pct sein")
        return self


class Execution(_Strict):
    max_slippage_bps: int = Field(gt=0, le=hl.MAX_SLIPPAGE_BPS)
    max_price_impact_pct: Decimal = Field(gt=0, le=hl.MAX_PRICE_IMPACT_PCT)
    max_roundtrip_loss_pct: Decimal = Field(gt=0, le=hl.MAX_ROUNDTRIP_LOSS_PCT)
    max_quote_age_sec: int = Field(gt=0, le=60)
    max_price_deviation_pct: Decimal = Field(gt=0, le=Decimal("10"))
    max_new_tx_per_intent: int = Field(ge=1, le=hl.MAX_NEW_TX_PER_INTENT)


class Security(_Strict):
    max_risk_score: int = Field(ge=0, le=hl.MAX_SECURITY_RISK_SCORE)
    min_data_quality: Decimal = Field(ge=hl.MIN_DATA_QUALITY, le=1)
    min_independent_security_sources: int = Field(ge=hl.MIN_INDEPENDENT_SECURITY_SOURCES)
    recheck_interval_min: int = Field(ge=1, le=60)


class Exits(_Strict):
    """Exit Engine (Plan 7.3). Prozentwerte relativ zum Einstiegspreis."""

    tp1_pct: Decimal = Field(gt=0)
    tp1_sell_pct: Decimal = Field(gt=0, lt=100)
    tp2_pct: Decimal = Field(gt=0)
    tp2_sell_pct: Decimal = Field(gt=0, lt=100)
    breakeven_after_tp1: bool = True
    trailing_atr_mult: Decimal = Field(gt=0)
    trailing_min_pct: Decimal = Field(gt=0)
    trailing_max_pct: Decimal = Field(gt=0, le=hl.MAX_STOP_LOSS_PCT)
    atr_stop_mult: Decimal = Field(gt=0)
    max_hold_hours: int = Field(ge=1, le=168)
    momentum_exit_score: int = Field(ge=0, le=100)
    momentum_exit_buy_share: Decimal = Field(ge=0, le=1)

    @model_validator(mode="after")
    def _consistent(self) -> Exits:
        if self.tp1_pct >= self.tp2_pct:
            raise ValueError("exits: tp1_pct muss kleiner als tp2_pct sein")
        if self.tp1_sell_pct + self.tp2_sell_pct >= 100:
            raise ValueError("exits: Teilverkäufe müssen zusammen < 100 % sein (Rest läuft mit Trailing)")
        if self.trailing_min_pct > self.trailing_max_pct:
            raise ValueError("exits: trailing_min_pct > trailing_max_pct")
        return self


class RiskConfig(_Strict):
    risk_per_trade_pct: Decimal = Field(gt=0, le=hl.MAX_RISK_PER_TRADE_PCT)
    max_risk_per_trade_eur: Decimal = Field(gt=0, le=hl.MAX_RISK_PER_TRADE_EUR)
    daily_loss_limit_pct: Decimal = Field(gt=0, le=hl.MAX_DAILY_LOSS_PCT)
    weekly_loss_limit_pct: Decimal = Field(gt=0, le=hl.MAX_WEEKLY_LOSS_PCT)
    max_open_positions: int = Field(ge=1, le=hl.MAX_OPEN_POSITIONS)
    max_position_eur: Decimal = Field(gt=0, le=hl.MAX_POSITION_EUR)
    min_position_eur: Decimal = Field(gt=0)
    max_total_invested_pct: Decimal = Field(gt=0, le=hl.MAX_TOTAL_INVESTED_PCT)
    max_per_coin_pct: Decimal = Field(gt=0, le=hl.MAX_PER_COIN_PCT)
    min_reward_risk_ratio: Decimal = Field(ge=hl.MIN_REWARD_RISK_RATIO)
    stop_loss: StopLoss
    cooldown: Cooldown
    execution: Execution
    security: Security
    exits: Exits

    @model_validator(mode="after")
    def _consistent(self) -> RiskConfig:
        if self.min_position_eur > self.max_position_eur:
            raise ValueError("min_position_eur darf nicht größer als max_position_eur sein")
        if self.weekly_loss_limit_pct < self.daily_loss_limit_pct:
            raise ValueError("Wochenverlustlimit darf nicht kleiner als das Tageslimit sein")
        return self


# ---------------------------------------------------------------- strategies.yaml
SCORE_CRITERIA = (
    "momentum", "volume", "liquidity", "buy_sell_ratio",
    "holder_growth", "wallet_analysis", "market_structure", "social",
)


class Scoring(_Strict):
    weights: dict[str, int]
    min_score_candidate: int = Field(ge=50, le=100)

    @field_validator("weights")
    @classmethod
    def _weights_valid(cls, v: dict[str, int]) -> dict[str, int]:
        if set(v) != set(SCORE_CRITERIA):
            missing = set(SCORE_CRITERIA) - set(v)
            extra = set(v) - set(SCORE_CRITERIA)
            raise ValueError(f"Gewichte unvollständig/unbekannt: fehlend={missing}, unbekannt={extra}")
        if any(w < 0 for w in v.values()):
            raise ValueError("Gewichte dürfen nicht negativ sein")
        if sum(v.values()) != 100:
            raise ValueError(f"Summe der Gewichte muss 100 sein, ist {sum(v.values())}")
        return v


class StrategySwitch(_Strict):
    enabled: bool


class ProfitabilityGate(_Strict):
    min_trades: int = Field(ge=30)
    min_profit_factor: Decimal = Field(gt=1)
    max_drawdown_pct: Decimal = Field(gt=0, le=30)
    require_positive_oos_expectancy: Literal[True] = True
    min_regimes: int = Field(ge=1)


class Regime(_Strict):
    """Schwellen des Regime-Detektors (Plan 7.4). Prozentwerte als Prozent (−5 = −5 %)."""

    crash_sol_h1_pct: float = Field(lt=0)
    crash_sol_h24_pct: float = Field(lt=0)
    crash_rug_rate: float = Field(gt=0, le=1)
    crash_breadth_max: float = Field(ge=0, le=1)
    risk_off_sol_h24_pct: float = Field(lt=0)
    risk_off_breadth_max: float = Field(ge=0, le=1)
    risk_off_rug_rate: float = Field(gt=0, le=1)
    risk_on_sol_h24_min_pct: float
    risk_on_breadth_min: float = Field(ge=0, le=1)
    risk_on_rug_rate_max: float = Field(ge=0, le=1)
    min_sample: int = Field(ge=5)
    confirmations_up: int = Field(ge=2)
    neutral_size_factor: Decimal = Field(gt=0, le=1)
    neutral_max_positions: int = Field(ge=1, le=hl.MAX_OPEN_POSITIONS)

    @model_validator(mode="after")
    def _ordered(self) -> Regime:
        if not self.crash_sol_h24_pct < self.risk_off_sol_h24_pct < self.risk_on_sol_h24_min_pct:
            raise ValueError("regime: crash < risk_off < risk_on (SOL 24h) verletzt")
        if not self.crash_breadth_max < self.risk_off_breadth_max < self.risk_on_breadth_min:
            raise ValueError("regime: Breite crash < risk_off < risk_on verletzt")
        if not self.risk_on_rug_rate_max < self.risk_off_rug_rate <= self.crash_rug_rate:
            raise ValueError("regime: Rug-Rate risk_on < risk_off <= crash verletzt")
        return self


class SmartMoney(_Strict):
    horizon_min: int = Field(ge=15, le=1440)
    hit_pct: float = Field(gt=0)
    miss_pct: float = Field(lt=0, gt=-100)
    min_tokens: int = Field(ge=3)
    smart_score: float = Field(ge=50, le=100)
    window_min: int = Field(ge=5, le=720)
    bot_trades_per_day: float = Field(gt=0)
    lookback_days: int = Field(ge=1, le=30)


class StrategiesConfig(_Strict):
    scoring: Scoring
    regime: Regime
    smart_money: SmartMoney
    strategies: dict[Literal["early_momentum", "breakout", "trend_following"], StrategySwitch]
    profitability_gate: ProfitabilityGate


class AppConfig(_Strict):
    trading: TradingConfig
    risk: RiskConfig
    strategies: StrategiesConfig
    config_hash: str
