#!/bin/bash
set -e

echo "Starting JamikiFund backend..."

# Применяем миграции если USE_MIGRATIONS=true
if [ "$USE_MIGRATIONS" = "true" ]; then
    echo "Applying database migrations..."
    alembic upgrade head
    echo "Migrations applied successfully"
else
    echo "Skipping migrations (USE_MIGRATIONS is not set to 'true')"
fi

# Запускаем приложение
echo "Starting Uvicorn server on port ${PORT:-8000}..."
exec uvicorn main:app --host 0.0.0.0 --port ${PORT:-8000}
