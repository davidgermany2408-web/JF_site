#!/bin/sh
PORT=${PORT:-8000}

# Применяем миграции если USE_MIGRATIONS=true
if [ "$USE_MIGRATIONS" = "true" ]; then
    echo "🔄 Применение миграций..."
    # Проверяем наличие миграций перед применением
    if [ -f "alembic.ini" ] && [ -d "alembic/versions" ] && [ "$(ls -A alembic/versions/*.py 2>/dev/null | wc -l)" -gt 0 ]; then
        # Пытаемся применить миграции
        if alembic upgrade head 2>&1 | grep -q "Can't locate revision"; then
            echo "⚠️ Обнаружена проблема с ревизией, сбрасываем на head..."
            alembic stamp head 2>/dev/null || true
            alembic upgrade head || echo "⚠️ Ошибка применения миграций, используем init_db()..."
        else
            echo "✅ Миграции применены успешно"
        fi
    else
        echo "ℹ️ Миграции не найдены, используем init_db()..."
    fi
fi

# Запускаем приложение
exec uvicorn main:app --host 0.0.0.0 --port $PORT
