"""M5: Scores und Regime-Historie

Revision ID: 0004_scoring
Revises: 0003_security
"""

import sqlalchemy as sa
from alembic import op

revision = "0004_scoring"
down_revision = "0003_security"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "token_scores",
        sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column("mint", sa.String(64), nullable=False, index=True),
        sa.Column("ts", sa.DateTime(timezone=True), nullable=False, index=True),
        sa.Column("score", sa.Float, nullable=False),
        sa.Column("data_quality", sa.Float, nullable=False),
        sa.Column("category", sa.String(16), nullable=False),
        sa.Column("detail", sa.JSON, nullable=False),
    )
    op.create_table(
        "regime_history",
        sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column("ts", sa.DateTime(timezone=True), nullable=False, index=True),
        sa.Column("raw", sa.String(16), nullable=False),
        sa.Column("effective", sa.String(16), nullable=False),
        sa.Column("inputs", sa.JSON, nullable=False),
    )
    with op.batch_alter_table("tokens") as b:
        b.add_column(sa.Column("last_score", sa.Float))
        b.add_column(sa.Column("last_data_quality", sa.Float))


def downgrade() -> None:
    with op.batch_alter_table("tokens") as b:
        b.drop_column("last_data_quality")
        b.drop_column("last_score")
    op.drop_table("regime_history")
    op.drop_table("token_scores")
