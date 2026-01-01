"""add_missing_columns_to_users

Revision ID: 001_add_missing_columns
Revises: 
Create Date: 2024-01-01 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '001_add_missing_columns'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    """Добавляет недостающие колонки в таблицу users"""
    # Используем IF NOT EXISTS через SQL для PostgreSQL
    # Alembic не поддерживает IF NOT EXISTS напрямую, поэтому используем execute
    
    # Для PostgreSQL используем DO блок для безопасного добавления колонок
    # Используем op.execute для выполнения SQL (op.execute принимает строку напрямую)
    op.execute("""
        DO $$ 
        BEGIN
            IF NOT EXISTS (SELECT 1 FROM information_schema.columns 
                           WHERE table_name='users' AND column_name='is_admin') THEN
                ALTER TABLE users ADD COLUMN is_admin BOOLEAN NOT NULL DEFAULT FALSE;
            END IF;
            
            IF NOT EXISTS (SELECT 1 FROM information_schema.columns 
                           WHERE table_name='users' AND column_name='is_superuser') THEN
                ALTER TABLE users ADD COLUMN is_superuser BOOLEAN NOT NULL DEFAULT FALSE;
            END IF;
            
            IF NOT EXISTS (SELECT 1 FROM information_schema.columns 
                           WHERE table_name='users' AND column_name='is_deleted') THEN
                ALTER TABLE users ADD COLUMN is_deleted BOOLEAN NOT NULL DEFAULT FALSE;
            END IF;
            
            IF NOT EXISTS (SELECT 1 FROM information_schema.columns 
                           WHERE table_name='users' AND column_name='bio') THEN
                ALTER TABLE users ADD COLUMN bio TEXT;
            END IF;
            
            IF NOT EXISTS (SELECT 1 FROM information_schema.columns 
                           WHERE table_name='users' AND column_name='phone') THEN
                ALTER TABLE users ADD COLUMN phone VARCHAR;
            END IF;
            
            IF NOT EXISTS (SELECT 1 FROM information_schema.columns 
                           WHERE table_name='users' AND column_name='deleted_at') THEN
                ALTER TABLE users ADD COLUMN deleted_at TIMESTAMP;
            END IF;
            
            IF NOT EXISTS (SELECT 1 FROM information_schema.columns 
                           WHERE table_name='users' AND column_name='updated_at') THEN
                ALTER TABLE users ADD COLUMN updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP;
            END IF;
        END $$;
    """)


def downgrade():
    """Удаляет добавленные колонки"""
    op.drop_column('users', 'updated_at')
    op.drop_column('users', 'deleted_at')
    op.drop_column('users', 'phone')
    op.drop_column('users', 'bio')
    op.drop_column('users', 'is_deleted')
    op.drop_column('users', 'is_superuser')
    op.drop_column('users', 'is_admin')

