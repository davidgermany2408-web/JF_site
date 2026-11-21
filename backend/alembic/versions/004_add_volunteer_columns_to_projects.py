"""Add volunteer platform columns to projects table

Revision ID: 004_add_volunteer_columns
Revises: 003
Create Date: 2026-11-22
"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '004_add_volunteer_columns'
down_revision = '003'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Make migration idempotent
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    project_columns = {c["name"] for c in inspector.get_columns("projects")}

    with op.batch_alter_table("projects") as batch_op:
        # Add volunteer platform columns
        if "max_volunteers" not in project_columns:
            batch_op.add_column(
                sa.Column("max_volunteers", sa.Integer(), nullable=False, server_default="10")
            )
        if "volunteers_count" not in project_columns:
            batch_op.add_column(
                sa.Column("volunteers_count", sa.Integer(), nullable=False, server_default="0")
            )
        if "volunteer_type" not in project_columns:
            batch_op.add_column(
                sa.Column("volunteer_type", sa.String(), nullable=False, server_default="general")
            )
        if "requirements" not in project_columns:
            batch_op.add_column(
                sa.Column("requirements", sa.Text(), nullable=True)
            )

        # Create index for volunteer_type
        existing_indexes = {i["name"] for i in inspector.get_indexes("projects")}
        if "ix_projects_volunteer_type" not in existing_indexes:
            batch_op.create_index("ix_projects_volunteer_type", ["volunteer_type"], unique=False)


def downgrade() -> None:
    with op.batch_alter_table("projects") as batch_op:
        # Drop index first
        batch_op.drop_index("ix_projects_volunteer_type")

        # Drop volunteer platform columns
        batch_op.drop_column("requirements")
        batch_op.drop_column("volunteer_type")
        batch_op.drop_column("volunteers_count")
        batch_op.drop_column("max_volunteers")