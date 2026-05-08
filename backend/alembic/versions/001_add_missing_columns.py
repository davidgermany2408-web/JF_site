"""Compatibility migration for legacy revision id.

Revision ID: 001_add_missing_columns
Revises: 58623ea12f0f
Create Date: 2026-05-08
"""

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "001_add_missing_columns"
down_revision = "58623ea12f0f"
branch_labels = None
depends_on = None


def upgrade() -> None:
    """No-op compatibility step.

    Some deployed databases were stamped with this revision id, but the
    migration file was absent in the repository. Keeping a no-op revision with
    this exact id allows Alembic to resolve the revision graph safely.
    """
    pass


def downgrade() -> None:
    pass
