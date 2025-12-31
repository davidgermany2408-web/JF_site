# Быстрый деплой на Railway

## 1. Подготовка (уже сделано ✅)
- ✅ Dockerfile создан
- ✅ railway.json настроен
- ✅ requirements.txt обновлен
- ✅ .dockerignore настроен

## 2. Деплой на Railway

### Вариант A: Через веб-интерфейс (рекомендуется)

1. Зайдите на https://railway.app
2. Нажмите **"New Project"**
3. Выберите **"Deploy from GitHub repo"** (если код на GitHub)
   - Или **"Empty Project"** → **"New"** → **"GitHub Repo"**
4. Railway автоматически обнаружит Dockerfile
5. Дождитесь завершения сборки (2-5 минут)
6. Получите URL: `https://your-app.up.railway.app`

### Вариант B: Через Railway CLI

```bash
# Установка CLI
npm i -g @railway/cli

# Логин
railway login

# Инициализация (в корне проекта)
railway init

# Деплой
railway up
```

## 3. Настройка переменных окружения

В Railway: **Settings** → **Variables** → добавьте:
- `ENVIRONMENT=production`
- Другие переменные, если нужны

## 4. Обновление Flutter приложения

После получения URL от Railway, обновите `.env` в `jamiki_fund/`:

```env
API_BASE_URL=https://your-app.up.railway.app/api/v1
WS_BASE_URL=wss://your-app.up.railway.app
```

## 5. Проверка

- Откройте: `https://your-app.up.railway.app`
- API: `https://your-app.up.railway.app/api/v1`
- Админ-панель: `https://your-app.up.railway.app/admin`

## Локальное тестирование Docker

```powershell
# Запустите скрипт тестирования
.\test-docker.ps1

# Или вручную:
docker build -t jamiki-fund-backend .
docker run -p 8000:8000 jamiki-fund-backend
```

## Важно!

- Railway автоматически устанавливает переменную `PORT` - Dockerfile уже настроен
- Для постоянного хранения файлов используйте Railway Volumes или внешние сервисы
- Бесплатно: $5 кредитов каждый месяц

## Проблемы?

1. Проверьте логи в Railway: **Deployments** → выберите деплоймент → **View Logs**
2. Убедитесь, что все зависимости в `requirements.txt`
3. Проверьте, что приложение слушает на `0.0.0.0`, а не `localhost`
