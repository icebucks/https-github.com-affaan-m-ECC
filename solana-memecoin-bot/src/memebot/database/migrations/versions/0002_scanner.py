"""M3: Scanner und Recorder (tokens, pools, market_snapshots, token_events, recorder_cycles)

Revision ID: 0002_scanner
Revises: 0001_core
"""

import sqlalchemy as sa
from alembic import op

revision = "0002_scanner"
down_revision = "0001_core"
branch_labels = None
depends_on = None

TS = sa.DateTime(timezone=True)


def upgrade() -> None:
    op.create_table(
        "tokens",
        sa.Column("mint", sa.String(64), primary_key=True),
        sa.Column("symbol", sa.String(64)),
        sa.Column("name", sa.String(128)),
        sa.Column("first_seen_at", TS, nullable=False, index=True),
        sa.Column("first_source", sa.String(32), nullable=False),
        sa.Column("launch_source", sa.String(32)),
        sa.Column("status", sa.String(16), nullable=False, index=True),
        sa.Column("status_reason", sa.Text),
        sa.Column("status_changed_at", TS, nullable=False),
        sa.Column("pair_created_at", TS),
        sa.Column("last_snapshot_at", TS),
        sa.Column("last_active_at", TS),
        sa.Column("peak_price_usd", sa.Float),
        sa.Column("peak_liquidity_usd", sa.Float),
        sa.Column("collapsed_at", TS),
        sa.Column("roundtrip_loss_pct", sa.Float),
        sa.Column("sellability_checked_at", TS),
        sa.CheckConstraint(
            "status IN ('launched','discovered','tracking','candidate','ignored','dropped')",
            name="token_status_valid",
        ),
    )
    op.create_table(
        "pools",
        sa.Column("address", sa.String(64), primary_key=True),
        sa.Column("mint", sa.String(64), nullable=False, index=True),
        sa.Column("dex", sa.String(32)),
        sa.Column("quote_mint", sa.String(64)),
        sa.Column("created_at_chain", TS),
        sa.Column("first_seen_at", TS, nullable=False),
        sa.Column("source", sa.String(32), nullable=False),
    )
    op.create_table(
        "market_snapshots",
        sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column("mint", sa.String(64), nullable=False),
        sa.Column("ts", TS, nullable=False),
        sa.Column("source", sa.String(32), nullable=False),
        sa.Column("pair_address", sa.String(64), nullable=False),
        sa.Column("dex", sa.String(32)),
        *[sa.Column(c, sa.Float) for c in (
            "price_usd", "price_native", "liquidity_usd", "market_cap_usd", "fdv_usd",
            "vol_m5", "chg_m5", "vol_h1", "chg_h1", "vol_h6", "chg_h6", "vol_h24", "chg_h24",
        )],
        *[sa.Column(c, sa.Integer) for c in ("buys_m5", "sells_m5", "buys_h1", "sells_h1")],
        sa.Column("windows_distinct", sa.Boolean, nullable=False),
        sa.Column("quality_flags", sa.JSON, nullable=False),
    )
    op.create_index("ix_market_snapshots_mint_ts", "market_snapshots", ["mint", "ts"])
    op.create_index("ix_market_snapshots_ts", "market_snapshots", ["ts"])
    op.create_table(
        "token_events",
        sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column("mint", sa.String(64), nullable=False, index=True),
        sa.Column("ts", TS, nullable=False, index=True),
        sa.Column("kind", sa.String(32), nullable=False),
        sa.Column("data", sa.JSON, nullable=False),
    )
    op.create_table(
        "recorder_cycles",
        sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column("ts", TS, nullable=False, index=True),
        sa.Column("tokens_polled", sa.Integer, nullable=False),
        sa.Column("snapshots_written", sa.Integer, nullable=False),
        sa.Column("errors", sa.Integer, nullable=False),
        sa.Column("duration_ms", sa.Integer, nullable=False),
    )


def downgrade() -> None:
    for t in ("recorder_cycles", "token_events", "market_snapshots", "pools", "tokens"):
        op.drop_table(t)
