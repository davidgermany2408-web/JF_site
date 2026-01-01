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
    # Определяем тип базы данных
    bind = op.get_bind()
    dialect_name = bind.dialect.name
    
    if dialect_name == 'postgresql':
        # Для PostgreSQL используем DO блок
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
    elif dialect_name == 'sqlite':
        # Для SQLite просто добавляем колонки (SQLite поддерживает IF NOT EXISTS)
        # Но SQLite не поддерживает IF NOT EXISTS для ALTER TABLE ADD COLUMN напрямую
        # Используем try/except через Python или проверяем через PRAGMA table_info
        # Для простоты используем op.add_column с checkfirst=False
        # SQLite автоматически игнорирует дубликаты колонок в некоторых версиях
        # Более безопасно - использовать проверку через PRAGMA
        import sqlite3
        conn = bind.raw_connection() if hasattr(bind, 'raw_connection') else bind.connection
        cursor = conn.cursor()
        
        # Получаем список существующих колонок
        cursor.execute("PRAGMA table_info(users)")
        existing_columns = [row[1] for row in cursor.fetchall()]
        
        # Добавляем колонки только если их нет
        if 'is_admin' not in existing_columns:
            op.add_column('users', sa.Column('is_admin', sa.Boolean(), nullable=False, server_default='0'))
        if 'is_superuser' not in existing_columns:
            op.add_column('users', sa.Column('is_superuser', sa.Boolean(), nullable=False, server_default='0'))
        if 'is_deleted' not in existing_columns:
            op.add_column('users', sa.Column('is_deleted', sa.Boolean(), nullable=False, server_default='0'))
        if 'bio' not in existing_columns:
            op.add_column('users', sa.Column('bio', sa.Text(), nullable=True))
        if 'phone' not in existing_columns:
            op.add_column('users', sa.Column('phone', sa.String(), nullable=True))
        if 'deleted_at' not in existing_columns:
            op.add_column('users', sa.Column('deleted_at', sa.DateTime(), nullable=True))
        if 'updated_at' not in existing_columns:
            op.add_column('users', sa.Column('updated_at', sa.DateTime(), nullable=True, server_default=sa.text('CURRENT_TIMESTAMP')))
    else:
        # Для других БД используем стандартный подход Alembic
        # (может вызвать ошибку, если колонки уже существуют)
        op.add_column('users', sa.Column('is_admin', sa.Boolean(), nullable=False, server_default='false'))
        op.add_column('users', sa.Column('is_superuser', sa.Boolean(), nullable=False, server_default='false'))
        op.add_column('users', sa.Column('is_deleted', sa.Boolean(), nullable=False, server_default='false'))
        op.add_column('users', sa.Column('bio', sa.Text(), nullable=True))
        op.add_column('users', sa.Column('phone', sa.String(), nullable=True))
        op.add_column('users', sa.Column('deleted_at', sa.DateTime(), nullable=True))
        op.add_column('users', sa.Column('updated_at', sa.DateTime(), nullable=True, server_default=sa.text('CURRENT_TIMESTAMP')))


def downgrade():
    """Удаляет добавленные колонки"""
    op.drop_column('users', 'updated_at')
    op.drop_column('users', 'deleted_at')
    op.drop_column('users', 'phone')
    op.drop_column('users', 'bio')
    op.drop_column('users', 'is_deleted')
    op.drop_column('users', 'is_superuser')
    op.drop_column('users', 'is_admin')

