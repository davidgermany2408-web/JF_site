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
    # SQLite requires batch mode for ALTER TABLE in many cases
    with op.batch_alter_table("projects") as batch_op:
        batch_op.add_column(
            sa.Column("currency_code", sa.String(length=3), nullable=False, server_default="USD")
        )

    with op.batch_alter_table("donations") as batch_op:
        batch_op.add_column(
            sa.Column("currency_code", sa.String(length=3), nullable=False, server_default="USD")
        )
        batch_op.create_index("ix_donations_currency_code", ["currency_code"], unique=False)


def downgrade() -> None:
    with op.batch_alter_table("donations") as batch_op:
        batch_op.drop_index("ix_donations_currency_code")
        batch_op.drop_column("currency_code")

    with op.batch_alter_table("projects") as batch_op:
        batch_op.drop_column("currency_code")

