# ✅ Чеклист готовности к деплою на Railway

## 📋 Файлы проекта

- [x] `Dockerfile` - готов для Railway
- [x] `railway.toml` - создан с конфигурацией
- [x] `backend/requirements.txt` - очищен от дубликатов, добавлен pydantic-settings
- [x] `backend/start.sh` - очищен от дубликатов, использует PORT из окружения
- [x] `RAILWAY_DEPLOY.md` - создана быстрая инструкция по деплою

## 🔧 Конфигурация

- [x] `backend/config.py` - использует переменные окружения
- [x] `backend/main.py` - использует PORT из окружения (через start.sh)
- [x] Health check endpoint - проверяет БД и Redis
- [x] Redis интеграция - cache_service.py готов

## 📦 Зависимости

- [x] Все зависимости в `requirements.txt`
- [x] `pydantic-settings` добавлен
- [x] Redis 5.0.1 правильно импортирован в cache_service.py

## 🌐 Переменные окружения для Railway

### Автоматически добавляются Railway:
- `DATABASE_URL` - из PostgreSQL сервиса
- `REDIS_URL` - из Redis сервиса (если добавлен)
- `PORT` - автоматически

### Нужно добавить вручную:
- `JWT_SECRET_KEY` - сгенерировать: `python -c "import secrets; print(secrets.token_urlsafe(32))"`
- `ENVIRONMENT=production`
- `DEBUG=False`
- `USE_MIGRATIONS=true`
- `ALLOWED_ORIGINS=*` (или конкретные домены)

## 🚀 Шаги для деплоя

1. **Подготовка кода:**
   ```powershell
   git add .
   git commit -m "Ready for Railway deployment"
   git push origin main
   ```

2. **Создание проекта на Railway:**
   - Перейти на railway.app
   - New Project → Deploy from GitHub repo
   - Выбрать репозиторий

3. **Добавление баз данных:**
   - Добавить PostgreSQL
   - Добавить Redis (рекомендуется)

4. **Настройка переменных окружения:**
   - Settings → Variables
   - Добавить необходимые переменные

5. **Проверка деплоя:**
   - Проверить логи
   - Проверить /health endpoint
   - Проверить /docs (API документация)

## ✅ После деплоя

- [ ] Проверить health check: `https://your-app.railway.app/health`
- [ ] Проверить API docs: `https://your-app.railway.app/docs`
- [ ] Проверить админ-панель: `https://your-app.railway.app/admin`
- [ ] Обновить URL API в Flutter приложении
- [ ] Настроить кастомный домен (опционально)
- [ ] Настроить Sentry (опционально)

## 📚 Документация

- `RAILWAY_DEPLOY.md` - быстрая инструкция по деплою
- `docs/DEPLOY.md` - подробная документация
- `docs/PRODUCTION.md` - production настройки
- `.env.example` - пример переменных окружения

