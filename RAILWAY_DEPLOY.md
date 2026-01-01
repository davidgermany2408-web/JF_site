# 🚀 Деплой на Railway - Быстрая инструкция

## 📋 Предварительные требования

1. Аккаунт на [Railway.app](https://railway.app)
2. Репозиторий на GitHub
3. Все изменения закоммичены и запушены

## ⚡ Быстрый деплой (5 минут)

### Шаг 1: Подготовка репозитория

```powershell
git add .
git commit -m "Ready for Railway deployment"
git push origin main
```

### Шаг 2: Создание проекта на Railway

1. Перейдите на [railway.app](https://railway.app)
2. Войдите через GitHub
3. Нажмите **"New Project"**
4. Выберите **"Deploy from GitHub repo"**
5. Выберите ваш репозиторий

### Шаг 3: Добавление базы данных PostgreSQL

1. В проекте Railway нажмите **"+ New"**
2. Выберите **"Database"** → **"Add PostgreSQL"**
3. Railway автоматически создаст базу данных и добавит переменную `DATABASE_URL`

### Шаг 4: Добавление Redis (рекомендуется)

1. В проекте Railway нажмите **"+ New"**
2. Выберите **"Database"** → **"Add Redis"**
3. Railway автоматически создаст Redis и добавит переменную `REDIS_URL`

### Шаг 5: Настройка переменных окружения

Перейдите в **Settings** → **Variables** и добавьте:

#### Обязательные переменные:

```env
JWT_SECRET_KEY=<сгенерируйте безопасный ключ>
ENVIRONMENT=production
DEBUG=False
USE_MIGRATIONS=true
```

**Генерация JWT_SECRET_KEY:**
```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

#### Опциональные переменные (можно оставить по умолчанию):

```env
ALLOWED_ORIGINS=*
RATE_LIMIT_PER_MINUTE=60
RATE_LIMIT_PER_HOUR=1000
LOG_LEVEL=INFO
```

### Шаг 6: Настройка деплоя

1. Перейдите в **Settings** → **Service**
2. Убедитесь, что:
   - **Root Directory**: пусто (или `backend`)
   - **Dockerfile Path**: `Dockerfile`
   - **Start Command**: оставьте пустым (используется из Dockerfile)

### Шаг 7: Деплой

Railway автоматически:
- ✅ Обнаружит Dockerfile
- ✅ Запустит сборку Docker образа
- ✅ Установит все зависимости
- ✅ Запустит приложение

Дождитесь завершения деплоя (проверьте вкладку **Deployments**)

---

## ✅ Проверка работы

### 1. Проверка логов

1. Перейдите в **Deployments**
2. Выберите последний деплой
3. Откройте **Logs**
4. Должны увидеть:
   - `INFO:     Uvicorn running on http://0.0.0.0:8000`
   - `Database initialization complete.`
   - `Redis connected successfully` (если Redis добавлен)

### 2. Health Check

1. Перейдите в **Settings** → **Networking**
2. Скопируйте **Public Domain** (например: `your-app.up.railway.app`)
3. Откройте в браузере: `https://your-app.up.railway.app/health`
4. Должен вернуться JSON:
```json
{
  "status": "healthy",
  "service": "jamiki-fund-backend",
  "database": "connected",
  "redis": "connected",
  "environment": "production"
}
```

### 3. Проверка API

- API документация: `https://your-app.up.railway.app/docs`
- Админ-панель: `https://your-app.up.railway.app/admin`
- API проектов: `https://your-app.up.railway.app/api/v1/projects`

---

## 🔄 Обновление приложения

После изменений в коде:

```powershell
git add .
git commit -m "Описание изменений"
git push origin main
```

Railway автоматически:
1. Обнаружит изменения
2. Запустит новый билд
3. Задеплоит новую версию

---

## 🔧 Troubleshooting

### Ошибка: "Database connection failed"

**Решение:**
1. Убедитесь, что PostgreSQL сервис добавлен
2. Проверьте, что `DATABASE_URL` установлен в переменных окружения
3. Проверьте логи Railway

### Ошибка: "Redis connection failed"

**Решение:**
1. Redis не обязателен - приложение будет работать без него
2. Если хотите использовать Redis, добавьте Redis сервис
3. Проверьте, что `REDIS_URL` установлен

### Ошибка: "Port already in use"

**Решение:**
- Railway автоматически устанавливает переменную `PORT`
- Убедитесь, что `start.sh` использует `$PORT`

### Ошибка: "ModuleNotFoundError"

**Решение:**
1. Проверьте, что все зависимости в `requirements.txt`
2. Проверьте логи сборки Docker образа

### Ошибка: "Healthcheck failed"

**Решение:**
1. Проверьте, что эндпоинт `/health` возвращает статус
2. Увеличьте `healthcheckTimeout` в `railway.toml`
3. Проверьте логи приложения

---

## 📊 Мониторинг

Railway предоставляет:
- **Metrics** - CPU, Memory, Network
- **Logs** - логи приложения в реальном времени
- **Deployments** - история деплоев

---

## 🎯 Следующие шаги

1. ✅ Настройте кастомный домен (опционально)
2. ✅ Настройте резервное копирование PostgreSQL
3. ✅ Настройте Sentry для отслеживания ошибок
4. ✅ Обновите мобильное приложение с новым URL API

---

## 📚 Дополнительная информация

- [DEPLOY.md](./docs/DEPLOY.md) - подробная документация по деплою
- [PRODUCTION.md](./docs/PRODUCTION.md) - настройки для production
- [Railway Documentation](https://docs.railway.app)

