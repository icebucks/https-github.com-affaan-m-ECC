"""M1: Kerntabellen (system_state, config_versions, audit_log, api_health, incidents)

Revision ID: 0001_core
Revises:
"""

import sqlalchemy as sa
from alembic import op

revision = "0001_core"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "system_state",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("mode", sa.String(8), nullable=False, server_default="paper"),
        sa.Column("trading_enabled", sa.Boolean, nullable=False, server_default=sa.false()),
        sa.Column("buys_blocked", sa.Boolean, nullable=False, server_default=sa.false()),
        sa.Column("kill_switch", sa.Boolean, nullable=False, server_default=sa.false()),
        sa.Column("kill_reason", sa.Text, nullable=True),
        sa.Column("live_unlock_required", sa.Boolean, nullable=False, server_default=sa.true()),
        sa.Column("session_end_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.CheckConstraint("id = 1", name="single_row"),
        sa.CheckConstraint("mode IN ('paper', 'live')", name="mode_valid"),
    )
    op.execute("INSERT INTO system_state (id) VALUES (1)")

    op.create_table(
        "config_versions",
        sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column("config_hash", sa.String(64), nullable=False, unique=True, index=True),
        sa.Column("content", sa.JSON, nullable=False),
        sa.Column("first_loaded_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_table(
        "audit_log",
        sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column("ts", sa.DateTime(timezone=True), nullable=False, index=True),
        sa.Column("actor", sa.String(32), nullable=False),
        sa.Column("action", sa.String(64), nullable=False),
        sa.Column("details", sa.JSON, nullable=False),
    )
    # Audit-Log ist unveränderlich: UPDATE und DELETE werden von der Datenbank selbst verweigert.
    op.execute(
        "CREATE TRIGGER audit_log_no_update BEFORE UPDATE ON audit_log "
        "BEGIN SELECT RAISE(ABORT, 'audit_log ist unveränderlich'); END"
    )
    op.execute(
        "CREATE TRIGGER audit_log_no_delete BEFORE DELETE ON audit_log "
        "BEGIN SELECT RAISE(ABORT, 'audit_log ist unveränderlich'); END"
    )
    op.create_table(
        "api_health",
        sa.Column("provider", sa.String(32), primary_key=True),
        sa.Column("status", sa.String(16), nullable=False, server_default="unknown"),
        sa.Column("latency_ms", sa.Integer, nullable=True),
        sa.Column("error_rate", sa.Float, nullable=True),
        sa.Column("last_error", sa.Text, nullable=True),
        sa.Column("checked_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_table(
        "incidents",
        sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column("ts", sa.DateTime(timezone=True), nullable=False, index=True),
        sa.Column("severity", sa.String(16), nullable=False),
        sa.Column("kind", sa.String(64), nullable=False),
        sa.Column("message", sa.Text, nullable=False),
        sa.Column("data", sa.JSON, nullable=False),
        sa.Column("acknowledged", sa.Boolean, nullable=False, server_default=sa.false()),
    )


def downgrade() -> None:
    for t in ("incidents", "api_health", "audit_log", "config_versions", "system_state"):
        op.drop_table(t)
