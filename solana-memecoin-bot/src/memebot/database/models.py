"""Datenbankmodelle des Grundsystems (M1).

Weitere Tabellen (Tokens, Snapshots, Orders, Positionen, Journal, Steuer-Lots …) kommen mit den
jeweiligen Meilensteinen über eigene Alembic-Migrationen hinzu.
"""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from sqlalchemy import JSON, Boolean, CheckConstraint, DateTime, Integer, String, Text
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
