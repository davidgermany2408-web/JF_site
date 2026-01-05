# Деплой на Railway с Docker

## 🚀 Быстрый старт

### 1. Подготовка

1. Убедитесь, что все файлы закоммичены в Git
2. Проверьте, что `backend/Dockerfile` существует
3. Убедитесь, что `backend/requirements.txt` обновлен

### 2. Создание проекта на Railway

1. Зайдите на [railway.app](https://railway.app)
2. Создайте новый проект
3. Выберите "Deploy from GitHub repo" или "Empty Project"

### 3. Настройка сервисов

#### Backend (Docker)

1. В проекте Railway нажмите "New" → "GitHub Repo"
2. Выберите ваш репозиторий
3. Railway автоматически обнаружит `railway.json` или `backend/Dockerfile`
4. Если не обнаружен, выберите "Dockerfile" и укажите путь: `backend/Dockerfile`

#### PostgreSQL Database

1. В проекте Railway нажмите "New" → "Database" → "PostgreSQL"
2. Railway автоматически создаст переменную `DATABASE_URL`
3. Она будет автоматически подключена к вашему сервису

#### Redis (опционально, но рекомендуется для production)

**Важно:** Redis используется для кэширования проектов, сессий и избранного. Приложение работает и без Redis, но с кэшем будет быстрее.

1. В проекте Railway нажмите **"New"** → **"Database"** → **"Redis"**
2. Railway автоматически создаст переменную `REDIS_URL`
3. `REDIS_URL` автоматически будет доступен вашему сервису (не нужно добавлять вручную)
4. Если Redis не добавлен, приложение продолжит работу, но без кэширования

### 4. Настройка переменных окружения

В настройках вашего сервиса (Settings → Variables) добавьте:

#### Обязательные:

```bash
JWT_SECRET_KEY=<сгенерируйте: python -c 'import secrets; print(secrets.token_urlsafe(32))'>
ENVIRONMENT=production
DEBUG=false
ALLOWED_ORIGINS=https://yourdomain.com,https://www.yourdomain.com
```

#### Опциональные:

```bash
USE_MIGRATIONS=true
JWT_EXPIRATION_HOURS=720
PORT=8000
```

**Важно:** Railway автоматически предоставляет:
- `DATABASE_URL` - для PostgreSQL
- `REDIS_URL` - для Redis (если добавлен)
- `PORT` - порт для приложения

### 5. Деплой

1. Railway автоматически начнет сборку при пуше в репозиторий
2. Или нажмите "Deploy" вручную
3. Дождитесь завершения сборки

### 6. Проверка

После деплоя:

1. Проверьте логи в Railway Dashboard
2. Откройте URL вашего сервиса
3. Проверьте `/health` endpoint:
   ```
   https://your-app.railway.app/health
   ```

### 7. Настройка домена (опционально)

1. В настройках сервиса → Settings → Networking
2. Нажмите "Generate Domain" или добавьте свой домен
3. Обновите `ALLOWED_ORIGINS` с новым доменом

## 🔧 Локальная разработка с Docker

### Запуск с docker-compose:

```bash
# Создайте .env файл в корне проекта
JWT_SECRET_KEY=your-dev-secret-key
ENVIRONMENT=development
DEBUG=true

# Запустите все сервисы
docker-compose up -d

# Примените миграции
docker-compose exec backend alembic upgrade head

# Просмотр логов
docker-compose logs -f backend
```

### Остановка:

```bash
docker-compose down
```

## 📝 Структура файлов

```
.
├── backend/
│   ├── Dockerfile          # Docker образ для backend
│   ├── .dockerignore       # Исключения для Docker
│   ├── requirements.txt    # Python зависимости
│   └── ...
├── docker-compose.yml      # Локальная разработка
├── railway.json           # Конфигурация Railway
└── RAILWAY_DEPLOY.md      # Этот файл
```

## ⚠️ Важные замечания

1. **JWT_SECRET_KEY**: Обязательно установите уникальный ключ в production
2. **ALLOWED_ORIGINS**: Не используйте `*` в production
3. **Миграции**: Установите `USE_MIGRATIONS=true` для автоматического применения
4. **Логи**: Проверяйте логи в Railway Dashboard при проблемах
5. **Бэкапы**: Railway автоматически делает бэкапы PostgreSQL

## 🐛 Решение проблем

### Ошибка сборки Docker

- Проверьте, что `backend/Dockerfile` существует
- Убедитесь, что все зависимости в `requirements.txt` корректны
- Проверьте логи сборки в Railway

### Ошибка подключения к БД

- Убедитесь, что PostgreSQL сервис создан
- Проверьте, что `DATABASE_URL` установлен автоматически
- Проверьте логи подключения

### Ошибка миграций

- Установите `USE_MIGRATIONS=true`
- Проверьте логи миграций
- При необходимости примените миграции вручную через Railway CLI

## 📚 Дополнительные ресурсы

- [Railway Documentation](https://docs.railway.app)
- [Docker Documentation](https://docs.docker.com)
- [FastAPI Deployment](https://fastapi.tiangolo.com/deployment/)

