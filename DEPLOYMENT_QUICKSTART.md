# 🚀 Быстрый деплой на Railway

## Шаг 1: Подготовка репозитория

```bash
# Убедитесь, что все файлы закоммичены
git add .
git commit -m "Prepare for Railway deployment"
git push
```

## Шаг 2: Создание проекта на Railway

1. Зайдите на [railway.app](https://railway.app) и войдите
2. Нажмите **"New Project"**
3. Выберите **"Deploy from GitHub repo"**
4. Выберите ваш репозиторий `JAMIKIFUND`

## Шаг 3: Настройка сервисов

### Backend (автоматически)

Railway автоматически обнаружит `railway.json` и использует Dockerfile из `backend/Dockerfile`

### PostgreSQL Database

1. В проекте нажмите **"New"** → **"Database"** → **"PostgreSQL"**
2. Railway автоматически создаст переменную `DATABASE_URL`
3. Она будет автоматически подключена к вашему сервису

### Redis (опционально, но рекомендуется)

**Важно:** Redis используется для кэширования и ускорения работы приложения. Без Redis приложение будет работать, но медленнее.

1. В проекте нажмите **"New"** → **"Database"** → **"Redis"**
2. Railway автоматически создаст `REDIS_URL` и подключит его к вашему сервису
3. Ничего дополнительно настраивать не нужно - все работает автоматически

## Шаг 4: Переменные окружения

В настройках вашего сервиса (Settings → Variables) добавьте:

### Обязательные:

```bash
JWT_SECRET_KEY=<сгенерируйте ключ>
ENVIRONMENT=production
DEBUG=false
ALLOWED_ORIGINS=https://your-app.railway.app
```

### Генерация JWT_SECRET_KEY:

```bash
python -c 'import secrets; print(secrets.token_urlsafe(32))'
```

### Опциональные:

```bash
USE_MIGRATIONS=true
JWT_EXPIRATION_HOURS=720
```

**Важно:** Railway автоматически предоставляет:
- ✅ `DATABASE_URL` (для PostgreSQL) - **обязательно**
- ✅ `REDIS_URL` (для Redis, если добавлен) - **опционально, но рекомендуется**
- ✅ `PORT` (порт для приложения)

## Шаг 5: Деплой

Railway автоматически начнет сборку при пуше в репозиторий.

Или нажмите **"Deploy"** вручную в Dashboard.

## Шаг 6: Проверка

После деплоя проверьте:

1. **Логи** в Railway Dashboard → вашего сервиса → Logs
2. **Health endpoint**: `https://your-app.railway.app/health`
3. **API endpoint**: `https://your-app.railway.app/`

## Шаг 7: Настройка домена

1. Settings → Networking
2. Нажмите **"Generate Domain"** или добавьте свой домен
3. Обновите `ALLOWED_ORIGINS` с новым доменом

## Шаг 8: Добавление Redis (рекомендуется)

Redis ускоряет работу приложения через кэширование:

1. В проекте нажмите **"New"** → **"Database"** → **"Redis"**
2. Railway автоматически подключит Redis к вашему сервису
3. Ничего дополнительно настраивать не нужно

**Примечание:** Redis опционален - приложение работает и без него, но с Redis будет быстрее.

Подробнее: См. `REDIS_INFO.md`

## ✅ Готово!

Ваше приложение должно быть доступно по адресу Railway.

---

**Подробная документация:** 
- `RAILWAY_DEPLOY.md` - Полная инструкция
- `REDIS_INFO.md` - Информация о Redis
- `PRODUCTION_CHECKLIST.md` - Чеклист безопасности

