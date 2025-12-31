# Настройка Redis для кэширования

## 🚀 Быстрая установка

### Windows (PowerShell)

```powershell
# Через Chocolatey
choco install redis-64

# Или скачайте с официального сайта:
# https://github.com/microsoftarchive/redis/releases
```

### macOS

```bash
brew install redis
brew services start redis
```

### Linux (Ubuntu/Debian)

```bash
sudo apt-get update
sudo apt-get install redis-server
sudo systemctl start redis
sudo systemctl enable redis
```

## 📝 Настройка

1. **Создайте файл `.env` в папке `backend/`:**

```env
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_PASSWORD=
REDIS_DB=0
```

2. **Или используйте полный URL:**

```env
REDIS_URL=redis://localhost:6379/0
```

## ✅ Проверка работы

### Проверка подключения Redis

```powershell
# Windows
redis-cli ping
# Должно вернуть: PONG
```

```bash
# macOS/Linux
redis-cli ping
# Должно вернуть: PONG
```

### Проверка из Python

```python
import redis
r = redis.Redis(host='localhost', port=6379, db=0)
r.ping()  # Должно вернуть True
```

## 🔧 Использование в приложении

Redis автоматически используется для кэширования:
- **Проекты** - кэш на 5 минут
- **Пользователи** - кэш на 30 минут
- **Комментарии** - кэш на 5 минут
- **Статистика** - кэш на 10 минут
- **Сессии** - кэш на 30 дней
- **Счетчики** (лайки, просмотры) - в реальном времени

## 🎯 Что кэшируется

1. **Списки проектов** - `/api/v1/projects`
2. **Отдельные проекты** - `/api/v1/projects/{id}`
3. **Пользователи** - при авторизации
4. **Комментарии** - `/api/v1/projects/{id}/comments`
5. **Статистика** - для админ-панели
6. **Сессии** - токены пользователей

## 🔄 Инвалидация кэша

Кэш автоматически инвалидируется при:
- Создании нового проекта
- Обновлении проекта
- Добавлении комментария
- Лайке проекта
- Донате

## ⚠️ Если Redis недоступен

Приложение продолжит работать без кэша:
- Все запросы будут идти напрямую в БД
- Производительность может снизиться
- В логах будет предупреждение: `⚠️ Redis недоступен`

## 🐳 Docker (опционально)

```bash
docker run -d -p 6379:6379 --name redis redis:latest
```

## 📊 Мониторинг

```powershell
# Windows
redis-cli info stats
```

```bash
# macOS/Linux
redis-cli info stats
```

## 🔐 Безопасность

Для production настройте пароль:

```env
REDIS_PASSWORD=your_strong_password
```

Или в `redis.conf`:
```
requirepass your_strong_password
```

