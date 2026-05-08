#!/bin/bash
set -e

echo "Starting JamikiFund backend..."

# Migrations are now handled by Railway's preDeployCommand in railway.toml
# (runs 'alembic upgrade head' in a separate container before this starts)

# Запускаем приложение
echo "Starting Uvicorn server on port ${PORT:-8000}..."
exec uvicorn main:app --host 0.0.0.0 --port ${PORT:-8000}
