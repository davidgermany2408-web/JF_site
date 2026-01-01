#!/bin/sh
PORT=${PORT:-8000}

# Применяем миграции если USE_MIGRATIONS=true
if [ "$USE_MIGRATIONS" = "true" ]; then
    echo "🔄 Применение миграций..."
    alembic upgrade head || echo "⚠️ Ошибка применения миграций, продолжаем запуск..."
fi

# Graceful shutdown handler
cleanup() {
    echo "🛑 Получен сигнал завершения, останавливаем сервер..."
    kill -TERM "$PID"
    wait "$PID"
    exit 0
}

trap cleanup SIGTERM SIGINT

# Запускаем приложение в фоне
uvicorn main:app --host 0.0.0.0 --port $PORT &
PID=$!

# Ждем завершения процесса
wait $PID


# Применяем миграции если USE_MIGRATIONS=true
if [ "$USE_MIGRATIONS" = "true" ]; then
    echo "🔄 Применение миграций..."
    alembic upgrade head || echo "⚠️ Ошибка применения миграций, продолжаем запуск..."
fi

# Graceful shutdown handler
cleanup() {
    echo "🛑 Получен сигнал завершения, останавливаем сервер..."
    kill -TERM "$PID"
    wait "$PID"
    exit 0
}

trap cleanup SIGTERM SIGINT

# Запускаем приложение в фоне
uvicorn main:app --host 0.0.0.0 --port $PORT &
PID=$!

# Ждем завершения процесса
wait $PID
