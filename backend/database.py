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
        if DATABASE_URL.startswith("sqlite"):
            try:
                conn = engine.raw_connection()
                cursor = conn.cursor()
                try:
                    # Проверяем существует ли таблица projects
                    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='projects'")
                    if cursor.fetchone():
                        # Проверяем и добавляем колонку deadline если её нет
                        cursor.execute("PRAGMA table_info(projects)")
                        cols = [row[1] for row in cursor.fetchall()]
                        if 'deadline' not in cols:
                            cursor.execute("ALTER TABLE projects ADD COLUMN deadline DATETIME")
                            conn.commit()
                            logger.info("Added deadline column to projects table")
                except Exception as e:
                    logger.warning(f"Could not add deadline column: {e}")
                finally:
                    conn.close()
            except Exception as e:
                logger.warning(f"Could not check/add deadline column: {e}")
        
        logger.info("Database tables created successfully")
    except Exception as e:
        logger.error(f"Failed to create database tables: {e}")
        raise
