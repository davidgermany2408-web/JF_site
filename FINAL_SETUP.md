# 🎯 Финальная настройка: PostgreSQL + SQLite + Redis

## ✅ Что настроено

1. **Бэкенд**: PostgreSQL (по умолчанию) или SQLite (для разработки)
2. **Мобильное приложение**: SQLite для локального кэша
3. **Кэш**: Redis для ускорения запросов

## 🚀 Быстрый старт

### 1. Установите зависимости бэкенда

```powershell
cd backend
pip install -r requirements.txt
```

### 2. Настройте PostgreSQL

#### Вариант A: Использовать существующий PostgreSQL

Создайте файл `backend/.env`:
```env
DATABASE_URL=postgresql://username:password@localhost:5432/jamikifund
```

#### Вариант B: Использовать SQLite (для разработки)

В файле `backend/.env`:
```env
DATABASE_URL=sqlite:///./jamiki_fund.db
```

### 3. Настройте Redis

#### Установка Redis (Windows)

```powershell
# Через Chocolatey
choco install redis-64

# Или скачайте с GitHub:
# https://github.com/microsoftarchive/redis/releases
```

#### Настройка в `.env`

```env
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_PASSWORD=
REDIS_DB=0
```

Или используйте полный URL:
```env
REDIS_URL=redis://localhost:6379/0
```

### 4. Запустите Redis

```powershell
# Windows (если установлен как сервис)
redis-server

# Или проверьте, запущен ли:
redis-cli ping
# Должно вернуть: PONG
```

### 5. Запустите бэкенд

```powershell
cd backend
uvicorn main:app --reload
```

Проверьте логи:
- ✅ `База данных инициализирована`
- ✅ `Redis подключен`

### 6. Установите зависимости мобильного приложения

```powershell
cd jamiki_fund
flutter pub get
```

### 7. Запустите мобильное приложение

```powershell
flutter run
```

## 📊 Что кэшируется в Redis

- **Проекты** - 5 минут
- **Пользователи** - 30 минут
- **Комментарии** - 5 минут
- **Статистика** - 10 минут
- **Сессии** - 30 дней
- **Счетчики** (лайки, просмотры) - в реальном времени

## 🔄 Автоматическая инвалидация кэша

Кэш автоматически очищается при:
- Создании/обновлении проекта
- Добавлении комментария
- Лайке проекта
- Донате

## ⚠️ Если Redis недоступен

Приложение продолжит работать:
- Все запросы пойдут напрямую в PostgreSQL
- В логах будет: `⚠️ Redis недоступен`
- Производительность может снизиться

## 📝 Пример файла `.env`

```env
# PostgreSQL
DATABASE_URL=postgresql://jamikiuser:jamikipass@localhost:5432/jamikifund

# Redis
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_PASSWORD=
REDIS_DB=0
```

## 🎯 Проверка работы

1. **PostgreSQL**: При запуске бэкенда должно быть `✅ База данных инициализирована`
2. **Redis**: При запуске должно быть `✅ Redis подключен`
3. **SQLite (мобильное)**: База создается автоматически при первом запуске

## 📚 Дополнительная документация

- `MIGRATION_GUIDE.md` - Подробное руководство по миграции
- `SETUP_DATABASE.md` - Настройка баз данных
- `REDIS_SETUP.md` - Настройка Redis

