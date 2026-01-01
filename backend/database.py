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

# Настройки connection pool из переменных окружения
POOL_SIZE = int(os.getenv("DB_POOL_SIZE", "10"))
MAX_OVERFLOW = int(os.getenv("DB_MAX_OVERFLOW", "20"))
POOL_RECYCLE = int(os.getenv("DB_POOL_RECYCLE", "3600"))  # 1 час
POOL_TIMEOUT = int(os.getenv("DB_POOL_TIMEOUT", "30"))  # 30 секунд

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
    # PostgreSQL с оптимизированными настройками pool
    engine = create_engine(
        DATABASE_URL,
        pool_pre_ping=True,  # Проверка соединения перед использованием
        pool_size=POOL_SIZE,  # Количество постоянных соединений
        max_overflow=MAX_OVERFLOW,  # Максимальное количество дополнительных соединений
        pool_recycle=POOL_RECYCLE,  # Переиспользование соединений через N секунд
        pool_timeout=POOL_TIMEOUT,  # Таймаут ожидания соединения
        echo=False  # Установите True для отладки SQL запросов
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
    ВНИМАНИЕ: В production используйте миграции Alembic вместо этого метода!
    """
    Base.metadata.create_all(bind=engine)
    print("✅ База данных инициализирована")
    print("⚠️ ВНИМАНИЕ: В production используйте 'alembic upgrade head' для применения миграций")


def drop_db():
    """
    Удаление всех таблиц (используйте с осторожностью!)
    """
    Base.metadata.drop_all(bind=engine)
    print("⚠️ Все таблицы удалены")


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

# Настройки connection pool из переменных окружения
POOL_SIZE = int(os.getenv("DB_POOL_SIZE", "10"))
MAX_OVERFLOW = int(os.getenv("DB_MAX_OVERFLOW", "20"))
POOL_RECYCLE = int(os.getenv("DB_POOL_RECYCLE", "3600"))  # 1 час
POOL_TIMEOUT = int(os.getenv("DB_POOL_TIMEOUT", "30"))  # 30 секунд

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
    # PostgreSQL с оптимизированными настройками pool
    engine = create_engine(
        DATABASE_URL,
        pool_pre_ping=True,  # Проверка соединения перед использованием
        pool_size=POOL_SIZE,  # Количество постоянных соединений
        max_overflow=MAX_OVERFLOW,  # Максимальное количество дополнительных соединений
        pool_recycle=POOL_RECYCLE,  # Переиспользование соединений через N секунд
        pool_timeout=POOL_TIMEOUT,  # Таймаут ожидания соединения
        echo=False  # Установите True для отладки SQL запросов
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
    ВНИМАНИЕ: В production используйте миграции Alembic вместо этого метода!
    """
    Base.metadata.create_all(bind=engine)
    print("✅ База данных инициализирована")
    print("⚠️ ВНИМАНИЕ: В production используйте 'alembic upgrade head' для применения миграций")


def drop_db():
    """
    Удаление всех таблиц (используйте с осторожностью!)
    """
    Base.metadata.drop_all(bind=engine)
    print("⚠️ Все таблицы удалены")

