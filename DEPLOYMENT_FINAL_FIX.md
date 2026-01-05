# Финальное исправление для Railway Deployment

## Проблема

Railway пытается запустить `./start.sh`, но файл не существует. Мы используем `entrypoint.sh`.

## Что было исправлено

✅ Все конфигурационные файлы обновлены:
- `railway.toml` (корень) → `startCommand = "./entrypoint.sh"`
- `railway.json` (корень) → `startCommand = "./entrypoint.sh"`
- `backend/railway.toml` → `startCommand = "./entrypoint.sh"`

✅ Dockerfile правильно настроен:
- `ENTRYPOINT ["./entrypoint.sh"]`
- `RUN chmod +x entrypoint.sh`

✅ `entrypoint.sh` существует и правильный

## Если проблема остается

Railway может использовать настройки из интерфейса, которые имеют приоритет над файлами.

### Решение 1: Обновить через Railway Dashboard

1. Откройте Railway Dashboard
2. Выберите ваш Service
3. Перейдите в **Settings** → **Deploy**
4. Найдите поле **Start Command**
5. Измените с `./start.sh` на `./entrypoint.sh`
6. Сохраните изменения
7. Перезапустите деплой

### Решение 2: Использовать полную команду напрямую

Если Railway все еще не находит `entrypoint.sh`, установите startCommand на:

```
sh -c 'if [ "$USE_MIGRATIONS" = "true" ]; then alembic upgrade head || echo "Migration failed, continuing..."; fi && uvicorn main:app --host 0.0.0.0 --port ${PORT:-8000}'
```

### Решение 3: Убедиться, что Railway использует правильный конфигурационный файл

Railway может использовать:
- `railway.json` (JSON формат)
- `railway.toml` (TOML формат)

Если оба файла существуют, Railway может использовать любой из них. Убедитесь, что в обоих правильные настройки.

## Проверка

После обновления настройки, Railway должен:
1. ✅ Собрать Docker образ успешно
2. ✅ Найти `entrypoint.sh`
3. ✅ Запустить приложение без ошибок

## Альтернативный вариант: Удалить startCommand из конфигурации

Если в Dockerfile установлен `ENTRYPOINT`, можно попробовать удалить `startCommand` из конфигурационных файлов и позволить Docker использовать ENTRYPOINT напрямую.

Однако лучше явно указать startCommand для совместимости.

