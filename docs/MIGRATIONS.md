# 🔄 Миграции базы данных

## Обзор

Проект использует Alembic для управления миграциями базы данных.

---

## 🚀 Первая инициализация

### Шаг 1: Инициализация Alembic (если еще не сделано)

```bash
cd backend
alembic init alembic
```

**Примечание:** Если директория `alembic` уже существует, этот шаг можно пропустить.

### Шаг 2: Создание первой миграции

```bash
# Создать миграцию на основе текущих моделей
alembic revision --autogenerate -m "Initial migration"

# Это создаст файл в backend/alembic/versions/
# Например: 001_initial_migration.py
```

### Шаг 3: Проверка миграции

**ВАЖНО:** Всегда проверяйте автогенерированные миграции перед применением!

Откройте созданный файл миграции и убедитесь, что:
- Все таблицы создаются правильно
- Все индексы включены
- Нет лишних изменений

### Шаг 4: Применение миграции

```bash
# Применить миграцию
alembic upgrade head

# Проверить текущую версию
alembic current
```

### Шаг 5: Для production

В production миграции применяются автоматически при деплое через `start.sh`:

```bash
# start.sh автоматически выполнит:
alembic upgrade head
```

Или вручную через Railway CLI:

```bash
railway run alembic upgrade head
```

---

## 📝 Создание новых миграций

### После изменения моделей

1. Измените модели в `backend/models_db.py`

2. Создайте миграцию:
```bash
alembic revision --autogenerate -m "Описание изменений"
```

3. Проверьте созданную миграцию в `backend/alembic/versions/`

4. Примените миграцию:
```bash
alembic upgrade head
```

### Ручное создание миграции

Если автогенерация не подходит:

```bash
alembic revision -m "Описание изменений"
```

Затем отредактируйте созданный файл в `backend/alembic/versions/`.

---

## 🔍 Управление миграциями

### Просмотр статуса

```bash
# Текущая версия
alembic current

# История миграций
alembic history

# История с подробностями
alembic history --verbose
```

### Откат миграций

```bash
# Откатить последнюю миграцию
alembic downgrade -1

# Откатить до конкретной версии
alembic downgrade <revision>

# Откатить все миграции (осторожно!)
alembic downgrade base
```

---

## ⚠️ Важные замечания

1. **Не используйте `init_db()` в production** - только миграции
2. **Всегда тестируйте миграции** на тестовой БД перед production
3. **Создавайте бэкапы** перед применением миграций в production
4. **Не редактируйте примененные миграции** - создавайте новые
5. **Проверяйте автогенерированные миграции** перед применением

---

## 🔧 Troubleshooting

### Ошибка: "Target database is not up to date"

```bash
# Проверьте текущую версию
alembic current

# Примените все миграции
alembic upgrade head
```

### Ошибка: "Can't locate revision identified by..."

```bash
# Проверьте историю миграций
alembic history

# Если нужно, откатите до базовой версии
alembic downgrade base

# Затем примените все миграции заново
alembic upgrade head
```

### Миграция не видит изменения в моделях

1. Убедитесь, что модели импортированы в `alembic/env.py`:
```python
from models_db import UserDB, ProjectDB, CommentDB, DonationDB, LikeDB, SessionDB
```

2. Проверьте, что `target_metadata = Base.metadata` настроен правильно

---

## 📚 Дополнительные ресурсы

- [Alembic Documentation](https://alembic.sqlalchemy.org/)
- [DATABASE.md](./DATABASE.md) - настройка базы данных



## Обзор

Проект использует Alembic для управления миграциями базы данных.

---

## 🚀 Первая инициализация

### Шаг 1: Инициализация Alembic (если еще не сделано)

```bash
cd backend
alembic init alembic
```

**Примечание:** Если директория `alembic` уже существует, этот шаг можно пропустить.

### Шаг 2: Создание первой миграции

```bash
# Создать миграцию на основе текущих моделей
alembic revision --autogenerate -m "Initial migration"

# Это создаст файл в backend/alembic/versions/
# Например: 001_initial_migration.py
```

### Шаг 3: Проверка миграции

**ВАЖНО:** Всегда проверяйте автогенерированные миграции перед применением!

Откройте созданный файл миграции и убедитесь, что:
- Все таблицы создаются правильно
- Все индексы включены
- Нет лишних изменений

### Шаг 4: Применение миграции

```bash
# Применить миграцию
alembic upgrade head

# Проверить текущую версию
alembic current
```

### Шаг 5: Для production

В production миграции применяются автоматически при деплое через `start.sh`:

```bash
# start.sh автоматически выполнит:
alembic upgrade head
```

Или вручную через Railway CLI:

```bash
railway run alembic upgrade head
```

---

## 📝 Создание новых миграций

### После изменения моделей

1. Измените модели в `backend/models_db.py`

2. Создайте миграцию:
```bash
alembic revision --autogenerate -m "Описание изменений"
```

3. Проверьте созданную миграцию в `backend/alembic/versions/`

4. Примените миграцию:
```bash
alembic upgrade head
```

### Ручное создание миграции

Если автогенерация не подходит:

```bash
alembic revision -m "Описание изменений"
```

Затем отредактируйте созданный файл в `backend/alembic/versions/`.

---

## 🔍 Управление миграциями

### Просмотр статуса

```bash
# Текущая версия
alembic current

# История миграций
alembic history

# История с подробностями
alembic history --verbose
```

### Откат миграций

```bash
# Откатить последнюю миграцию
alembic downgrade -1

# Откатить до конкретной версии
alembic downgrade <revision>

# Откатить все миграции (осторожно!)
alembic downgrade base
```

---

## ⚠️ Важные замечания

1. **Не используйте `init_db()` в production** - только миграции
2. **Всегда тестируйте миграции** на тестовой БД перед production
3. **Создавайте бэкапы** перед применением миграций в production
4. **Не редактируйте примененные миграции** - создавайте новые
5. **Проверяйте автогенерированные миграции** перед применением

---

## 🔧 Troubleshooting

### Ошибка: "Target database is not up to date"

```bash
# Проверьте текущую версию
alembic current

# Примените все миграции
alembic upgrade head
```

### Ошибка: "Can't locate revision identified by..."

```bash
# Проверьте историю миграций
alembic history

# Если нужно, откатите до базовой версии
alembic downgrade base

# Затем примените все миграции заново
alembic upgrade head
```

### Миграция не видит изменения в моделях

1. Убедитесь, что модели импортированы в `alembic/env.py`:
```python
from models_db import UserDB, ProjectDB, CommentDB, DonationDB, LikeDB, SessionDB
```

2. Проверьте, что `target_metadata = Base.metadata` настроен правильно

---

## 📚 Дополнительные ресурсы

- [Alembic Documentation](https://alembic.sqlalchemy.org/)
- [DATABASE.md](./DATABASE.md) - настройка базы данных



