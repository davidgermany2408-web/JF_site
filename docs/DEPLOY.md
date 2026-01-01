# 🚀 Деплой на Railway

## ⚡ Быстрый старт (5 минут)

### 1. Подготовьте код

```powershell
git add .
git commit -m "Ready for Railway"
git push origin main
```

### 2. Создайте проект на Railway

1. Откройте [railway.app](https://railway.app)
2. **New Project** → **Deploy from GitHub repo**
3. Выберите ваш репозиторий

### 3. Добавьте базы данных

1. **+ New** → **Database** → **Add PostgreSQL**
2. **+ New** → **Database** → **Add Redis** (опционально)

### 4. Готово! 🎉

Railway автоматически:
- ✅ Определит Dockerfile
- ✅ Установит зависимости
- ✅ Запустит приложение
- ✅ Настроит переменные окружения

---

## 📋 Подробная инструкция

### Шаг 1: Подготовка проекта

Убедитесь, что проект готов:
- ✅ Все зависимости установлены
- ✅ Код работает локально
- ✅ Все изменения закоммичены в Git

### Шаг 2: Настройка Railway

#### 2.1. Создайте проект

1. Перейдите на [railway.app](https://railway.app)
2. Войдите через GitHub
3. Нажмите **"New Project"**
4. Выберите **"Deploy from GitHub repo"**
5. Выберите ваш репозиторий

#### 2.2. Добавьте PostgreSQL

1. В проекте Railway нажмите **"+ New"**
2. Выберите **"Database"** → **"Add PostgreSQL"**
3. Railway автоматически создаст базу данных
4. Переменная `DATABASE_URL` будет автоматически добавлена

#### 2.3. Добавьте Redis (опционально, но рекомендуется)

1. В проекте Railway нажмите **"+ New"**
2. Выберите **"Database"** → **"Add Redis"**
3. Railway автоматически создаст Redis
4. Переменная `REDIS_URL` будет автоматически добавлена

### Шаг 3: Настройка переменных окружения

Railway автоматически добавит:
- `DATABASE_URL` - из PostgreSQL сервиса
- `REDIS_URL` - из Redis сервиса (если добавлен)
- `PORT` - порт для приложения (автоматически)

**Дополнительные переменные (обязательные для production):**

1. Перейдите в **Settings** → **Variables**
2. Добавьте необходимые переменные (см. [PRODUCTION.md](./PRODUCTION.md))

### Шаг 4: Настройка деплоя

1. Перейдите в **Settings** → **Service**
2. Убедитесь, что:
   - **Root Directory**: оставьте пустым
   - **Dockerfile Path**: `./Dockerfile`
   - **Start Command**: оставьте пустым (используется из Dockerfile)

---

## ✅ Проверка работы

### 1. Проверьте логи

1. Перейдите в **Deployments**
2. Выберите последний деплой
3. Откройте **Logs**
4. Должны увидеть:
   - `✅ База данных подключена`
   - `✅ Redis подключен` (если Redis добавлен)

### 2. Проверьте healthcheck

1. Перейдите в **Settings** → **Networking**
2. Скопируйте **Public Domain**
3. Откройте в браузере: `https://your-domain.railway.app/health`
4. Должен вернуться статус `{"status": "healthy", ...}`

### 3. Проверьте API

- API документация: `https://your-domain.railway.app/docs`
- Админ-панель: `https://your-domain.railway.app/admin`
- API проектов: `https://your-domain.railway.app/api/v1/projects`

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

### Ошибка: "Healthcheck failed"

**Решение:**
1. Проверьте, что эндпоинт `/health` возвращает статус
2. Увеличьте `healthcheckTimeout` в `railway.json`
3. Проверьте логи приложения

---

## 📊 Мониторинг

Railway предоставляет:
- **Metrics** - CPU, Memory, Network
- **Logs** - логи приложения в реальном времени
- **Deployments** - история деплоев

---

## 🎯 Следующие шаги

1. ✅ Настройте переменные окружения для production (см. [PRODUCTION.md](./PRODUCTION.md))
2. ✅ Настройте домен (опционально)
3. ✅ Настройте резервное копирование PostgreSQL
4. ✅ Настройте мониторинг
5. ✅ Обновите мобильное приложение с новым URL API

---

## 📚 Полезные ссылки

- [Railway Documentation](https://docs.railway.app)
- [Railway Discord](https://discord.gg/railway)



## ⚡ Быстрый старт (5 минут)

### 1. Подготовьте код

```powershell
git add .
git commit -m "Ready for Railway"
git push origin main
```

### 2. Создайте проект на Railway

1. Откройте [railway.app](https://railway.app)
2. **New Project** → **Deploy from GitHub repo**
3. Выберите ваш репозиторий

### 3. Добавьте базы данных

1. **+ New** → **Database** → **Add PostgreSQL**
2. **+ New** → **Database** → **Add Redis** (опционально)

### 4. Готово! 🎉

Railway автоматически:
- ✅ Определит Dockerfile
- ✅ Установит зависимости
- ✅ Запустит приложение
- ✅ Настроит переменные окружения

---

## 📋 Подробная инструкция

### Шаг 1: Подготовка проекта

Убедитесь, что проект готов:
- ✅ Все зависимости установлены
- ✅ Код работает локально
- ✅ Все изменения закоммичены в Git

### Шаг 2: Настройка Railway

#### 2.1. Создайте проект

1. Перейдите на [railway.app](https://railway.app)
2. Войдите через GitHub
3. Нажмите **"New Project"**
4. Выберите **"Deploy from GitHub repo"**
5. Выберите ваш репозиторий

#### 2.2. Добавьте PostgreSQL

1. В проекте Railway нажмите **"+ New"**
2. Выберите **"Database"** → **"Add PostgreSQL"**
3. Railway автоматически создаст базу данных
4. Переменная `DATABASE_URL` будет автоматически добавлена

#### 2.3. Добавьте Redis (опционально, но рекомендуется)

1. В проекте Railway нажмите **"+ New"**
2. Выберите **"Database"** → **"Add Redis"**
3. Railway автоматически создаст Redis
4. Переменная `REDIS_URL` будет автоматически добавлена

### Шаг 3: Настройка переменных окружения

Railway автоматически добавит:
- `DATABASE_URL` - из PostgreSQL сервиса
- `REDIS_URL` - из Redis сервиса (если добавлен)
- `PORT` - порт для приложения (автоматически)

**Дополнительные переменные (обязательные для production):**

1. Перейдите в **Settings** → **Variables**
2. Добавьте необходимые переменные (см. [PRODUCTION.md](./PRODUCTION.md))

### Шаг 4: Настройка деплоя

1. Перейдите в **Settings** → **Service**
2. Убедитесь, что:
   - **Root Directory**: оставьте пустым
   - **Dockerfile Path**: `./Dockerfile`
   - **Start Command**: оставьте пустым (используется из Dockerfile)

---

## ✅ Проверка работы

### 1. Проверьте логи

1. Перейдите в **Deployments**
2. Выберите последний деплой
3. Откройте **Logs**
4. Должны увидеть:
   - `✅ База данных подключена`
   - `✅ Redis подключен` (если Redis добавлен)

### 2. Проверьте healthcheck

1. Перейдите в **Settings** → **Networking**
2. Скопируйте **Public Domain**
3. Откройте в браузере: `https://your-domain.railway.app/health`
4. Должен вернуться статус `{"status": "healthy", ...}`

### 3. Проверьте API

- API документация: `https://your-domain.railway.app/docs`
- Админ-панель: `https://your-domain.railway.app/admin`
- API проектов: `https://your-domain.railway.app/api/v1/projects`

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

### Ошибка: "Healthcheck failed"

**Решение:**
1. Проверьте, что эндпоинт `/health` возвращает статус
2. Увеличьте `healthcheckTimeout` в `railway.json`
3. Проверьте логи приложения

---

## 📊 Мониторинг

Railway предоставляет:
- **Metrics** - CPU, Memory, Network
- **Logs** - логи приложения в реальном времени
- **Deployments** - история деплоев

---

## 🎯 Следующие шаги

1. ✅ Настройте переменные окружения для production (см. [PRODUCTION.md](./PRODUCTION.md))
2. ✅ Настройте домен (опционально)
3. ✅ Настройте резервное копирование PostgreSQL
4. ✅ Настройте мониторинг
5. ✅ Обновите мобильное приложение с новым URL API

---

## 📚 Полезные ссылки

- [Railway Documentation](https://docs.railway.app)
- [Railway Discord](https://discord.gg/railway)



