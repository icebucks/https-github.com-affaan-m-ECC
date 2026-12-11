"""M8: Freigabe-Queue für WARNING-Signale

Revision ID: 0007_approvals
Revises: 0006_strategies
"""

import sqlalchemy as sa
from alembic import op

revision = "0007_approvals"
down_revision = "0006_strategies"
branch_labels = None
depends_on = None

STATUSES = ("pending", "approved", "rejected", "expired", "executed", "failed")


def upgrade() -> None:
    op.create_table(
        "approval_requests",
        sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, index=True),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("mint", sa.String(64), nullable=False, index=True),
        sa.Column("symbol", sa.String(32)),
        sa.Column("strategy", sa.String(32), nullable=False),
        sa.Column("strategy_version", sa.String(16), nullable=False),
        sa.Column("signal", sa.JSON, nullable=False),
        sa.Column("security_class", sa.String(16), nullable=False),
        sa.Column("risk_score", sa.Integer, nullable=False),
        sa.Column("status", sa.String(16), nullable=False, index=True),
        sa.Column("decided_at", sa.DateTime(timezone=True)),
        sa.Column("decided_by", sa.String(16)),
        sa.Column("position_id", sa.Integer),
        sa.Column("note", sa.Text),
        sa.CheckConstraint(f"status IN {STATUSES}", name="ck_approval_status"),
    )


def downgrade() -> None:
    op.drop_table("approval_requests")
