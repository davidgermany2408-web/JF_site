# 🚂 Деплой на Railway - Краткая инструкция

## ✅ Что уже настроено

- ✅ Dockerfile для контейнеризации
- ✅ Автоматическое определение DATABASE_URL из Railway
- ✅ Автоматическое определение REDIS_URL из Railway
- ✅ railway.toml для конфигурации
- ✅ start.sh для запуска с правильным портом

## 🚀 Быстрый старт

### 1. Закоммитьте изменения

```powershell
git add .
git commit -m "Ready for Railway deployment"
git push origin main
```

### 2. Создайте проект на Railway

1. Откройте [railway.app](https://railway.app)
2. **New Project** → **Deploy from GitHub repo**
3. Выберите ваш репозиторий

### 3. Добавьте PostgreSQL

1. В проекте Railway: **+ New** → **Database** → **Add PostgreSQL**
2. Railway автоматически добавит `DATABASE_URL`

### 4. Добавьте Redis (опционально)

1. В проекте Railway: **+ New** → **Database** → **Add Redis**
2. Railway автоматически добавит `REDIS_URL`

### 5. Готово!

Railway автоматически:
- Определит Dockerfile
- Установит зависимости
- Запустит приложение
- Настроит переменные окружения

## 🔍 Проверка

1. Откройте **Settings** → **Networking**
2. Скопируйте **Public Domain**
3. Проверьте:
   - `https://your-app.railway.app/` - Healthcheck
   - `https://your-app.railway.app/api/v1/projects` - API

## 📝 Обновление

Просто делайте push в main ветку:

```powershell
git push origin main
```

Railway автоматически задеплоит новую версию!

## 📚 Подробная документация

См. `RAILWAY_DEPLOY.md` для полной инструкции.

