"""M4: Security-Berichte und Sicherheitsstatus je Token

Revision ID: 0003_security
Revises: 0002_scanner
"""

import sqlalchemy as sa
from alembic import op

revision = "0003_security"
down_revision = "0002_scanner"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "security_reports",
        sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column("mint", sa.String(64), nullable=False, index=True),
        sa.Column("ts", sa.DateTime(timezone=True), nullable=False, index=True),
        sa.Column("classification", sa.String(16), nullable=False),
        sa.Column("risk_score", sa.Integer, nullable=False),
        sa.Column("data_complete", sa.Boolean, nullable=False),
        sa.Column("total_holders", sa.Integer),
        sa.Column("top10_pct", sa.Float),
        sa.Column("report", sa.JSON, nullable=False),
        sa.CheckConstraint(
            "classification IN ('SAFE','WARNING','DANGEROUS','UNKNOWN')", name="security_class_valid"
        ),
        sa.CheckConstraint("risk_score BETWEEN 0 AND 100", name="risk_score_range"),
    )
    with op.batch_alter_table("tokens") as b:
        b.add_column(sa.Column("security_class", sa.String(16)))
        b.add_column(sa.Column("risk_score", sa.Integer))
        b.add_column(sa.Column("security_checked_at", sa.DateTime(timezone=True)))


def downgrade() -> None:
    with op.batch_alter_table("tokens") as b:
        for c in ("security_checked_at", "risk_score", "security_class"):
            b.drop_column(c)
    op.drop_table("security_reports")
