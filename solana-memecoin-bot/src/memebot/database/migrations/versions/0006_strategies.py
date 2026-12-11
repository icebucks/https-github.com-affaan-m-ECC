"""M7: Strategie-Versionen und Backtest-Läufe

Revision ID: 0006_strategies
Revises: 0005_portfolio
"""

import sqlalchemy as sa
from alembic import op

revision = "0006_strategies"
down_revision = "0005_portfolio"
branch_labels = None
depends_on = None

STATUSES = ("draft", "backtested", "paper", "shadow", "candidate", "active", "retired", "rejected")


def upgrade() -> None:
    op.create_table(
        "strategy_versions",
        sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column("name", sa.String(32), nullable=False, index=True),
        sa.Column("version", sa.String(16), nullable=False, unique=True),
        sa.Column("params", sa.JSON, nullable=False),
        sa.Column("status", sa.String(16), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_by", sa.String(16), nullable=False),
        sa.Column("parent_version", sa.String(16)),
        sa.Column("notes", sa.Text),
        sa.CheckConstraint(f"status IN {STATUSES}", name="ck_strategy_status"),
    )
    # Parameter einer Version sind unveränderlich (nur der Status darf wechseln)
    op.execute("""
        CREATE TRIGGER strategy_versions_params_immutable BEFORE UPDATE OF name, version, params
        ON strategy_versions BEGIN SELECT RAISE(ABORT, 'strategy_versions: Parameter unveraenderlich'); END
    """)
    op.create_table(
        "backtest_runs",
        sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column("ts", sa.DateTime(timezone=True), nullable=False, index=True),
        sa.Column("versions", sa.JSON, nullable=False),
        sa.Column("data_from", sa.DateTime(timezone=True)),
        sa.Column("data_to", sa.DateTime(timezone=True)),
        sa.Column("params", sa.JSON, nullable=False),
        sa.Column("metrics", sa.JSON, nullable=False),
        sa.Column("gate_passed", sa.Boolean, nullable=False),
        sa.Column("gate_reasons", sa.JSON, nullable=False),
        sa.Column("report_path", sa.Text),
    )


def downgrade() -> None:
    op.execute("DROP TRIGGER IF EXISTS strategy_versions_params_immutable")
    op.drop_table("backtest_runs")
    op.drop_table("strategy_versions")
