# 🚀 Руководство по деплою JamikiFund

## 📋 Оглавление

1. [Быстрый старт](#быстрый-старт)
2. [Подготовка к production](#подготовка-к-production)
3. [Деплой на Railway](#деплой-на-railway)
4. [Настройка Flutter приложения](#настройка-flutter-приложения)
5. [Проверка безопасности](#проверка-безопасности)
6. [Тестирование](#тестирование)
7. [Решение проблем](#решение-проблем)

---

## ⚡ Быстрый старт

### Минимальные шаги для запуска в production:

1. **Генерация JWT_SECRET_KEY:**
   ```bash
   python -c 'import secrets; print(secrets.token_urlsafe(32))'
   ```
   Сохраните этот ключ!

2. **Создание проекта на Railway:**
   - Зайдите на [railway.app](https://railway.app)
   - Создайте новый проект
   - Подключите GitHub репозиторий

3. **Добавление сервисов:**
   - PostgreSQL (обязательно): New → Database → PostgreSQL
   - Redis (рекомендуется): New → Database → Redis

4. **Настройка переменных окружения:**
   ```bash
   JWT_SECRET_KEY=<ваш-ключ>
   ENVIRONMENT=production
   DEBUG=false
   ALLOWED_ORIGINS=https://your-app.railway.app
   USE_MIGRATIONS=true
   ```

5. **Проверка:**
   ```bash
   curl https://your-app.railway.app/health
   ```

**Подробная инструкция ниже ↓**

---

## 🔧 Подготовка к production

### 1. Генерация секретных ключей

**JWT_SECRET_KEY** - критически важный ключ для безопасности:

```bash
# Вариант 1: Python
python -c 'import secrets; print(secrets.token_urlsafe(32))'

# Вариант 2: OpenSSL
openssl rand -hex 32

# Вариант 3: PowerShell (Windows)
[Convert]::ToBase64String((1..32 | ForEach-Object { Get-Random -Maximum 256 }))
```

**⚠️ ВАЖНО:** Сохраните этот ключ в безопасном месте! Без него пользователи не смогут войти в систему.

### 2. Подготовка репозитория

```bash
# Убедитесь, что все файлы закоммичены
git add .
git commit -m "Prepare for production deployment"
git push
```

### 3. Проверка файлов

Убедитесь, что существуют:
- ✅ `backend/Dockerfile`
- ✅ `backend/entrypoint.sh`
- ✅ `backend/requirements.txt`
- ✅ `backend/railway.toml` или `railway.toml`
- ✅ `backend/alembic/versions/` (миграции)

---

## 🚂 Деплой на Railway

### Шаг 1: Создание проекта

1. Зайдите на [railway.app](https://railway.app) и войдите
2. Нажмите **"New Project"**
3. Выберите **"Deploy from GitHub repo"**
4. Выберите ваш репозиторий `JAMIKIFUND`

### Шаг 2: Настройка сервисов

#### Backend (автоматически)

Railway автоматически обнаружит `railway.toml` или `backend/Dockerfile` и настроит деплой.

#### PostgreSQL Database (ОБЯЗАТЕЛЬНО)

1. В проекте Railway нажмите **"New"** → **"Database"** → **"PostgreSQL"**
2. Railway автоматически создаст переменную `DATABASE_URL`
3. Она будет автоматически подключена к вашему сервису

**✅ Проверка:** В настройках сервиса должна появиться переменная `DATABASE_URL`

#### Redis (РЕКОМЕНДУЕТСЯ)

**Почему Redis важен:**
- Ускоряет работу приложения через кэширование
- Улучшает производительность при большом количестве запросов
- Без Redis приложение работает медленнее

**Как добавить:**
1. В проекте Railway нажмите **"New"** → **"Database"** → **"Redis"**
2. Railway автоматически создаст `REDIS_URL` и подключит его

**Примечание:** Приложение работает и без Redis, но с Redis будет значительно быстрее.

### Шаг 3: Переменные окружения

В настройках вашего сервиса (Settings → Variables) добавьте:

#### 🔴 ОБЯЗАТЕЛЬНЫЕ переменные:

```bash
# Секретный ключ (сгенерируйте выше)
JWT_SECRET_KEY=<ваш-сгенерированный-ключ-минимум-32-символа>

# Окружение
ENVIRONMENT=production

# Отладка (ОБЯЗАТЕЛЬНО false в production!)
DEBUG=false

# CORS - укажите ваш домен Railway
ALLOWED_ORIGINS=https://your-app.railway.app
```

#### 🟡 РЕКОМЕНДУЕМЫЕ переменные:

```bash
# Автоматическое применение миграций при запуске
USE_MIGRATIONS=true

# Время жизни JWT токена в часах (720 = 30 дней)
JWT_EXPIRATION_HOURS=720

# Алгоритм JWT (по умолчанию HS256)
JWT_ALGORITHM=HS256
```

#### ✅ Автоматически предоставляются Railway:

- `DATABASE_URL` - подключение к PostgreSQL (создается автоматически)
- `REDIS_URL` - подключение к Redis (если добавлен Redis)
- `PORT` - порт для приложения (Railway управляет автоматически)

### Шаг 4: Настройка домена

1. В Railway Dashboard → Settings → Networking
2. Нажмите **"Generate Domain"** (или добавьте свой домен)
3. **ВАЖНО:** Обновите `ALLOWED_ORIGINS` с новым доменом:
   ```bash
   ALLOWED_ORIGINS=https://your-app.railway.app,https://www.your-app.railway.app
   ```

### Шаг 5: Деплой

Railway автоматически начнет сборку при пуше в репозиторий.

Или нажмите **"Deploy"** вручную в Dashboard.

### Шаг 6: Проверка деплоя

После деплоя проверьте:

1. **Логи** в Railway Dashboard → ваш сервис → Logs
   - Должны быть сообщения об успешном запуске
   - Не должно быть ошибок подключения к БД

2. **Health endpoint:**
   ```
   https://your-app.railway.app/health
   ```
   Должен вернуть: `{"status": "ok", "database": "ok", "redis": "ok"}`

3. **Root endpoint:**
   ```
   https://your-app.railway.app/
   ```
   Должен вернуть: `{"message": "JamikiFund API"}`

---

## 📱 Настройка Flutter приложения

### Шаг 1: Создание .env файла

Создайте файл `.env` в директории `jamiki_fund/`:

```env
# URL вашего production API
API_BASE_URL=https://your-app.railway.app

# WebSocket URL (замените http на ws)
WS_BASE_URL=wss://your-app.railway.app
```

**⚠️ ВАЖНО:** 
- Используйте `https://` для API (не `http://`)
- Используйте `wss://` для WebSocket (не `ws://`)
- Railway автоматически предоставляет HTTPS

**Пример файла:** См. `jamiki_fund/env.production.example`

### Шаг 2: Сборка production версии

#### Для Android:

```bash
cd jamiki_fund

# Сборка APK
flutter build apk --release

# Или сборка App Bundle (для Google Play)
flutter build appbundle --release
```

#### Для iOS:

```bash
cd jamiki_fund

# Сборка для iOS
flutter build ios --release
```

### Шаг 3: Тестирование на реальном устройстве

1. Установите production версию на устройство
2. Проверьте подключение к API
3. Протестируйте основные функции:
   - Регистрация/Вход
   - Просмотр проектов
   - Создание проекта
   - Комментарии
   - Донаты

---

## 🔒 Проверка безопасности

### Чеклист безопасности:

- [ ] `JWT_SECRET_KEY` установлен и не является дефолтным значением
- [ ] `JWT_SECRET_KEY` имеет минимум 32 символа
- [ ] `ENVIRONMENT=production` установлен
- [ ] `DEBUG=false` установлен
- [ ] `ALLOWED_ORIGINS` не содержит `*` (указаны конкретные домены)
- [ ] `ALLOWED_ORIGINS` содержит ваш production домен
- [ ] База данных не находится в репозитории (`.gitignore` настроен)
- [ ] Файлы `uploads/` не находятся в репозитории
- [ ] `.env` файлы не находятся в репозитории
- [ ] HTTPS используется для всех соединений
- [ ] Пароли хешируются через bcrypt (уже реализовано)

### Дополнительные меры безопасности:

1. **Rate Limiting** - уже настроен в `backend/main.py`:
   - Регистрация: 10 запросов/минуту
   - Вход: 5 запросов/минуту
   - Загрузка файлов: 20/час (изображения), 10/час (видео)

2. **Валидация данных** - реализована через Pydantic

3. **CORS** - настроен для production доменов

4. **Security Headers** - добавлены в middleware

**Подробный чеклист:** См. `PRODUCTION_CHECKLIST.md`

---

## 🧪 Тестирование

### Тестирование API endpoints:

```bash
# 1. Health check
curl https://your-app.railway.app/health

# 2. Root endpoint
curl https://your-app.railway.app/

# 3. Список проектов
curl https://your-app.railway.app/api/v1/projects

# 4. Регистрация
curl -X POST https://your-app.railway.app/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"test123","name":"Test User"}'

# 5. Вход
curl -X POST https://your-app.railway.app/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"test123"}'
```

### Тестирование Flutter приложения:

1. **Локальное тестирование:**
   - Запустите backend локально
   - Протестируйте все функции

2. **Production тестирование:**
   - Установите production версию на устройство
   - Протестируйте все функции с production API

---

## 🐛 Решение проблем

### Проблема: Приложение не запускается

**Проверьте:**
1. Логи в Railway Dashboard
2. Все переменные окружения установлены
3. `JWT_SECRET_KEY` установлен и валиден
4. `DATABASE_URL` установлен (Railway создает автоматически)

### Проблема: Ошибка подключения к БД

**Решение:**
1. Убедитесь, что PostgreSQL добавлен в проект
2. Проверьте, что `DATABASE_URL` установлен
3. Проверьте логи на предмет ошибок подключения

### Проблема: CORS ошибки

**Решение:**
1. Убедитесь, что `ALLOWED_ORIGINS` содержит ваш домен
2. Используйте `https://` для production
3. Не используйте `*` в production

### Проблема: Flutter не подключается к API

**Решение:**
1. Проверьте `.env` файл в `jamiki_fund/`
2. Убедитесь, что используется `https://` (не `http://`)
3. Проверьте, что домен правильный
4. Проверьте, что `ALLOWED_ORIGINS` содержит ваш домен

### Проблема: Ошибка миграций

**Решение:**
1. Установите `USE_MIGRATIONS=true`
2. Проверьте логи миграций
3. При необходимости примените миграции вручную через Railway CLI

### Проблема: Ошибка сборки Docker

**Решение:**
1. Проверьте, что `backend/Dockerfile` существует
2. Убедитесь, что все зависимости в `requirements.txt` корректны
3. Проверьте логи сборки в Railway

---

## 📊 Мониторинг и поддержка

### Логирование

Railway автоматически собирает логи:
- Доступны в Dashboard → ваш сервис → Logs
- Мониторьте на предмет ошибок

### Мониторинг производительности

Рекомендуется настроить:
- [ ] Sentry для отслеживания ошибок (уже в requirements.txt)
- [ ] Мониторинг производительности API
- [ ] Алерты для критических ошибок

### Бэкапы

Railway предоставляет автоматические бэкапы PostgreSQL:
- Настройте регулярные бэкапы в Railway Dashboard
- Тестируйте восстановление из бэкапа

### Обновления

1. **Обновление зависимостей:**
   ```bash
   cd backend
   pip list --outdated
   pip install --upgrade <package>
   ```

2. **Обновление миграций:**
   ```bash
   cd backend
   alembic revision --autogenerate -m "описание изменений"
   alembic upgrade head
   ```

---

## ✅ Финальный чеклист перед запуском

### Backend:
- [ ] Проект создан на Railway
- [ ] PostgreSQL добавлен
- [ ] Redis добавлен (рекомендуется)
- [ ] Все переменные окружения установлены
- [ ] `JWT_SECRET_KEY` сгенерирован и установлен
- [ ] `ENVIRONMENT=production` установлен
- [ ] `DEBUG=false` установлен
- [ ] `ALLOWED_ORIGINS` настроен правильно
- [ ] Домен настроен
- [ ] Health check проходит успешно
- [ ] API endpoints работают

### Flutter:
- [ ] `.env` файл создан с production URL
- [ ] Используется `https://` для API
- [ ] Используется `wss://` для WebSocket
- [ ] Production версия собрана
- [ ] Протестировано на реальном устройстве

### Безопасность:
- [ ] Все секретные ключи установлены
- [ ] CORS настроен правильно
- [ ] HTTPS используется везде
- [ ] `.env` файлы не в репозитории
- [ ] База данных не в репозитории

### Тестирование:
- [ ] Все API endpoints протестированы
- [ ] Flutter приложение протестировано
- [ ] Регистрация/Вход работают
- [ ] Создание проектов работает
- [ ] Комментарии работают
- [ ] Донаты работают

---

## 📚 Дополнительные ресурсы

- [Railway Documentation](https://docs.railway.app)
- [Docker Documentation](https://docs.docker.com)
- [FastAPI Deployment](https://fastapi.tiangolo.com/deployment/)
- [Flutter Deployment](https://docs.flutter.dev/deployment)

---

**🎉 Готово! Ваше приложение готово к production запуску!**
