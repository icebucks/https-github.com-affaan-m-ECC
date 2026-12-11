"""M9: Wallet-Trades, Wallet-Bewertung, Trade-Analysen, Shadow-Felder

Revision ID: 0008_smart_money
Revises: 0007_approvals
"""

import sqlalchemy as sa
from alembic import op

revision = "0008_smart_money"
down_revision = "0007_approvals"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "wallet_trades",
        sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column("ts", sa.DateTime(timezone=True), nullable=False, index=True),
        sa.Column("tx", sa.String(128), nullable=False),
        sa.Column("wallet", sa.String(64), nullable=False, index=True),
        sa.Column("mint", sa.String(64), nullable=False, index=True),
        sa.Column("kind", sa.String(4), nullable=False),
        sa.Column("token_amount", sa.Float, nullable=False),
        sa.Column("usd", sa.Float, nullable=False),
        sa.Column("price_usd", sa.Float, nullable=False),
        sa.UniqueConstraint("tx", "wallet", "mint", name="uq_wallet_trade"),
        sa.CheckConstraint("kind IN ('buy', 'sell')", name="ck_wallet_trade_kind"),
    )
    op.create_table(
        "wallet_stats",
        sa.Column("wallet", sa.String(64), primary_key=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("tokens", sa.Integer, nullable=False),
        sa.Column("hits", sa.Integer, nullable=False),
        sa.Column("misses", sa.Integer, nullable=False),
        sa.Column("median_fwd_pct", sa.Float),
        sa.Column("trades_per_day", sa.Float, nullable=False),
        sa.Column("is_bot", sa.Boolean, nullable=False),
        sa.Column("score", sa.Float, nullable=False),
        sa.Column("detail", sa.JSON, nullable=False),
    )
    op.create_table(
        "trade_analyses",
        sa.Column("position_id", sa.Integer, primary_key=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("strategy", sa.String(32), nullable=False, index=True),
        sa.Column("strategy_version", sa.String(32), nullable=False),
        sa.Column("pnl_eur", sa.Float, nullable=False),
        sa.Column("categories", sa.JSON, nullable=False),
        sa.Column("metrics", sa.JSON, nullable=False),
        sa.Column("explanation", sa.Text, nullable=False),
    )
    with op.batch_alter_table("strategy_versions") as b:
        b.add_column(sa.Column("shadow_since", sa.DateTime(timezone=True)))
        b.add_column(sa.Column("status_changed_at", sa.DateTime(timezone=True)))
    # batch_alter_table baut die Tabelle neu -> Trigger erneut anlegen
    op.execute("DROP TRIGGER IF EXISTS strategy_versions_params_immutable")
    op.execute("""
        CREATE TRIGGER strategy_versions_params_immutable BEFORE UPDATE OF name, version, params
        ON strategy_versions BEGIN SELECT RAISE(ABORT, 'strategy_versions: Parameter unveraenderlich'); END
    """)


def downgrade() -> None:
    with op.batch_alter_table("strategy_versions") as b:
        b.drop_column("status_changed_at")
        b.drop_column("shadow_since")
    op.drop_table("trade_analyses")
    op.drop_table("wallet_stats")
    op.drop_table("wallet_trades")
