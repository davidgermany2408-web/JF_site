#!/bin/sh
PORT=${PORT:-8000}

# Применяем миграции если USE_MIGRATIONS=true
if [ "$USE_MIGRATIONS" = "true" ]; then
    echo "🔄 Применение миграций..."
    alembic upgrade head || echo "⚠️ Ошибка применения миграций, продолжаем запуск..."
fi

# Запускаем приложение
exec uvicorn main:app --host 0.0.0.0 --port $PORT
