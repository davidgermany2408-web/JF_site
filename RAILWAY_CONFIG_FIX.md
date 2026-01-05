# Исправление конфигурации Railway

## Проблема

Railway пытался запустить `./start.sh`, но мы используем `entrypoint.sh`.

## Решение

Обновлены все файлы конфигурации Railway:

1. **`railway.toml`** (корень) - обновлен `startCommand` на `./entrypoint.sh`
2. **`railway.json`** (корень) - уже был правильным (`./entrypoint.sh`)
3. **`backend/railway.toml`** - уже был правильным (`./entrypoint.sh`)

## Важно

Railway может использовать настройки из нескольких мест в следующем порядке приоритета:

1. Настройки в интерфейсе Railway (Service Settings)
2. `railway.json` или `railway.toml` в корне проекта
3. `backend/railway.toml` или `backend/railway.json`

## Если проблема остается

Если после обновления файлов Railway все еще пытается запустить `start.sh`:

1. Перейдите в Railway Dashboard
2. Откройте ваш Service
3. Перейдите в Settings → Deploy
4. Убедитесь, что **Start Command** установлен на `./entrypoint.sh`
5. Сохраните изменения

## Альтернативный вариант

Если Railway не находит `entrypoint.sh`, можно установить startCommand напрямую:

```
sh -c 'if [ "$USE_MIGRATIONS" = "true" ]; then alembic upgrade head || echo "Migration failed, continuing..."; fi && uvicorn main:app --host 0.0.0.0 --port $PORT'
```

Но лучше использовать `entrypoint.sh`, так как он уже правильно настроен.

