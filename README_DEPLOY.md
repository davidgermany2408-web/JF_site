# 🚀 Деплой на Railway

## Быстрый старт

1. **Подключите репозиторий к Railway**
   - Зайдите на [railway.app](https://railway.app)
   - Создайте новый проект
   - Выберите "Deploy from GitHub repo"
   - Выберите ваш репозиторий

2. **Добавьте PostgreSQL** (обязательно)
   - В проекте нажмите "New" → "Database" → "PostgreSQL"
   - Railway автоматически создаст `DATABASE_URL`

3. **Добавьте Redis** (опционально, но рекомендуется)
   - В проекте нажмите "New" → "Database" → "Redis"
   - Railway автоматически создаст `REDIS_URL`
   - Приложение работает и без Redis, но с ним будет быстрее (кэширование)
   - Подробнее: См. `REDIS_INFO.md`

4. **Настройте переменные окружения**
   - Settings → Variables → Add Variable
   
   Обязательные:
   ```
   JWT_SECRET_KEY=<сгенерируйте: python -c 'import secrets; print(secrets.token_urlsafe(32))'>
   ENVIRONMENT=production
   DEBUG=false
   ALLOWED_ORIGINS=https://your-app.railway.app
   USE_MIGRATIONS=true
   ```

5. **Деплой**
   - Railway автоматически начнет сборку
   - Дождитесь завершения
   - Проверьте логи

6. **Проверка**
   - Откройте `https://your-app.railway.app/health`
   - Должен вернуться статус "healthy"

## Структура файлов

- `backend/Dockerfile` - Docker образ для backend
- `backend/entrypoint.sh` - Скрипт запуска с миграциями
- `railway.json` - Конфигурация Railway
- `docker-compose.yml` - Для локальной разработки

## Подробная документация

- `RAILWAY_DEPLOY.md` - Полная инструкция по деплою
- `DEPLOYMENT_QUICKSTART.md` - Быстрый старт
- `REDIS_INFO.md` - Информация о Redis и кэшировании
- `PRODUCTION_CHECKLIST.md` - Чеклист для production

