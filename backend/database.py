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
                        conn.commit()
                except Exception as e:
                        logger.warning(f"Could not ensure currency_code columns (use Alembic migrations in production): {e}")
                finally:
                    conn.close()
            except Exception as e:
            logger.warning(f"Could not check/add missing columns: {e}")
        
        logger.info("Database tables created successfully")
    except Exception as e:
        logger.error(f"Failed to create database tables: {e}")
        raise