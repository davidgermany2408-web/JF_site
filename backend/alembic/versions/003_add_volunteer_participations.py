"""Add volunteer_participations table for volunteer platform

Revision ID: 003
Revises: 002
Create Date: 2026-11-21
"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '003'
down_revision = '002_add_file_path_to_media'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Make migration idempotent - check if table exists
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    tables = inspector.get_table_names()

    if 'volunteer_participations' not in tables:
        # Create volunteer_participations table
        op.create_table(
            'volunteer_participations',
            sa.Column('id', sa.String(), nullable=False),
            sa.Column('project_id', sa.String(), nullable=False),
            sa.Column('user_id', sa.String(), nullable=False),
            sa.Column('user_name', sa.String(), nullable=False),
            sa.Column('user_avatar', sa.String(), nullable=True),
            sa.Column('status', sa.String(), nullable=False, server_default='active'),
            sa.Column('joined_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
            sa.Column('completed_at', sa.DateTime(), nullable=True),
            sa.ForeignKeyConstraint(['project_id'], ['projects.id'], ondelete='CASCADE'),
            sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
            sa.PrimaryKeyConstraint('id')
        )

        # Create indexes
        op.create_index('ix_volunteer_participations_project_id', 'volunteer_participations', ['project_id'])
        op.create_index('ix_volunteer_participations_user_id', 'volunteer_participations', ['user_id'])
        op.create_index('idx_volunteer_user_project', 'volunteer_participations', ['user_id', 'project_id'], unique=True)


def downgrade() -> None:
    # Drop indexes
    op.drop_index('idx_volunteer_user_project', table_name='volunteer_participations')
    op.drop_index('ix_volunteer_participations_user_id', table_name='volunteer_participations')
    op.drop_index('ix_volunteer_participations_project_id', table_name='volunteer_participations')

    # Drop table
    op.drop_table('volunteer_participations')