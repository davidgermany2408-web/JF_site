"""
Настройка подключения к базе данных PostgreSQL
"""
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import NullPool
import os
from dotenv import load_dotenv

load_dotenv()

# URL подключения к БД
# Railway автоматически предоставляет DATABASE_URL через переменные окружения
# Для локальной разработки можно использовать SQLite
DATABASE_URL = os.getenv("DATABASE_URL")

# Если DATABASE_URL не установлен (локальная разработка), используем SQLite
if not DATABASE_URL:
    DATABASE_URL = "sqlite:///./jamiki_fund.db"
    print("⚠️ DATABASE_URL не установлен, используется SQLite для разработки")

# Для разработки можно использовать SQLite:
# DATABASE_URL = "sqlite:///./jamiki_fund.db"

# Для PostgreSQL используйте формат:
# DATABASE_URL = "postgresql://user:password@localhost:5432/jamikifund"
# Или через переменную окружения:
# DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://user:password@localhost:5432/jamikifund")

# Для async PostgreSQL (рекомендуется):
# DATABASE_URL = "postgresql+asyncpg://user:password@localhost:5432/jamikifund"

# Создаем движок БД
if DATABASE_URL.startswith("sqlite"):
    # SQLite не поддерживает pool для async, используем NullPool
    engine = create_engine(
        DATABASE_URL,
        connect_args={"check_same_thread": False},
        poolclass=NullPool,
        echo=False  # Установите True для отладки SQL запросов
    )
else:
    # PostgreSQL
    engine = create_engine(
        DATABASE_URL,
        pool_pre_ping=True,  # Проверка соединения перед использованием
        pool_size=10,
        max_overflow=20,
        echo=False
    )

# Создаем фабрику сессий
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Базовый класс для моделей
Base = declarative_base()


def get_db():
    """
    Dependency для получения сессии БД
    Используется в FastAPI эндпоинтах
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """
    Инициализация БД - создание всех таблиц
    """
    Base.metadata.create_all(bind=engine)
    print("✅ База данных инициализирована")


def drop_db():
    """
    Удаление всех таблиц (используйте с осторожностью!)
    """
    Base.metadata.drop_all(bind=engine)
    print("⚠️ Все таблицы удалены")

