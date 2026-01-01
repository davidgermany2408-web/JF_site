"""
Настройка подключения к базе данных
"""
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool
from config import DATABASE_URL, DB_POOL_SIZE, DB_MAX_OVERFLOW, DB_POOL_RECYCLE, DB_POOL_TIMEOUT
from models_db import Base
import logging

logger = logging.getLogger(__name__)

# Настройка engine
if DATABASE_URL.startswith("sqlite"):
    # SQLite для разработки
    engine = create_engine(
        DATABASE_URL,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
        echo=False
    )
else:
    # PostgreSQL для production
    engine = create_engine(
        DATABASE_URL,
        pool_size=DB_POOL_SIZE,
        max_overflow=DB_MAX_OVERFLOW,
        pool_recycle=DB_POOL_RECYCLE,
        pool_pre_ping=True,
        echo=False
    )

# Создаем сессию
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def init_db():
    """Инициализация базы данных (создание таблиц)"""
    try:
        # Для PostgreSQL: создаем таблицы, если их нет, или обновляем структуру
        # ВАЖНО: create_all не обновляет существующие таблицы
        # Для обновления существующих таблиц нужно использовать миграции Alembic
        Base.metadata.create_all(bind=engine, checkfirst=True)
        logger.info("✅ База данных инициализирована")
    except Exception as e:
        logger.error(f"❌ Ошибка инициализации БД: {e}")
        # Не прерываем запуск, возможно таблицы уже созданы
        # Для обновления структуры используйте миграции Alembic


def get_db() -> Session:
    """Dependency для получения сессии БД"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def check_db_connection(db: Session) -> bool:
    """Проверка подключения к БД"""
    try:
        db.execute(text("SELECT 1"))
        return True
    except Exception as e:
        logger.error(f"❌ Ошибка подключения к БД: {e}")
        return False
