"""Настройка базы данных"""
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, declarative_base
from config import DATABASE_URL
import logging

logger = logging.getLogger(__name__)

# Создание движка БД
if DATABASE_URL.startswith("sqlite"):
    engine = create_engine(
        DATABASE_URL,
        connect_args={"check_same_thread": False},
        echo=False
    )
else:
    engine = create_engine(DATABASE_URL, echo=False)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    """Dependency для получения сессии БД"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def check_db_connection(db):
    """Проверка подключения к БД"""
    try:
        db.execute(text("SELECT 1"))
        return True
    except Exception as e:
        logger.error(f"Database connection check failed: {e}")
        return False


def init_db():
    """Инициализация БД (создание таблиц)"""
    try:
        Base.metadata.create_all(bind=engine)

        # Добавляем недостающие колонки для существующих таблиц
        try:
            conn = engine.raw_connection()
            cursor = conn.cursor()
            try:
                if DATABASE_URL.startswith("sqlite"):
                    # SQLite: проверяем таблицы и добавляем колонки, если их нет (create_all не делает ALTER)
                    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='projects'")
                    if cursor.fetchone():
                        cursor.execute("PRAGMA table_info(projects)")
                        cols = [row[1] for row in cursor.fetchall()]
                        if 'deadline' not in cols:
                            cursor.execute("ALTER TABLE projects ADD COLUMN deadline DATETIME")
                            conn.commit()
                            logger.info("Added deadline column to projects table")
                        if 'currency_code' not in cols:
                            cursor.execute("ALTER TABLE projects ADD COLUMN currency_code VARCHAR(3) NOT NULL DEFAULT 'USD'")
                            conn.commit()
                            logger.info("Added currency_code column to projects table")
                        # Volunteer platform columns
                        if 'max_volunteers' not in cols:
                            cursor.execute("ALTER TABLE projects ADD COLUMN max_volunteers INTEGER NOT NULL DEFAULT 10")
                            conn.commit()
                            logger.info("Added max_volunteers column to projects table")
                        if 'volunteers_count' not in cols:
                            cursor.execute("ALTER TABLE projects ADD COLUMN volunteers_count INTEGER NOT NULL DEFAULT 0")
                            conn.commit()
                            logger.info("Added volunteers_count column to projects table")
                        if 'volunteer_type' not in cols:
                            cursor.execute("ALTER TABLE projects ADD COLUMN volunteer_type VARCHAR NOT NULL DEFAULT 'general'")
                            conn.commit()
                            logger.info("Added volunteer_type column to projects table")
                        if 'requirements' not in cols:
                            cursor.execute("ALTER TABLE projects ADD COLUMN requirements TEXT")
                            conn.commit()
                            logger.info("Added requirements column to projects table")

                        # Create index for volunteer_type (SQLite)
                        cursor.execute("SELECT name FROM sqlite_master WHERE type='index' AND name='ix_projects_volunteer_type'")
                        if not cursor.fetchone():
                            cursor.execute("CREATE INDEX ix_projects_volunteer_type ON projects(volunteer_type)")
                            conn.commit()
                            logger.info("Created index ix_projects_volunteer_type")

                    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='donations'")
                    if cursor.fetchone():
                        cursor.execute("PRAGMA table_info(donations)")
                        cols = [row[1] for row in cursor.fetchall()]
                        if 'currency_code' not in cols:
                            cursor.execute("ALTER TABLE donations ADD COLUMN currency_code VARCHAR(3) NOT NULL DEFAULT 'USD'")
                            conn.commit()
                            logger.info("Added currency_code column to donations table")
                else:
                    # Postgres (или другие): мягко пытаемся добавить колонки, если миграции не используются
                    try:
                        cursor.execute("ALTER TABLE projects ADD COLUMN IF NOT EXISTS currency_code VARCHAR(3) NOT NULL DEFAULT 'USD'")
                        cursor.execute("ALTER TABLE donations ADD COLUMN IF NOT EXISTS currency_code VARCHAR(3) NOT NULL DEFAULT 'USD'")
                        # Volunteer platform columns
                        cursor.execute("ALTER TABLE projects ADD COLUMN IF NOT EXISTS max_volunteers INTEGER NOT NULL DEFAULT 10")
                        cursor.execute("ALTER TABLE projects ADD COLUMN IF NOT EXISTS volunteers_count INTEGER NOT NULL DEFAULT 0")
                        cursor.execute("ALTER TABLE projects ADD COLUMN IF NOT EXISTS volunteer_type VARCHAR NOT NULL DEFAULT 'general'")
                        cursor.execute("ALTER TABLE projects ADD COLUMN IF NOT EXISTS requirements TEXT")
                        # Create index for volunteer_type (PostgreSQL)
                        cursor.execute("SELECT 1 FROM pg_indexes WHERE indexname = 'ix_projects_volunteer_type'")
                        if not cursor.fetchone():
                            cursor.execute("CREATE INDEX ix_projects_volunteer_type ON projects(volunteer_type)")
                        conn.commit()
                    except Exception as e:
                        logger.warning(f"Could not ensure columns (use Alembic migrations in production): {e}")
            finally:
                conn.close()
        except Exception as e:
            logger.warning(f"Could not check/add missing columns: {e}")

        logger.info("Database tables created successfully")
    except Exception as e:
        logger.error(f"Failed to create database tables: {e}")
        raise