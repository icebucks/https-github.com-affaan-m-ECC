"""M6: Positionen, Orders (Zustandsmaschine), Kassenbuch, Equity, Risk-Entscheidungen

Revision ID: 0005_portfolio
Revises: 0004_scoring
"""

import sqlalchemy as sa
from alembic import op

revision = "0005_portfolio"
down_revision = "0004_scoring"
branch_labels = None
depends_on = None

TS = sa.DateTime(timezone=True)
STATES = ("CREATED", "RISK_APPROVED", "QUOTED", "VALIDATED", "SIGNED", "SUBMITTED", "CONFIRMED", "RECONCILED",
          "REJECTED", "FAILED", "EXPIRED", "STUCK")


def upgrade() -> None:
    op.create_table(
        "positions",
        sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column("mint", sa.String(64), nullable=False, index=True),
        sa.Column("symbol", sa.String(64)),
        sa.Column("mode", sa.String(8), nullable=False),
        sa.Column("status", sa.String(16), nullable=False, index=True),
        sa.Column("strategy", sa.String(32), nullable=False),
        sa.Column("strategy_version", sa.String(32), nullable=False),
        sa.Column("opened_at", TS, nullable=False),
        sa.Column("closed_at", TS),
        sa.Column("decimals", sa.Integer, nullable=False),
        sa.Column("qty_initial", sa.Integer, nullable=False),
        sa.Column("qty_remaining", sa.Integer, nullable=False),
        sa.Column("entry_price_usd", sa.Float),
        *[sa.Column(c, sa.Float, nullable=False) for c in (
            "cost_eur", "cost_remaining_eur", "proceeds_eur", "fees_eur", "realized_pnl_eur", "planned_size_eur",
            "risk_eur", "stop_pct", "atr_pct", "roundtrip_cost_pct", "mae_pct", "mfe_pct")],
        sa.Column("stop_price_usd", sa.Float),
        sa.Column("high_water_usd", sa.Float),
        sa.Column("tp_stage", sa.Integer, nullable=False),
        sa.Column("trailing_active", sa.Boolean, nullable=False),
        sa.Column("regime_at_entry", sa.String(16), nullable=False),
        sa.Column("entry_context", sa.JSON, nullable=False),
        sa.Column("exit_reason", sa.String(64)),
        sa.Column("last_price_usd", sa.Float),
        sa.Column("last_price_at", TS),
        sa.CheckConstraint("status IN ('pending','open','closed','unsellable','failed')", name="position_status_valid"),
        sa.CheckConstraint("mode IN ('paper','live')", name="position_mode_valid"),
        sa.CheckConstraint("qty_remaining >= 0 AND qty_remaining <= qty_initial", name="position_qty_valid"),
        sa.CheckConstraint("planned_size_eur <= 40", name="position_max_40_eur"),   # hard_limits.MAX_POSITION_EUR
    )
    op.create_table(
        "orders",
        sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column("idempotency_key", sa.String(128), nullable=False, unique=True),
        sa.Column("position_id", sa.Integer, nullable=False, index=True),
        sa.Column("mint", sa.String(64), nullable=False),
        sa.Column("side", sa.String(4), nullable=False),
        sa.Column("stage", sa.String(32), nullable=False),
        sa.Column("mode", sa.String(8), nullable=False),
        sa.Column("state", sa.String(16), nullable=False, index=True),
        sa.Column("created_at", TS, nullable=False),
        sa.Column("updated_at", TS, nullable=False),
        sa.Column("amount_in_raw", sa.Integer, nullable=False),
        sa.Column("expected_out_raw", sa.Integer),
        sa.Column("actual_in_raw", sa.Integer),
        sa.Column("actual_out_raw", sa.Integer),
        sa.Column("fee_eur", sa.Float, nullable=False),
        sa.Column("value_eur", sa.Float),
        sa.Column("usdc_eur", sa.Float),
        sa.Column("sol_eur", sa.Float),
        sa.Column("tx_attempts", sa.Integer, nullable=False),
        sa.Column("signature", sa.String(128)),
        sa.Column("last_valid_block_height", sa.Integer),
        sa.Column("quote", sa.JSON, nullable=False),
        sa.Column("error", sa.Text),
        sa.CheckConstraint("side IN ('buy','sell')", name="order_side_valid"),
        sa.CheckConstraint("state IN (" + ",".join(f"'{s}'" for s in STATES) + ")", name="order_state_valid"),
    )
    op.create_table(
        "order_events",
        sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column("order_id", sa.Integer, nullable=False, index=True),
        sa.Column("ts", TS, nullable=False),
        sa.Column("from_state", sa.String(16)),
        sa.Column("to_state", sa.String(16), nullable=False),
        sa.Column("detail", sa.JSON, nullable=False),
    )
    op.create_table(
        "ledger",
        sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column("ts", TS, nullable=False, index=True),
        sa.Column("mode", sa.String(8), nullable=False),
        sa.Column("kind", sa.String(16), nullable=False),
        sa.Column("amount_eur", sa.Float, nullable=False),
        sa.Column("position_id", sa.Integer),
        sa.Column("order_id", sa.Integer),
        sa.Column("note", sa.Text),
    )
    op.create_table(
        "equity_snapshots",
        sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column("ts", TS, nullable=False, index=True),
        sa.Column("mode", sa.String(8), nullable=False),
        *[sa.Column(c, sa.Float, nullable=False) for c in ("cash_eur", "positions_eur", "equity_eur",
                                                           "realized_total_eur")],
    )
    op.create_table(
        "risk_decisions",
        sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column("ts", TS, nullable=False, index=True),
        sa.Column("mint", sa.String(64), nullable=False, index=True),
        sa.Column("strategy", sa.String(32), nullable=False),
        sa.Column("approved", sa.Boolean, nullable=False),
        sa.Column("size_eur", sa.Float, nullable=False),
        sa.Column("reasons", sa.JSON, nullable=False),
        sa.Column("detail", sa.JSON, nullable=False),
    )
    # Kassenbuch ist unveränderlich (Korrekturen nur als neue Buchung)
    op.execute("CREATE TRIGGER ledger_no_update BEFORE UPDATE ON ledger "
               "BEGIN SELECT RAISE(ABORT, 'ledger ist unveränderlich'); END")
    op.execute("CREATE TRIGGER ledger_no_delete BEFORE DELETE ON ledger "
               "BEGIN SELECT RAISE(ABORT, 'ledger ist unveränderlich'); END")
    with op.batch_alter_table("tokens") as b:
        b.add_column(sa.Column("decimals", sa.Integer))


def downgrade() -> None:
    with op.batch_alter_table("tokens") as b:
        b.drop_column("decimals")
    op.execute("DROP TRIGGER IF EXISTS ledger_no_delete")
    op.execute("DROP TRIGGER IF EXISTS ledger_no_update")
    for t in ("risk_decisions", "equity_snapshots", "ledger", "order_events", "orders", "positions"):
        op.drop_table(t)
