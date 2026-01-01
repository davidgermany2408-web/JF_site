# 🗄️ Настройка базы данных

## Обзор

Проект использует:
- **Бэкенд**: PostgreSQL (production) или SQLite (разработка)
- **Кэширование**: Redis
- **Миграции**: Alembic

---

## 🚀 Быстрый старт

### Локальная разработка

#### 1. Установите зависимости

```bash
cd backend
pip install -r requirements.txt
```

#### 2. Запустите

```bash
uvicorn main:app --reload
```

База данных создастся автоматически (SQLite по умолчанию).

---

## 📦 PostgreSQL (Production)

### Установка

#### Windows
Скачайте с [официального сайта](https://www.postgresql.org/download/windows/)

#### macOS
```bash
brew install postgresql
brew services start postgresql
```

#### Linux (Ubuntu/Debian)
```bash
sudo apt-get update
sudo apt-get install postgresql
sudo systemctl start postgresql
sudo systemctl enable postgresql
```

### Создание базы данных

```sql
CREATE DATABASE jamikifund;
CREATE USER jamikiuser WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE jamikifund TO jamikiuser;
```

### Настройка

Создайте файл `backend/.env`:

```env
DATABASE_URL=postgresql://jamikiuser:your_password@localhost:5432/jamikifund
```

---

## 🔄 Миграции Alembic

### Первая инициализация

```bash
cd backend

# Если Alembic еще не инициализирован
alembic init alembic

# Создать первую миграцию
alembic revision --autogenerate -m "Initial migration"

# Применить миграции
alembic upgrade head
```

### Создание новых миграций

```bash
# После изменения моделей в models_db.py
alembic revision --autogenerate -m "Add new field to Project"

# Проверьте созданную миграцию в alembic/versions/
# Затем примените:
alembic upgrade head
```

### Команды

```bash
# Текущая версия
alembic current

# История миграций
alembic history

# Откатить последнюю миграцию
alembic downgrade -1

# Откатить все
alembic downgrade base
```

**ВАЖНО:** Всегда проверяйте автогенерированные миграции перед применением!

---

## 💾 Бэкапы

### Автоматические бэкапы

Скрипт для создания бэкапов: `backend/backup_db.py`

```bash
# Создать бэкап
python backend/backup_db.py create

# Список бэкапов
python backend/backup_db.py list

# Очистка старых бэкапов
python backend/backup_db.py cleanup
```

### Настройка

Переменные окружения:

```env
BACKUP_RETENTION_DAYS=30  # Хранить бэкапы 30 дней
```

### Автоматизация (cron)

```bash
# Ежедневные бэкапы в 2:00
0 2 * * * cd /path/to/project && python backend/backup_db.py create
```

### Railway

Railway автоматически создает бэкапы PostgreSQL:
1. Откройте PostgreSQL сервис в Railway
2. Перейдите в раздел "Backups"
3. Настройте расписание бэкапов

---

## 🔌 Redis (Кэширование)

### Установка

#### Windows (PowerShell)
```powershell
choco install redis-64
```

#### macOS
```bash
brew install redis
brew services start redis
```

#### Linux (Ubuntu/Debian)
```bash
sudo apt-get update
sudo apt-get install redis-server
sudo systemctl start redis
sudo systemctl enable redis
```

### Настройка

Создайте файл `backend/.env`:

```env
REDIS_URL=redis://localhost:6379/0
```

### Проверка

```bash
redis-cli ping
# Должно вернуть: PONG
```

### Что кэшируется

- **Проекты** - кэш на 5 минут
- **Пользователи** - кэш на 30 минут
- **Комментарии** - кэш на 5 минут
- **Статистика** - кэш на 10 минут

Кэш автоматически инвалидируется при изменении данных.

### Если Redis недоступен

Приложение продолжит работать без кэша:
- Все запросы будут идти напрямую в БД
- Производительность может снизиться
- В логах будет предупреждение: `⚠️ Redis недоступен`

---

## ⚙️ Connection Pool

### Настройка

Переменные окружения:

```env
DB_POOL_SIZE=10          # Количество постоянных соединений
DB_MAX_OVERFLOW=20       # Максимальное количество дополнительных соединений
DB_POOL_RECYCLE=3600     # Переиспользование соединений через N секунд (1 час)
DB_POOL_TIMEOUT=30       # Таймаут ожидания соединения (30 секунд)
```

### Рекомендации

- **Малая нагрузка**: `POOL_SIZE=5, MAX_OVERFLOW=10`
- **Средняя нагрузка**: `POOL_SIZE=10, MAX_OVERFLOW=20` (по умолчанию)
- **Высокая нагрузка**: `POOL_SIZE=20, MAX_OVERFLOW=40`

### Мониторинг

```sql
-- Проверка активных соединений в PostgreSQL
SELECT count(*) FROM pg_stat_activity WHERE datname = 'jamikifund';

-- Проверка использования пула
SELECT * FROM pg_stat_database WHERE datname = 'jamikifund';
```

---

## 🚀 Деплой на Railway

### Применение миграций

Миграции применяются автоматически при деплое (если `USE_MIGRATIONS=true`).

Для ручного применения через Railway CLI:

```bash
# Установите Railway CLI
npm i -g @railway/cli

# Войдите в аккаунт
railway login

# Подключитесь к проекту
railway link

# Примените миграции
railway run alembic upgrade head
```

### Переменные окружения в Railway

```env
USE_MIGRATIONS=true
DB_POOL_SIZE=10
DB_MAX_OVERFLOW=20
DB_POOL_RECYCLE=3600
DB_POOL_TIMEOUT=30
BACKUP_RETENTION_DAYS=30
```

---

## 🔍 Troubleshooting

### Ошибка: "Target database is not up to date"

```bash
# Проверьте текущую версию
alembic current

# Примените все миграции
alembic upgrade head
```

### Ошибка: "Too many connections"

Увеличьте настройки pool:
```env
DB_POOL_SIZE=20
DB_MAX_OVERFLOW=40
```

### Бэкап не создается

1. Проверьте, что `pg_dump` установлен: `which pg_dump`
2. Проверьте `DATABASE_URL`: `echo $DATABASE_URL`
3. Проверьте права доступа к БД

---

## 📚 Дополнительные ресурсы

- [Alembic Documentation](https://alembic.sqlalchemy.org/)
- [SQLAlchemy Connection Pooling](https://docs.sqlalchemy.org/en/14/core/pooling.html)
- [Railway PostgreSQL Backups](https://docs.railway.app/databases/postgresql#backups)



## Обзор

Проект использует:
- **Бэкенд**: PostgreSQL (production) или SQLite (разработка)
- **Кэширование**: Redis
- **Миграции**: Alembic

---

## 🚀 Быстрый старт

### Локальная разработка

#### 1. Установите зависимости

```bash
cd backend
pip install -r requirements.txt
```

#### 2. Запустите

```bash
uvicorn main:app --reload
```

База данных создастся автоматически (SQLite по умолчанию).

---

## 📦 PostgreSQL (Production)

### Установка

#### Windows
Скачайте с [официального сайта](https://www.postgresql.org/download/windows/)

#### macOS
```bash
brew install postgresql
brew services start postgresql
```

#### Linux (Ubuntu/Debian)
```bash
sudo apt-get update
sudo apt-get install postgresql
sudo systemctl start postgresql
sudo systemctl enable postgresql
```

### Создание базы данных

```sql
CREATE DATABASE jamikifund;
CREATE USER jamikiuser WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE jamikifund TO jamikiuser;
```

### Настройка

Создайте файл `backend/.env`:

```env
DATABASE_URL=postgresql://jamikiuser:your_password@localhost:5432/jamikifund
```

---

## 🔄 Миграции Alembic

### Первая инициализация

```bash
cd backend

# Если Alembic еще не инициализирован
alembic init alembic

# Создать первую миграцию
alembic revision --autogenerate -m "Initial migration"

# Применить миграции
alembic upgrade head
```

### Создание новых миграций

```bash
# После изменения моделей в models_db.py
alembic revision --autogenerate -m "Add new field to Project"

# Проверьте созданную миграцию в alembic/versions/
# Затем примените:
alembic upgrade head
```

### Команды

```bash
# Текущая версия
alembic current

# История миграций
alembic history

# Откатить последнюю миграцию
alembic downgrade -1

# Откатить все
alembic downgrade base
```

**ВАЖНО:** Всегда проверяйте автогенерированные миграции перед применением!

---

## 💾 Бэкапы

### Автоматические бэкапы

Скрипт для создания бэкапов: `backend/backup_db.py`

```bash
# Создать бэкап
python backend/backup_db.py create

# Список бэкапов
python backend/backup_db.py list

# Очистка старых бэкапов
python backend/backup_db.py cleanup
```

### Настройка

Переменные окружения:

```env
BACKUP_RETENTION_DAYS=30  # Хранить бэкапы 30 дней
```

### Автоматизация (cron)

```bash
# Ежедневные бэкапы в 2:00
0 2 * * * cd /path/to/project && python backend/backup_db.py create
```

### Railway

Railway автоматически создает бэкапы PostgreSQL:
1. Откройте PostgreSQL сервис в Railway
2. Перейдите в раздел "Backups"
3. Настройте расписание бэкапов

---

## 🔌 Redis (Кэширование)

### Установка

#### Windows (PowerShell)
```powershell
choco install redis-64
```

#### macOS
```bash
brew install redis
brew services start redis
```

#### Linux (Ubuntu/Debian)
```bash
sudo apt-get update
sudo apt-get install redis-server
sudo systemctl start redis
sudo systemctl enable redis
```

### Настройка

Создайте файл `backend/.env`:

```env
REDIS_URL=redis://localhost:6379/0
```

### Проверка

```bash
redis-cli ping
# Должно вернуть: PONG
```

### Что кэшируется

- **Проекты** - кэш на 5 минут
- **Пользователи** - кэш на 30 минут
- **Комментарии** - кэш на 5 минут
- **Статистика** - кэш на 10 минут

Кэш автоматически инвалидируется при изменении данных.

### Если Redis недоступен

Приложение продолжит работать без кэша:
- Все запросы будут идти напрямую в БД
- Производительность может снизиться
- В логах будет предупреждение: `⚠️ Redis недоступен`

---

## ⚙️ Connection Pool

### Настройка

Переменные окружения:

```env
DB_POOL_SIZE=10          # Количество постоянных соединений
DB_MAX_OVERFLOW=20       # Максимальное количество дополнительных соединений
DB_POOL_RECYCLE=3600     # Переиспользование соединений через N секунд (1 час)
DB_POOL_TIMEOUT=30       # Таймаут ожидания соединения (30 секунд)
```

### Рекомендации

- **Малая нагрузка**: `POOL_SIZE=5, MAX_OVERFLOW=10`
- **Средняя нагрузка**: `POOL_SIZE=10, MAX_OVERFLOW=20` (по умолчанию)
- **Высокая нагрузка**: `POOL_SIZE=20, MAX_OVERFLOW=40`

### Мониторинг

```sql
-- Проверка активных соединений в PostgreSQL
SELECT count(*) FROM pg_stat_activity WHERE datname = 'jamikifund';

-- Проверка использования пула
SELECT * FROM pg_stat_database WHERE datname = 'jamikifund';
```

---

## 🚀 Деплой на Railway

### Применение миграций

Миграции применяются автоматически при деплое (если `USE_MIGRATIONS=true`).

Для ручного применения через Railway CLI:

```bash
# Установите Railway CLI
npm i -g @railway/cli

# Войдите в аккаунт
railway login

# Подключитесь к проекту
railway link

# Примените миграции
railway run alembic upgrade head
```

### Переменные окружения в Railway

```env
USE_MIGRATIONS=true
DB_POOL_SIZE=10
DB_MAX_OVERFLOW=20
DB_POOL_RECYCLE=3600
DB_POOL_TIMEOUT=30
BACKUP_RETENTION_DAYS=30
```

---

## 🔍 Troubleshooting

### Ошибка: "Target database is not up to date"

```bash
# Проверьте текущую версию
alembic current

# Примените все миграции
alembic upgrade head
```

### Ошибка: "Too many connections"

Увеличьте настройки pool:
```env
DB_POOL_SIZE=20
DB_MAX_OVERFLOW=40
```

### Бэкап не создается

1. Проверьте, что `pg_dump` установлен: `which pg_dump`
2. Проверьте `DATABASE_URL`: `echo $DATABASE_URL`
3. Проверьте права доступа к БД

---

## 📚 Дополнительные ресурсы

- [Alembic Documentation](https://alembic.sqlalchemy.org/)
- [SQLAlchemy Connection Pooling](https://docs.sqlalchemy.org/en/14/core/pooling.html)
- [Railway PostgreSQL Backups](https://docs.railway.app/databases/postgresql#backups)



