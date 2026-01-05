# ПРОМПТ ДЛЯ РЕГЕНЕРАЦИИ ПРОЕКТА JAMIKIFUND

Создай полнофункциональную платформу краудфандинга "JamikiFund" с нуля.

## ТЕХНИЧЕСКИЙ СТЕК:

**Backend:**
- FastAPI 0.95.2 (Python 3.11)
- SQLAlchemy 2.0.20 + Alembic 1.11.1 для миграций
- PostgreSQL (production) / SQLite (development)
- Redis 5.0.1 для кэширования
- JWT аутентификация (PyJWT 2.8.0)
- bcrypt для хеширования паролей
- WebSocket для real-time обновлений
- Uvicorn веб-сервер

**Frontend:**
- Flutter SDK ^3.5.0
- Provider для state management
- Dio для HTTP запросов
- SharedPreferences + SQLite для локального хранилища
- Firebase Cloud Messaging для уведомлений
- Интернационализация (RU, EN, UZ)

## БАЗА ДАННЫХ:

Создай следующие модели (SQLAlchemy):

1. **UserDB** - пользователи
   - id (UUID, PK), email (unique), name, password_hash, avatar_url, bio, phone
   - is_admin, is_superuser, is_deleted, deleted_at
   - created_at, updated_at

2. **ProjectDB** - проекты
   - id (UUID, PK), title, description, goal, current, category
   - video_url, image_urls (JSON array)
   - creator_id (FK), creator_name, creator_avatar
   - is_published, moderation_status (pending/approved/rejected), moderation_notes
   - likes_count, comments_count, supporters_count
   - created_at, updated_at

3. **CommentDB** - комментарии
   - id (UUID, PK), project_id (FK), user_id (FK), user_name, content
   - is_deleted, deleted_at, created_at

4. **DonationDB** - донаты
   - id (UUID, PK), project_id (FK), user_id (FK), amount, status
   - created_at, processed_at

5. **LikeDB** - лайки (composite PK: project_id, user_id)
   - project_id (FK, PK), user_id (FK, PK), created_at

6. **SessionDB** - сессии пользователей
   - token (PK), user_id (FK), device_id, device_info (JSON)
   - expires_at, created_at, last_activity

Добавь индексы для оптимизации запросов.

## API ENDPOINTS (FastAPI):

1. **Проекты:**
   - GET /api/v1/projects - список опубликованных (с Redis кэшем, TTL 5 мин)
   - GET /api/v1/projects/{project_id} - проект по ID (кэш 10 мин)
   - POST /api/v1/projects - создать проект (инвалидирует кэш)
   - GET /api/v1/projects/mine?user_id={id} - проекты пользователя

2. **Аутентификация:**
   - POST /api/v1/auth/register - регистрация
   - POST /api/v1/auth/login - вход (возвращает JWT)
   - GET /api/v1/auth/session?token={token} - проверка сессии
   - POST /api/v1/auth/logout - выход

3. **Пользователи:**
   - GET /api/v1/users/profile?token={token} - профиль
   - GET /api/v1/users - список пользователей

4. **Комментарии:**
   - GET /api/v1/comments/{project_id} - комментарии проекта
   - POST /api/v1/comments - добавить комментарий

5. **Лайки:**
   - POST /api/v1/projects/{project_id}/like?user_id={id} - лайк
   - DELETE /api/v1/projects/{project_id}/like?user_id={id} - убрать лайк

6. **Донаты:**
   - POST /api/v1/projects/{project_id}/support - донат (body: {user_id, amount})

7. **Загрузка файлов:**
   - POST /api/v1/upload/image - загрузить изображение
   - POST /api/v1/upload/video - загрузить видео

8. **WebSocket:**
   - WS /ws/updates - real-time обновления

9. **Админ-панель:**
   - GET /admin - HTML админ-панель (Jinja2 шаблон)
   - DELETE /api/v1/admin/projects/{project_id} - удалить проект

10. **Системные:**
    - GET / - root endpoint
    - GET /health - health check (БД, Redis)

## ФУНКЦИОНАЛЬНОСТЬ:

1. **Кэширование Redis:**
   - CacheService класс (singleton)
   - Кэш проектов с TTL
   - Инвалидация при создании/обновлении

2. **Аутентификация:**
   - JWT токены с expiration
   - Хеширование паролей (bcrypt)
   - Сессии пользователей

3. **Модерация проектов:**
   - Статусы: pending → approved/rejected
   - Только approved проекты публикуются

4. **DatabaseService:**
   - Абстракция для работы с БД
   - Методы для всех CRUD операций
   - Автоматическое обновление статистики проектов

5. **Миграции Alembic:**
   - Поддержка PostgreSQL и SQLite
   - Автоматическое применение при USE_MIGRATIONS=true

6. **Админ-панель:**
   - Статистика (проекты, пользователи, донаты)
   - Список проектов
   - Удаление проектов

## FLUTTER APP:

Создай Flutter приложение со следующими экранами:
- Welcome, Login, Register
- Feed (список проектов), Project Detail
- Create Project, Profile, Edit Profile
- Comments, Notifications, Search, Favorites
- Admin Dashboard, Settings

Структура:
- lib/services/ - API сервисы (Dio), WebSocket, локальная БД
- lib/providers/ - Provider для state management
- lib/screens/ - все экраны
- lib/models/ - модели данных
- lib/widgets/ - переиспользуемые виджеты
- lib/theme/ - тема приложения
- lib/config/env.dart - переменные окружения (.env)

Функционал:
- Интернационализация (RU, EN, UZ)
- Офлайн режим (локальная БД)
- Firebase уведомления
- Красивый современный UI

## DEPLOYMENT:

1. Dockerfile для backend (Python 3.11)
2. railway.toml для Railway.app
3. start.sh скрипт запуска
4. requirements.txt со всеми зависимостями
5. .env.example с переменными окружения

## СТРУКТУРА ПРОЕКТА:

```
JAMIKIFUND/
├── backend/
│   ├── alembic/
│   ├── templates/
│   ├── uploads/
│   ├── main.py
│   ├── config.py
│   ├── database.py
│   ├── models_db.py
│   ├── db_service.py
│   ├── cache_service.py
│   ├── utils.py
│   ├── requirements.txt
│   ├── alembic.ini
│   └── start.sh
├── jamiki_fund/
│   ├── lib/
│   ├── assets/
│   └── pubspec.yaml
├── Dockerfile
├── railway.toml
└── README.md
```

## ТРЕБОВАНИЯ К КОДУ:

- Чистый, документированный код
- Обработка ошибок
- Валидация данных (Pydantic)
- Безопасность (JWT, bcrypt, CORS)
- Логирование
- Health checks
- Кэширование для производительности
- WebSocket для real-time

Начни создавать проект с нуля, следуя этой спецификации. Сначала создай структуру директорий, затем backend (FastAPI), затем Flutter приложение. Убедись, что все работает локально перед деплоем.






