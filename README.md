# JamikiFund

Платформа краудфандинга с backend на FastAPI и mobile приложением на Flutter.

## 📋 Содержание

- [Описание](#описание)
- [Технологический стек](#технологический-стек)
- [Структура проекта](#структура-проекта)
- [Быстрый старт](#быстрый-старт)
- [Локальная разработка](#локальная-разработка)
- [API Endpoints](#api-endpoints)
- [Деплой](#деплой)
- [Документация](#документация)

---

## 📖 Описание

JamikiFund - это полнофункциональная платформа для краудфандинга, позволяющая пользователям создавать проекты, собирать средства, комментировать и поддерживать проекты других пользователей.

### Основные возможности:

- ✅ Регистрация и аутентификация пользователей
- ✅ Создание и публикация проектов
- ✅ Модерация проектов перед публикацией
- ✅ Комментирование проектов
- ✅ Лайки проектов
- ✅ Поддержка проектов (донаты)
- ✅ Real-time обновления через WebSocket
- ✅ Кэширование через Redis
- ✅ Админ-панель для управления
- ✅ Мобильное приложение на Flutter

---

## 🛠 Технологический стек

### Backend
- **Framework:** FastAPI 0.95.2
- **Python:** 3.11
- **ORM:** SQLAlchemy 2.0.20 + Alembic 1.11.1
- **База данных:** PostgreSQL (production) / SQLite (development)
- **Кэширование:** Redis 5.0.1
- **Аутентификация:** JWT (PyJWT 2.8.0)
- **Хеширование паролей:** bcrypt 4.1.2
- **Веб-сервер:** Uvicorn 0.23.2
- **WebSocket:** websockets 11.0.3
- **Загрузка файлов:** python-multipart 0.0.6, aiofiles 23.2.1
- **Шаблоны:** Jinja2 3.1.2

### Frontend (Flutter)
- **Framework:** Flutter SDK ^3.5.0
- **State Management:** Provider 6.1.1
- **HTTP Client:** Dio 5.4.0
- **Локальное хранилище:** SharedPreferences 2.2.2, SQLite (sqflite 2.4.1)
- **Интернационализация:** flutter_localizations, intl 0.19.0
- **UI:** Google Fonts 6.1.0, Cached Network Image 3.4.0
- **Видео:** chewie 1.10.0, video_player 2.8.2
- **Биометрия:** local_auth 2.1.7
- **Переменные окружения:** flutter_dotenv 5.1.0

### Deployment
- **Docker:** для контейнеризации
- **Railway.app:** для хостинга
- **PostgreSQL:** управляемая база данных
- **Redis:** управляемый кэш

---

## 📁 Структура проекта

```
JAMIKIFUND/
├── backend/                 # FastAPI backend
│   ├── alembic/            # Миграции БД
│   ├── templates/          # HTML шаблоны (админ-панель)
│   ├── uploads/             # Загруженные файлы
│   ├── main.py             # Основной файл приложения
│   ├── config.py           # Конфигурация
│   ├── database.py         # Настройка БД
│   ├── models_db.py        # SQLAlchemy модели
│   ├── db_service.py       # Сервис работы с БД
│   ├── cache_service.py    # Redis сервис
│   ├── utils.py            # Утилиты
│   ├── schemas.py          # Pydantic схемы
│   ├── requirements.txt    # Python зависимости
│   ├── alembic.ini         # Конфигурация Alembic
│   ├── Dockerfile          # Docker образ
│   ├── entrypoint.sh       # Скрипт запуска
│   └── start.sh            # Скрипт запуска (локально)
├── jamiki_fund/            # Flutter приложение
│   ├── lib/
│   │   ├── config/         # Конфигурация
│   │   ├── models/         # Модели данных
│   │   ├── services/       # Сервисы (API, БД, WebSocket)
│   │   ├── providers/      # State management (Provider)
│   │   ├── screens/        # Экраны приложения
│   │   ├── widgets/        # Переиспользуемые виджеты
│   │   ├── theme/          # Тема приложения
│   │   └── utils/          # Утилиты
│   ├── assets/             # Ресурсы
│   └── pubspec.yaml        # Flutter зависимости
├── Dockerfile              # Docker образ (корневой)
├── docker-compose.yml      # Docker Compose для локальной разработки
├── railway.toml            # Railway конфигурация
├── README.md               # Этот файл
├── DEPLOYMENT.md           # Руководство по деплою
├── TECHNICAL_SPECIFICATION.md  # Техническая спецификация
└── PRODUCTION_CHECKLIST.md     # Чеклист для production
```

---

## 🚀 Быстрый старт

### Предварительные требования

- Python 3.11+
- Flutter SDK ^3.5.0
- PostgreSQL (для production) или SQLite (для разработки)
- Redis (опционально, но рекомендуется)

### Backend

1. **Создайте виртуальное окружение:**
   ```bash
   cd backend
   python -m venv venv
   source venv/bin/activate  # Linux/Mac
   # или
   venv\Scripts\activate  # Windows
   ```

2. **Установите зависимости:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Создайте файл `.env` в директории `backend/`:**
   ```env
   DATABASE_URL=sqlite:///./jamikifund.db
   REDIS_URL=redis://localhost:6379/0
   JWT_SECRET_KEY=your-secret-key-change-in-production
   JWT_ALGORITHM=HS256
   JWT_EXPIRATION_HOURS=24
   ALLOWED_ORIGINS=http://localhost:3000,http://localhost:8000
   ENVIRONMENT=development
   DEBUG=false
   USE_MIGRATIONS=false
   ```

4. **Запустите приложение:**
   ```bash
   uvicorn main:app --reload
   ```
   
   Или используйте скрипт:
   ```bash
   ./start.sh
   ```

### Flutter App

1. **Установите Flutter SDK** (если еще не установлен)

2. **Перейдите в директорию приложения:**
   ```bash
   cd jamiki_fund
   ```

3. **Установите зависимости:**
   ```bash
   flutter pub get
   ```

4. **Создайте файл `.env` в директории `jamiki_fund/`:**
   ```env
   API_BASE_URL=http://localhost:8000
   WS_BASE_URL=ws://localhost:8000
   ```

5. **Запустите приложение:**
   ```bash
   flutter run
   ```

---

## 💻 Локальная разработка

### Использование Docker Compose

Для запуска всех сервисов локально:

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

### Миграции БД

Для применения миграций Alembic:

```bash
cd backend
alembic upgrade head
```

Для создания новой миграции:

```bash
alembic revision --autogenerate -m "описание миграции"
```

---

## 📡 API Endpoints

### Проекты
- `GET /api/v1/projects` - Список опубликованных проектов
- `GET /api/v1/projects/{project_id}` - Проект по ID
- `POST /api/v1/projects` - Создать проект
- `GET /api/v1/projects/mine?token={token}` - Проекты пользователя

### Аутентификация
- `POST /api/v1/auth/register` - Регистрация
- `POST /api/v1/auth/login` - Вход
- `GET /api/v1/auth/session?token={token}` - Проверка сессии
- `POST /api/v1/auth/logout` - Выход

### Пользователи
- `GET /api/v1/users/profile?token={token}` - Профиль
- `GET /api/v1/users` - Список пользователей

### Комментарии
- `GET /api/v1/comments/{project_id}` - Комментарии проекта
- `POST /api/v1/comments` - Добавить комментарий

### Лайки
- `POST /api/v1/projects/{project_id}/like?user_id={user_id}` - Лайкнуть
- `DELETE /api/v1/projects/{project_id}/like?user_id={user_id}` - Убрать лайк

### Донаты
- `POST /api/v1/projects/{project_id}/support` - Поддержать проект

### Загрузка файлов
- `POST /api/v1/upload/image` - Загрузить изображение
- `POST /api/v1/upload/video` - Загрузить видео

### WebSocket
- `WS /ws/updates` - Real-time обновления

### Админ-панель
- `GET /admin` - HTML админ-панель
- `PUT /api/v1/admin/projects/{project_id}/moderate` - Модерировать проект
- `PUT /api/v1/admin/projects/{project_id}/publish` - Опубликовать/снять проект
- `DELETE /api/v1/admin/projects/{project_id}` - Удалить проект

### Системные
- `GET /` - Root endpoint (health check)
- `GET /health` - Детальный health check (БД, Redis)

**Полная документация API:** См. `TECHNICAL_SPECIFICATION.md`

---

## 🚀 Деплой

### Быстрый старт для production

1. **Генерация JWT_SECRET_KEY:**
   ```bash
   python -c 'import secrets; print(secrets.token_urlsafe(32))'
   ```

2. **Создание проекта на Railway:**
   - Зайдите на [railway.app](https://railway.app)
   - Создайте новый проект
   - Подключите GitHub репозиторий

3. **Добавление сервисов:**
   - PostgreSQL (обязательно)
   - Redis (рекомендуется)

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

**Подробное руководство:** См. [`DEPLOYMENT.md`](DEPLOYMENT.md)

---

## 📚 Документация

### Основные документы:

- **[DOCS_INDEX.md](DOCS_INDEX.md)** - Индекс всей документации проекта (начните отсюда!)

- **[DEPLOYMENT.md](DEPLOYMENT.md)** - Полное руководство по деплою в production
  - Быстрый старт
  - Настройка Railway
  - Настройка Flutter приложения
  - Проверка безопасности
  - Решение проблем

- **[TECHNICAL_SPECIFICATION.md](TECHNICAL_SPECIFICATION.md)** - Техническая спецификация проекта
  - Архитектура базы данных
  - API endpoints
  - Функциональные требования
  - Особенности реализации

- **[PRODUCTION_CHECKLIST.md](PRODUCTION_CHECKLIST.md)** - Чеклист для production
  - Обязательные настройки
  - Проверка безопасности
  - Мониторинг
  - Бэкапы

- **[REGENERATION_PROMPT.md](REGENERATION_PROMPT.md)** - Промпт для регенерации проекта

### Примеры конфигурации:

- `backend/env.production.example` - Пример переменных окружения для backend
- `jamiki_fund/env.production.example` - Пример переменных окружения для Flutter

---

## 🔒 Безопасность

- JWT токены для аутентификации
- Хеширование паролей (bcrypt)
- CORS настройки
- Валидация данных (Pydantic)
- Валидация файлов (тип, размер, MIME type)
- Защита админ-эндпоинтов
- Rate limiting
- Security headers

**Подробнее:** См. `PRODUCTION_CHECKLIST.md`

---

## 🧪 Тестирование

### Локальное тестирование

```bash
# Backend
cd backend
pytest

# Flutter
cd jamiki_fund
flutter test
```

### Production тестирование

После деплоя проверьте:
- Health endpoint: `https://your-app.railway.app/health`
- API endpoints работают
- Flutter приложение подключается к API

---

## 📝 Лицензия

MIT

---

## 🤝 Поддержка

Если возникли проблемы:
1. Проверьте логи в Railway Dashboard
2. Ознакомьтесь с [`DEPLOYMENT.md`](DEPLOYMENT.md)
3. Проверьте [`PRODUCTION_CHECKLIST.md`](PRODUCTION_CHECKLIST.md)

---

**Создано с ❤️ для краудфандинга**
