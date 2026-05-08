"""Add currency_code to projects and donations.

Revision ID: 9b1a_currency_code
Revises: 001_add_missing_columns
Create Date: 2026-01-17

"""

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "9b1a_currency_code"
down_revision = "001_add_missing_columns"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Make migration idempotent for environments where columns/index
    # were added manually or by an earlier migration variant.
    bind = op.get_bind()
    inspector = sa.inspect(bind)

    project_columns = {c["name"] for c in inspector.get_columns("projects")}
    donation_columns = {c["name"] for c in inspector.get_columns("donations")}
    donation_indexes = {i["name"] for i in inspector.get_indexes("donations")}

    # SQLite requires batch mode for ALTER TABLE in many cases.
    if "currency_code" not in project_columns:
        with op.batch_alter_table("projects") as batch_op:
            batch_op.add_column(
                sa.Column("currency_code", sa.String(length=3), nullable=False, server_default="USD")
            )

    with op.batch_alter_table("donations") as batch_op:
        if "currency_code" not in donation_columns:
            batch_op.add_column(
                sa.Column("currency_code", sa.String(length=3), nullable=False, server_default="USD")
            )
        if "ix_donations_currency_code" not in donation_indexes:
            batch_op.create_index("ix_donations_currency_code", ["currency_code"], unique=False)


def downgrade() -> None:
    with op.batch_alter_table("donations") as batch_op:
        batch_op.drop_index("ix_donations_currency_code")
        batch_op.drop_column("currency_code")

    with op.batch_alter_table("projects") as batch_op:
        batch_op.drop_column("currency_code")

