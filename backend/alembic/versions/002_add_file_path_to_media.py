"""Add file_path column to media table for filesystem storage.

Revision ID: 002_add_file_path_to_media
Revises: 9b1a_currency_code
Create Date: 2026-01-17

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "002_add_file_path_to_media"
down_revision = "9b1a_currency_code"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Make migration idempotent
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    media_columns = {c["name"] for c in inspector.get_columns("media")}

    if "file_path" not in media_columns:
        with op.batch_alter_table("media") as batch_op:
            batch_op.add_column(
                sa.Column("file_path", sa.String(), nullable=True, index=True)
            )


def downgrade() -> None:
    with op.batch_alter_table("media") as batch_op:
        batch_op.drop_column("file_path")