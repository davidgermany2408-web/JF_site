#!/bin/sh
set -e

# Применяем миграции если USE_MIGRATIONS=true
if [ "$USE_MIGRATIONS" = "true" ]; then
    echo "🔄 Applying database migrations..."
    alembic upgrade head || echo "⚠️ Migration failed, continuing..."
fi

# Запускаем приложение
echo "🚀 Starting application on port ${PORT:-8000}..."
exec uvicorn main:app --host 0.0.0.0 --port ${PORT:-8000}

