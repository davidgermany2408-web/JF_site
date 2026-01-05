#!/bin/sh
# Скрипт для исправления проблем с миграциями Alembic

echo "🔍 Проверка текущей ревизии Alembic..."

# Проверяем текущую ревизию в базе данных
CURRENT_REV=$(alembic current 2>&1 | grep -oP '\(rev: \K[^)]+' || echo "")

if [ -n "$CURRENT_REV" ]; then
    echo "📌 Текущая ревизия в БД: $CURRENT_REV"
    
    # Если ревизия не существует в файлах, сбрасываем
    if [ ! -f "alembic/versions/${CURRENT_REV}_*.py" ] && [ "$CURRENT_REV" != "58623ea12f0f" ]; then
        echo "⚠️ Ревизия $CURRENT_REV не найдена, сбрасываем миграции..."
        alembic stamp head
    fi
else
    echo "ℹ️ Ревизия не найдена, применяем миграции с начала..."
    alembic stamp head
fi

echo "✅ Применение миграций..."
alembic upgrade head




