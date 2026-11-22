"""Конфигурация приложения"""
import os
from dotenv import load_dotenv

load_dotenv()

# Окружение (определяем первым, так как используется в проверках ниже)
ENVIRONMENT = os.getenv("ENVIRONMENT", "development")
DEBUG = os.getenv("DEBUG", "false").lower() == "true"

# База данных
# Railway автоматически предоставляет DATABASE_URL для PostgreSQL
# Для локальной разработки используем SQLite
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./jamikifund.db")

# Redis
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")

# JWT
JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "your-secret-key-change-in-production")
JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
JWT_EXPIRATION_HOURS = int(os.getenv("JWT_EXPIRATION_HOURS", "24"))

# Проверка JWT_SECRET_KEY для production
if ENVIRONMENT == "production":
    if not JWT_SECRET_KEY or JWT_SECRET_KEY == "your-secret-key-change-in-production":
        raise ValueError(
            "JWT_SECRET_KEY must be set to a secure random string in production environment! "
            "Generate one using: python -c 'import secrets; print(secrets.token_urlsafe(32))'"
        )
    if len(JWT_SECRET_KEY) < 32:
        raise ValueError("JWT_SECRET_KEY must be at least 32 characters long in production!")

# CORS - для разработки разрешаем все источники (без credentials)
ALLOWED_ORIGINS_ENV = os.getenv("ALLOWED_ORIGINS", "*")
if ALLOWED_ORIGINS_ENV == "*":
    if ENVIRONMENT == "production":
        # В production нельзя использовать "*" с credentials
        raise ValueError(
            "ALLOWED_ORIGINS cannot be '*' in production. "
            "Please set specific origins in ALLOWED_ORIGINS environment variable."
        )
    ALLOWED_ORIGINS = ["*"] if ENVIRONMENT != "production" else ["https://jamikifund-production.up.railway.app", "http://localhost:8080"]
else:
    ALLOWED_ORIGINS = [origin.strip() for origin in ALLOWED_ORIGINS_ENV.split(",")]

# Миграции
USE_MIGRATIONS = os.getenv("USE_MIGRATIONS", "false").lower() == "true"

# Загрузка файлов
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB
ALLOWED_IMAGE_TYPES = ["image/jpeg", "image/png", "image/webp"]
ALLOWED_VIDEO_TYPES = ["video/mp4", "video/webm"]

# Директория для хранения файлов (настроена через ENV для Railway Persistent Volume)
# В Docker WORKDIR=/app, поэтому путь внутри контейнера /app/uploads
UPLOAD_DIR = os.getenv("UPLOAD_DIR", "/app/uploads")

# Email настройки
EMAIL_ENABLED = os.getenv("EMAIL_ENABLED", "false").lower() == "true"
SMTP_HOST = os.getenv("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USER = os.getenv("SMTP_USER", "")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")
FROM_EMAIL = os.getenv("FROM_EMAIL", SMTP_USER)
FROM_NAME = os.getenv("FROM_NAME", "JamikiFund")

# Frontend URL для ссылок в письмах
FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:8000")

# Sentry настройки
SENTRY_DSN = os.getenv("SENTRY_DSN", "")
SENTRY_ENABLED = os.getenv("SENTRY_ENABLED", "false").lower() == "true"
SENTRY_ENVIRONMENT = os.getenv("SENTRY_ENVIRONMENT", ENVIRONMENT)
SENTRY_TRACES_SAMPLE_RATE = float(os.getenv("SENTRY_TRACES_SAMPLE_RATE", "0.05"))  # 5% запросов для трейсинга в production
SENTRY_PROFILES_SAMPLE_RATE = float(os.getenv("SENTRY_PROFILES_SAMPLE_RATE", "0.1"))  # 10% для профилирования

# Firebase Push Notifications
FIREBASE_ENABLED = os.getenv("FIREBASE_ENABLED", "false").lower() == "true"
FIREBASE_CREDENTIALS_PATH = os.getenv("FIREBASE_CREDENTIALS_PATH", "")
# JSON string of Firebase service account (preferred on Railway if mounting files is hard)
FIREBASE_CREDENTIALS_JSON = os.getenv("FIREBASE_CREDENTIALS_JSON", "")