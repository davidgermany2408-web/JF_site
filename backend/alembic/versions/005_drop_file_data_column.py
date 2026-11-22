"""Drop file_data column from media table

Revision ID: 005_drop_file_data
Revises: 004_add_volunteer_columns
Create Date: 2026-11-22
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import BYTEA


# revision identifiers, used by Alembic.
revision = '005_drop_file_data'
down_revision = '004_add_volunteer_columns'
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    columns = {c["name"] for c in inspector.get_columns("media")}

    if "file_data" in columns:
        # Make nullable first (idempotent)
        op.alter_column('media', 'file_data', nullable=True)
        # Then drop
        op.drop_column('media', 'file_data')


def downgrade() -> None:
    # Add back file_data column (BYTEA for Postgres, LargeBinary for SQLite)
    try:
        op.add_column('media', sa.Column('file_data', BYTEA(), nullable=False))
    except Exception:
        op.add_column('media', sa.Column('file_data', sa.LargeBinary(), nullable=False))