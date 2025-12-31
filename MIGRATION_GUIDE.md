# Руководство по миграции на PostgreSQL и SQLite

## Обзор изменений

Проект теперь использует:
- **Бэкенд**: PostgreSQL (или SQLite для разработки)
- **Мобильное приложение**: SQLite для локального кэша

## Бэкенд (FastAPI)

### 1. Установка зависимостей

```bash
cd backend
pip install -r requirements.txt
```

### 2. Настройка базы данных

#### Вариант A: PostgreSQL (рекомендуется для production)

1. Установите PostgreSQL:
   - Windows: https://www.postgresql.org/download/windows/
   - macOS: `brew install postgresql`
   - Linux: `sudo apt-get install postgresql`

2. Создайте базу данных:
```sql
CREATE DATABASE jamikifund;
CREATE USER jamikiuser WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE jamikifund TO jamikiuser;
```

3. Создайте файл `.env` в папке `backend/`:
```env
DATABASE_URL=postgresql://jamikiuser:your_password@localhost:5432/jamikifund
```

#### Вариант B: SQLite (для разработки)

По умолчанию используется SQLite. Просто запустите приложение - база данных создастся автоматически в файле `jamikifund.db`.

### 3. Инициализация базы данных

База данных инициализируется автоматически при запуске приложения. Таблицы создаются автоматически.

### 4. Запуск

```bash
cd backend
uvicorn main:app --reload
```

## Мобильное приложение (Flutter)

### 1. Установка зависимостей

```bash
cd jamiki_fund
flutter pub get
```

### 2. Использование

SQLite уже интегрирован в `StorageService`. Данные автоматически сохраняются в SQLite при использовании стандартных методов:

```dart
// Сохранение пользователя (автоматически в SQLite)
await StorageService.saveUser(user);

// Получение пользователя (из SQLite)
final user = await StorageService.getCurrentUser();
```

### 3. Миграция существующих данных

При первом запуске приложения данные из SharedPreferences автоматически мигрируют в SQLite.

## Структура базы данных

### Бэкенд (PostgreSQL/SQLite)

- `users` - пользователи
- `projects` - проекты
- `comments` - комментарии
- `donations` - донаты
- `likes` - лайки
- `sessions` - сессии пользователей

### Мобильное приложение (SQLite)

- `users` - пользователи
- `projects` - проекты (кэш)
- `comments` - комментарии (кэш)
- `donations` - донаты (кэш)
- `likes` - лайки (кэш)

## Обратная совместимость

Код поддерживает обратную совместимость:
- Если БД не настроена, используется in-memory хранилище
- Если SQLite недоступен, используется SharedPreferences

## Миграция данных

### Из in-memory в PostgreSQL

Данные из in-memory хранилища не мигрируются автоматически. При первом запуске с PostgreSQL база будет пустой.

### Из SharedPreferences в SQLite

Данные автоматически мигрируют при первом обращении к `StorageService`.

## Проверка работы

### Бэкенд

1. Запустите приложение
2. Проверьте логи: должно быть `✅ База данных инициализирована`
3. Откройте `/admin` - админ-панель должна работать

### Мобильное приложение

1. Запустите приложение
2. Войдите в аккаунт
3. Данные должны сохраняться в SQLite автоматически

## Troubleshooting

### Ошибка подключения к PostgreSQL

- Проверьте, что PostgreSQL запущен
- Проверьте правильность `DATABASE_URL` в `.env`
- Проверьте права доступа пользователя

### Ошибка SQLite в мобильном приложении

- Убедитесь, что `sqflite` добавлен в `pubspec.yaml`
- Выполните `flutter pub get`
- Перезапустите приложение

## Дальнейшие шаги

1. Настройте резервное копирование PostgreSQL
2. Настройте индексы для оптимизации запросов
3. Рассмотрите использование Redis для кэширования

