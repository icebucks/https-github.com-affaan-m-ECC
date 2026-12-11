"""Datenbankmodelle des Grundsystems (M1).

Weitere Tabellen (Tokens, Snapshots, Orders, Positionen, Journal, Steuer-Lots …) kommen mit den
jeweiligen Meilensteinen über eigene Alembic-Migrationen hinzu.
"""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from sqlalchemy import JSON, Boolean, CheckConstraint, DateTime, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


def utcnow() -> datetime:
    return datetime.now(UTC)


class Base(DeclarativeBase):
    type_annotation_map = {dict[str, Any]: JSON}


class SystemState(Base):
    """Genau eine Zeile (id=1): globaler Betriebszustand."""

    __tablename__ = "system_state"
    __table_args__ = (
        CheckConstraint("id = 1", name="single_row"),
        CheckConstraint("mode IN ('paper', 'live')", name="mode_valid"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, default=1)
    mode: Mapped[str] = mapped_column(String(8), default="paper")
    trading_enabled: Mapped[bool] = mapped_column(Boolean, default=False)
    buys_blocked: Mapped[bool] = mapped_column(Boolean, default=False)
    kill_switch: Mapped[bool] = mapped_column(Boolean, default=False)
    kill_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    live_unlock_required: Mapped[bool] = mapped_column(Boolean, default=True)
    session_end_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)


class ConfigVersion(Base):
    """Jede geladene Konfiguration wird mit Hash und Inhalt festgehalten."""

    __tablename__ = "config_versions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    config_hash: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    content: Mapped[dict[str, Any]] = mapped_column(JSON)
    first_loaded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class AuditLog(Base):
    """Unveränderliches Protokoll aller Zustands- und Einstellungsänderungen (nur INSERT)."""

    __tablename__ = "audit_log"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    ts: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True)
    actor: Mapped[str] = mapped_column(String(32))  # user | system | risk_engine | …
    action: Mapped[str] = mapped_column(String(64))
    details: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)


class ApiHealth(Base):
    __tablename__ = "api_health"

    provider: Mapped[str] = mapped_column(String(32), primary_key=True)
    status: Mapped[str] = mapped_column(String(16), default="unknown")  # ok | degraded | down | unknown
    latency_ms: Mapped[int | None] = mapped_column(Integer, nullable=True)
    error_rate: Mapped[float | None] = mapped_column(nullable=True)
    last_error: Mapped[str | None] = mapped_column(Text, nullable=True)
    checked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class Incident(Base):
    __tablename__ = "incidents"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    ts: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True)
    severity: Mapped[str] = mapped_column(String(16))  # info | warning | critical
    kind: Mapped[str] = mapped_column(String(64))
    message: Mapped[str] = mapped_column(Text)
    data: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    acknowledged: Mapped[bool] = mapped_column(Boolean, default=False)


# ---------------------------------------------------------------- M3: Scanner / Recorder
TOKEN_STATUSES = ("launched", "discovered", "tracking", "candidate", "ignored", "dropped")


class Token(Base):
    __tablename__ = "tokens"

    mint: Mapped[str] = mapped_column(String(64), primary_key=True)
    symbol: Mapped[str | None] = mapped_column(String(64), nullable=True)
    name: Mapped[str | None] = mapped_column(String(128), nullable=True)
    first_seen_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True)
    first_source: Mapped[str] = mapped_column(String(32))
    launch_source: Mapped[str | None] = mapped_column(String(32), nullable=True)  # pumpfun | …
    status: Mapped[str] = mapped_column(String(16), index=True)
    status_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    status_changed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    pair_created_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    last_snapshot_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    last_active_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    peak_price_usd: Mapped[float | None] = mapped_column(nullable=True)
    peak_liquidity_usd: Mapped[float | None] = mapped_column(nullable=True)
    collapsed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    roundtrip_loss_pct: Mapped[float | None] = mapped_column(nullable=True)
    sellability_checked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    security_class: Mapped[str | None] = mapped_column(String(16), nullable=True)
    risk_score: Mapped[int | None] = mapped_column(Integer, nullable=True)
    security_checked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    last_score: Mapped[float | None] = mapped_column(nullable=True)
    last_data_quality: Mapped[float | None] = mapped_column(nullable=True)
    decimals: Mapped[int | None] = mapped_column(Integer, nullable=True)


class Pool(Base):
    __tablename__ = "pools"

    address: Mapped[str] = mapped_column(String(64), primary_key=True)
    mint: Mapped[str] = mapped_column(String(64), index=True)
    dex: Mapped[str | None] = mapped_column(String(32), nullable=True)
    quote_mint: Mapped[str | None] = mapped_column(String(64), nullable=True)
    created_at_chain: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    first_seen_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    source: Mapped[str] = mapped_column(String(32))


class MarketSnapshot(Base):
    __tablename__ = "market_snapshots"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    mint: Mapped[str] = mapped_column(String(64), index=True)
    ts: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    source: Mapped[str] = mapped_column(String(32))
    pair_address: Mapped[str] = mapped_column(String(64))
    dex: Mapped[str | None] = mapped_column(String(32), nullable=True)
    price_usd: Mapped[float | None] = mapped_column(nullable=True)
    price_native: Mapped[float | None] = mapped_column(nullable=True)
    liquidity_usd: Mapped[float | None] = mapped_column(nullable=True)
    market_cap_usd: Mapped[float | None] = mapped_column(nullable=True)
    fdv_usd: Mapped[float | None] = mapped_column(nullable=True)
    buys_m5: Mapped[int | None] = mapped_column(nullable=True)
    sells_m5: Mapped[int | None] = mapped_column(nullable=True)
    vol_m5: Mapped[float | None] = mapped_column(nullable=True)
    chg_m5: Mapped[float | None] = mapped_column(nullable=True)
    buys_h1: Mapped[int | None] = mapped_column(nullable=True)
    sells_h1: Mapped[int | None] = mapped_column(nullable=True)
    vol_h1: Mapped[float | None] = mapped_column(nullable=True)
    chg_h1: Mapped[float | None] = mapped_column(nullable=True)
    vol_h6: Mapped[float | None] = mapped_column(nullable=True)
    chg_h6: Mapped[float | None] = mapped_column(nullable=True)
    vol_h24: Mapped[float | None] = mapped_column(nullable=True)
    chg_h24: Mapped[float | None] = mapped_column(nullable=True)
    windows_distinct: Mapped[bool] = mapped_column(Boolean)
    quality_flags: Mapped[list[str]] = mapped_column(JSON, default=list)


class TokenEvent(Base):
    __tablename__ = "token_events"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    mint: Mapped[str] = mapped_column(String(64), index=True)
    ts: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True)
    kind: Mapped[str] = mapped_column(String(32))
    data: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)


class RecorderCycle(Base):
    __tablename__ = "recorder_cycles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    ts: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True)
    tokens_polled: Mapped[int] = mapped_column(Integer)
    snapshots_written: Mapped[int] = mapped_column(Integer)
    errors: Mapped[int] = mapped_column(Integer)
    duration_ms: Mapped[int] = mapped_column(Integer)


# ---------------------------------------------------------------- M4: Security
class SecurityReportRow(Base):
    __tablename__ = "security_reports"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    mint: Mapped[str] = mapped_column(String(64), index=True)
    ts: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True)
    classification: Mapped[str] = mapped_column(String(16))
    risk_score: Mapped[int] = mapped_column(Integer)
    data_complete: Mapped[bool] = mapped_column(Boolean)
    total_holders: Mapped[int | None] = mapped_column(Integer, nullable=True)
    top10_pct: Mapped[float | None] = mapped_column(nullable=True)
    report: Mapped[dict[str, Any]] = mapped_column(JSON)


# ---------------------------------------------------------------- M5: Scoring / Regime
class TokenScore(Base):
    __tablename__ = "token_scores"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    mint: Mapped[str] = mapped_column(String(64), index=True)
    ts: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True)
    score: Mapped[float] = mapped_column()
    data_quality: Mapped[float] = mapped_column()
    category: Mapped[str] = mapped_column(String(16))
    detail: Mapped[dict[str, Any]] = mapped_column(JSON)


class RegimeHistory(Base):
    __tablename__ = "regime_history"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    ts: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True)
    raw: Mapped[str] = mapped_column(String(16))
    effective: Mapped[str] = mapped_column(String(16))
    inputs: Mapped[dict[str, Any]] = mapped_column(JSON)


# ---------------------------------------------------------------- M6: Portfolio / Orders
ORDER_STATES = (
    "CREATED", "RISK_APPROVED", "QUOTED", "VALIDATED", "SIGNED", "SUBMITTED", "CONFIRMED", "RECONCILED",
    "REJECTED", "FAILED", "EXPIRED", "STUCK",
)
POSITION_STATUSES = ("pending", "open", "closed", "unsellable", "failed")


class Position(Base):
    __tablename__ = "positions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    mint: Mapped[str] = mapped_column(String(64), index=True)
    symbol: Mapped[str | None] = mapped_column(String(64), nullable=True)
    mode: Mapped[str] = mapped_column(String(8))
    status: Mapped[str] = mapped_column(String(16), index=True)
    strategy: Mapped[str] = mapped_column(String(32))
    strategy_version: Mapped[str] = mapped_column(String(32))
    opened_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    closed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    decimals: Mapped[int] = mapped_column(Integer)
    qty_initial: Mapped[int] = mapped_column(Integer, default=0)
    qty_remaining: Mapped[int] = mapped_column(Integer, default=0)
    entry_price_usd: Mapped[float | None] = mapped_column(nullable=True)
    cost_eur: Mapped[float] = mapped_column(default=0.0)          # Einstand inkl. Kaufgebühren
    cost_remaining_eur: Mapped[float] = mapped_column(default=0.0)  # anteiliger Einstand der Restmenge
    proceeds_eur: Mapped[float] = mapped_column(default=0.0)      # Verkaufserlöse netto
    fees_eur: Mapped[float] = mapped_column(default=0.0)
    realized_pnl_eur: Mapped[float] = mapped_column(default=0.0)
    planned_size_eur: Mapped[float] = mapped_column()
    risk_eur: Mapped[float] = mapped_column()
    stop_pct: Mapped[float] = mapped_column()
    stop_price_usd: Mapped[float | None] = mapped_column(nullable=True)
    high_water_usd: Mapped[float | None] = mapped_column(nullable=True)
    tp_stage: Mapped[int] = mapped_column(Integer, default=0)
    trailing_active: Mapped[bool] = mapped_column(Boolean, default=False)
    atr_pct: Mapped[float] = mapped_column()
    roundtrip_cost_pct: Mapped[float] = mapped_column()
    regime_at_entry: Mapped[str] = mapped_column(String(16))
    entry_context: Mapped[dict[str, Any]] = mapped_column(JSON)   # Score, Sicherheit, Signal, Gründe
    exit_reason: Mapped[str | None] = mapped_column(String(64), nullable=True)
    last_price_usd: Mapped[float | None] = mapped_column(nullable=True)
    last_price_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    mae_pct: Mapped[float] = mapped_column(default=0.0)   # größter Buchverlust
    mfe_pct: Mapped[float] = mapped_column(default=0.0)   # größter Buchgewinn


class Order(Base):
    __tablename__ = "orders"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    idempotency_key: Mapped[str] = mapped_column(String(128), unique=True)
    position_id: Mapped[int] = mapped_column(Integer, index=True)
    mint: Mapped[str] = mapped_column(String(64))
    side: Mapped[str] = mapped_column(String(4))
    stage: Mapped[str] = mapped_column(String(32))
    mode: Mapped[str] = mapped_column(String(8))
    state: Mapped[str] = mapped_column(String(16), index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    amount_in_raw: Mapped[int] = mapped_column(Integer)
    expected_out_raw: Mapped[int | None] = mapped_column(Integer, nullable=True)
    actual_in_raw: Mapped[int | None] = mapped_column(Integer, nullable=True)
    actual_out_raw: Mapped[int | None] = mapped_column(Integer, nullable=True)
    fee_eur: Mapped[float] = mapped_column(default=0.0)
    value_eur: Mapped[float | None] = mapped_column(nullable=True)
    usdc_eur: Mapped[float | None] = mapped_column(nullable=True)
    sol_eur: Mapped[float | None] = mapped_column(nullable=True)
    tx_attempts: Mapped[int] = mapped_column(Integer, default=0)
    signature: Mapped[str | None] = mapped_column(String(128), nullable=True)
    last_valid_block_height: Mapped[int | None] = mapped_column(Integer, nullable=True)
    quote: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    error: Mapped[str | None] = mapped_column(Text, nullable=True)


class OrderEvent(Base):
    __tablename__ = "order_events"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    order_id: Mapped[int] = mapped_column(Integer, index=True)
    ts: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    from_state: Mapped[str | None] = mapped_column(String(16), nullable=True)
    to_state: Mapped[str] = mapped_column(String(16))
    detail: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)


class LedgerEntry(Base):
    """Kassenbuch des (Paper-)Kontos in EUR. Summe = freies Kapital."""

    __tablename__ = "ledger"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    ts: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True)
    mode: Mapped[str] = mapped_column(String(8))
    kind: Mapped[str] = mapped_column(String(16))      # deposit | buy | sell | fee | rent | rent_refund
    amount_eur: Mapped[float] = mapped_column()
    position_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    order_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    note: Mapped[str | None] = mapped_column(Text, nullable=True)


class EquitySnapshot(Base):
    __tablename__ = "equity_snapshots"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    ts: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True)
    mode: Mapped[str] = mapped_column(String(8))
    cash_eur: Mapped[float] = mapped_column()
    positions_eur: Mapped[float] = mapped_column()
    equity_eur: Mapped[float] = mapped_column()
    realized_total_eur: Mapped[float] = mapped_column()


class RiskDecisionRow(Base):
    __tablename__ = "risk_decisions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    ts: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True)
    mint: Mapped[str] = mapped_column(String(64), index=True)
    strategy: Mapped[str] = mapped_column(String(32))
    approved: Mapped[bool] = mapped_column(Boolean)
    size_eur: Mapped[float] = mapped_column()
    reasons: Mapped[list[str]] = mapped_column(JSON)
    detail: Mapped[dict[str, Any]] = mapped_column(JSON)


# ---------------------------------------------------------------- M7: Strategie-Versionen / Backtests
STRATEGY_STATUSES = ("draft", "backtested", "paper", "shadow", "candidate", "active", "retired", "rejected")


class StrategyVersion(Base):
    """Jede Parameteränderung ist eine neue, unveränderliche Version. Nur ``status`` darf wechseln."""

    __tablename__ = "strategy_versions"
    __table_args__ = (CheckConstraint(f"status IN {STRATEGY_STATUSES}", name="ck_strategy_status"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(32), index=True)
    version: Mapped[str] = mapped_column(String(16), unique=True)
    params: Mapped[dict[str, Any]] = mapped_column(JSON)
    status: Mapped[str] = mapped_column(String(16), default="draft")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    created_by: Mapped[str] = mapped_column(String(16))           # default | human | learning
    parent_version: Mapped[str | None] = mapped_column(String(16), nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    shadow_since: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    status_changed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class BacktestRun(Base):
    __tablename__ = "backtest_runs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    ts: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True)
    versions: Mapped[dict[str, Any]] = mapped_column(JSON)
    data_from: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    data_to: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    params: Mapped[dict[str, Any]] = mapped_column(JSON)
    metrics: Mapped[dict[str, Any]] = mapped_column(JSON)
    gate_passed: Mapped[bool] = mapped_column(Boolean)
    gate_reasons: Mapped[list[str]] = mapped_column(JSON)
    report_path: Mapped[str | None] = mapped_column(Text, nullable=True)


# ---------------------------------------------------------------- M8: Freigabe-Queue
APPROVAL_STATUSES = ("pending", "approved", "rejected", "expired", "executed", "failed")


class ApprovalRequest(Base):
    """WARNING-Signal, das nur nach menschlicher Freigabe gehandelt werden darf (Plan K6)."""

    __tablename__ = "approval_requests"
    __table_args__ = (CheckConstraint(f"status IN {APPROVAL_STATUSES}", name="ck_approval_status"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    mint: Mapped[str] = mapped_column(String(64), index=True)
    symbol: Mapped[str | None] = mapped_column(String(32), nullable=True)
    strategy: Mapped[str] = mapped_column(String(32))
    strategy_version: Mapped[str] = mapped_column(String(16))
    signal: Mapped[dict[str, Any]] = mapped_column(JSON)
    security_class: Mapped[str] = mapped_column(String(16))
    risk_score: Mapped[int] = mapped_column(Integer)
    status: Mapped[str] = mapped_column(String(16), default="pending", index=True)
    decided_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    decided_by: Mapped[str | None] = mapped_column(String(16), nullable=True)   # dashboard | telegram
    position_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    note: Mapped[str | None] = mapped_column(Text, nullable=True)


# ---------------------------------------------------------------- M9: Smart Money / Trade-Analyse
class WalletTrade(Base):
    __tablename__ = "wallet_trades"
    __table_args__ = (UniqueConstraint("tx", "wallet", "mint", name="uq_wallet_trade"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    ts: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    tx: Mapped[str] = mapped_column(String(128))
    wallet: Mapped[str] = mapped_column(String(64), index=True)
    mint: Mapped[str] = mapped_column(String(64), index=True)
    kind: Mapped[str] = mapped_column(String(4))
    token_amount: Mapped[float] = mapped_column()
    usd: Mapped[float] = mapped_column()
    price_usd: Mapped[float] = mapped_column()


class WalletStat(Base):
    """Abgeleitete Wallet-Bewertung (wird regelmäßig neu berechnet)."""

    __tablename__ = "wallet_stats"

    wallet: Mapped[str] = mapped_column(String(64), primary_key=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    tokens: Mapped[int] = mapped_column(Integer)          # Tokens mit auswertbarem Ergebnis
    hits: Mapped[int] = mapped_column(Integer)
    misses: Mapped[int] = mapped_column(Integer)
    median_fwd_pct: Mapped[float | None] = mapped_column(nullable=True)
    trades_per_day: Mapped[float] = mapped_column()
    is_bot: Mapped[bool] = mapped_column(Boolean)
    score: Mapped[float] = mapped_column()                # 0–100
    detail: Mapped[dict[str, Any]] = mapped_column(JSON)


class TradeAnalysis(Base):
    __tablename__ = "trade_analyses"

    position_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    strategy: Mapped[str] = mapped_column(String(32), index=True)
    strategy_version: Mapped[str] = mapped_column(String(32))
    pnl_eur: Mapped[float] = mapped_column()
    categories: Mapped[list[str]] = mapped_column(JSON)
    metrics: Mapped[dict[str, Any]] = mapped_column(JSON)
    explanation: Mapped[str] = mapped_column(Text)


class MobileDevice(Base):
    """Gekoppeltes Handy. Gespeichert wird nur der SHA-256 des Geräte-Tokens, nie das Token selbst."""

    __tablename__ = "mobile_devices"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(64))
    token_hash: Mapped[str] = mapped_column(String(64), unique=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    last_seen_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    tailscale_login: Mapped[str | None] = mapped_column(String(128), nullable=True)
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
