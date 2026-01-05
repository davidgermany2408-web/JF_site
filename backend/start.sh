#!/bin/sh
PORT=${PORT:-8000}

# Применяем миграции если USE_MIGRATIONS=true
if [ "$USE_MIGRATIONS" = "true" ]; then
    echo "🔄 Применение миграций..."
    # Проверяем наличие миграций перед применением
    if [ -f "alembic.ini" ] && [ -d "alembic/versions" ] && [ "$(ls -A alembic/versions/*.py 2>/dev/null | wc -l)" -gt 0 ]; then
        alembic upgrade head || echo "⚠️ Ошибка применения миграций, продолжаем запуск..."
    else
        echo "ℹ️ Миграции не найдены, используем init_db()..."
    fi
fi

# Запускаем приложение
exec uvicorn main:app --host 0.0.0.0 --port $PORT
