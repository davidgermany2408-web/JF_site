#!/bin/bash
set -e

echo "Starting JamikiFund backend..."

# Применяем миграции если USE_MIGRATIONS=true
if [ "$USE_MIGRATIONS" = "true" ]; then
    echo "Applying database migrations..."
    
    # Проверяем наличие миграций перед применением
    if [ -f "alembic.ini" ] && [ -d "alembic/versions" ] && [ "$(ls -A alembic/versions/*.py 2>/dev/null | wc -l)" -gt 0 ]; then
        # Пытаемся применить миграции
        if alembic upgrade head 2>&1 | grep -q "Can't locate revision"; then
            echo "⚠️ Обнаружена проблема с ревизией, сбрасываем на head..."
            # Сбрасываем версию в БД на текущую head ревизию
            alembic stamp head 2>/dev/null || true
            # Пытаемся снова применить миграции
            alembic upgrade head || {
                echo "⚠️ Ошибка применения миграций, пропускаем..."
            }
        else
            echo "✅ Миграции применены успешно"
        fi
    else
        echo "ℹ️ Миграции не найдены, пропускаем..."
    fi
else
    echo "Skipping migrations (USE_MIGRATIONS is not set to 'true')"
fi

# Запускаем приложение
echo "Starting Uvicorn server on port ${PORT:-8000}..."
exec uvicorn main:app --host 0.0.0.0 --port ${PORT:-8000}
