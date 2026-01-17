# ТЕХНИЧЕСКОЕ ЗАДАНИЕ (ПОЛНОЕ, С КОММЕНТАРИЯМИ)
## Платформа краудфандинга JamikiFund (Backend FastAPI + Mobile Flutter)

---

## 0. Термины, определения, допущения (с комментариями)

- **Платформа**: JamikiFund — сервис, где пользователи создают проекты и собирают поддержку (донаты).
- **Проект**: карточка сбора средств с описанием, медиа, целью, дедлайном и статистикой.
- **Донат**: запись поддержки проекта на сумму \(amount\).
  - Комментарий: реальная платежная интеграция в текущей версии может отсутствовать — донат фиксируется как факт операции API.
- **Модерация**: процесс проверки проектов перед публикацией.
- **Сессия**: серверная запись о токене/устройстве с истечением срока.
- **JWT**: токен авторизации/идентификации пользователя.
- **MVP**: минимально жизнеспособная версия.

Комментарий (важно): ранее в документах упоминались Firebase уведомления, но в текущем Flutter проекте зависимости уведомлений могут быть отключены. В этом ТЗ уведомления считаются **опциональными**.

---

## 1. Общее описание

- **Название проекта**: JamikiFund
- **Тип**: платформа краудфандинга
- **Архитектура**: Backend (FastAPI) + Mobile App (Flutter)
- **База данных**: PostgreSQL (production), SQLite (development)
- **Кэширование**: Redis
- **Deployment**: Docker, Railway.app

---

## 2. Цели проекта

- Запустить рабочую платформу: backend API + мобильное приложение.
- Обеспечить базовую безопасность: JWT, bcrypt, CORS, rate limiting, валидация ввода.
- Обеспечить производительность: кэширование проектов (Redis), минимизация тяжелых запросов.
- Админ-инструменты: модерация/публикация/удаление проектов.

---

## 3. Технический стек

### 3.1 Backend
- FastAPI 0.95.2 (Python 3.11)
- SQLAlchemy 2.0.20
- Alembic 1.11.1 (миграции)
- Redis 5.0.1 (кэш)
- PyJWT 2.8.0 (JWT)
- bcrypt 4.1.2 (хеширование паролей)
- Uvicorn 0.23.2
- websockets 11.0.3
- Jinja2 3.1.2 (админ HTML)
- slowapi 0.1.9 (rate limiting)
- bleach 6.1.0 (sanitization)
- sentry-sdk[fastapi] (опционально, мониторинг ошибок)

### 3.2 Flutter
- Flutter SDK ^3.5.0
- Provider 6.1.1
- Dio 5.4.0
- flutter_secure_storage (безопасное хранение токена)
- sqflite 2.4.1 (локальная БД)
- flutter_dotenv 5.1.0
- flutter_localizations + intl 0.19.0
- cached_network_image, google_fonts
- video_player 2.8.2

---

## 4. Роли и права доступа

### 4.1 Роли
- **Гость (unauthorized)**: просмотр опубликованных проектов и деталей.
- **Пользователь (authorized)**: создание проекта, комментарии, лайки, донаты, профиль, “мои проекты”.
- **Администратор (admin)**: админ-панель, модерация, публикация, удаление.
- **Суперпользователь (superuser)**: расширенные права (опционально).

### 4.2 Политика доступа (RBAC)
- `/api/v1/admin/*`: только admin/superuser.
- создание проекта/комментарий/лайк/донат: только authorized.

Комментарий: для MVP допускается хранение `is_admin`/`is_superuser` в `users`.

---

## 5. Функциональные требования (модули)

### 5.1 Аутентификация и сессии
- Регистрация: email + password + name.
- Login: email + password, выдача JWT.
- Server-side сессии (multi-device): `sessions` с `expires_at`, `device_id`, `device_info`.
- Logout: удаление/инвалидация сессии.
- Проверка сессии по токену.

Комментарий: в production лучше иметь refresh tokens, но MVP может жить на одном JWT + server-side сессиях.

### 5.2 Профиль пользователя
- Получение профиля по токену.
- Редактирование: name, bio, avatar_url, phone (опционально).
- Soft delete пользователя.

### 5.3 Проекты
- Создание проекта: title, description, goal, category, deadline, image_urls, video_url.
- Модерация: pending → approved/rejected (+ moderation_notes).
- Публикация: только approved проекты могут быть is_published=true.
- Лента проектов: только published.
- Детали проекта.
- “Мои проекты” по токену.

### 5.4 Комментарии
- Получение комментариев проекта.
- Добавление комментария.
- Soft delete комментариев.
- Sanitization текста комментариев.

### 5.5 Лайки
- Like/Unlike проекта.
- Обновление likes_count.

### 5.6 Донаты
- Создание доната amount > 0.
- Статусы: succeeded/failed/pending.
- При succeeded обновлять статистику проекта:
  - `current`
  - `supporters_count` (в MVP можно трактовать как кол-во успешных донатов)

Комментарий: “уникальные поддержавшие” потребуют distinct(user_id) — можно добавить позже.

### 5.7 Загрузка файлов
- Upload image: jpeg/png/webp, лимит (по умолчанию 10MB).
- Upload video: mp4/webm, лимит (опционально больше).

Комментарий: хранение в контейнере в production нежелательно (эпhemeral FS). Лучше вынести в object storage.

### 5.8 WebSocket
- `WS /ws/updates`: real-time события (новый проект/комментарий/донат, изменения публикации).
- Формат: `{type, payload, timestamp}`.

### 5.9 Админ-панель
- `/admin` HTML (Jinja2) со статистикой.
- Модерация, публикация, удаление проектов.

---

## 6. Производительность и кэширование (Redis)

- Кэш списка проектов: TTL 5 минут.
- Кэш деталей проекта: TTL 10 минут.
- Инвалидация кэша при:
  - создании/обновлении проекта
  - модерации/публикации
  - донате (если влияет на current/статистику)

---

## 7. Безопасность

- JWT токены (expiration).
- bcrypt хеширование паролей.
- CORS: в production нельзя `ALLOWED_ORIGINS=*`.
- Валидация данных (Pydantic).
- Валидация файлов (MIME/size).
- Rate limiting (slowapi).
- Sanitization пользовательского контента (bleach).
- Security headers (middleware).

---

## 8. База данных (PostgreSQL) — модели и индексы

### 8.1 Users
- `id` (UUID, PK)
- `email` (unique, indexed)
- `name`
- `password_hash` (nullable)
- `avatar_url` (nullable)
- `bio` (nullable)
- `phone` (nullable)
- `is_admin` (default false)
- `is_superuser` (default false)
- `is_deleted` (default false)
- `deleted_at` (nullable)
- `created_at`, `updated_at`

Индексы:
- unique(email)
- index(created_at)

Комментарий: `password_hash` nullable полезно для соц-логинов.

### 8.2 Projects
- `id` (UUID, PK)
- `title` (indexed)
- `description` (text)
- `goal` (float)
- `current` (float default 0)
- `category` (default "general", indexed)
- `video_url` (nullable)
- `image_urls` (JSON array)
- `creator_id` (FK users.id, indexed)
- `creator_name` (nullable, денормализация)
- `creator_avatar` (nullable, денормализация)
- `is_published` (default false, indexed)
- `moderation_status` (pending/approved/rejected, indexed)
- `moderation_notes` (nullable)
- `likes_count` (int default 0)
- `comments_count` (int default 0)
- `supporters_count` (int default 0)
- `deadline` (nullable, indexed)
- `created_at` (indexed), `updated_at`

Рекомендуемые индексы:
- (is_published, created_at)
- (moderation_status, created_at)
- (category, created_at)

Комментарий: денормализация creator_* ускоряет ленту, но требует синхронизации при изменении профиля.

### 8.3 Comments
- `id` (UUID, PK)
- `project_id` (FK projects.id, indexed)
- `user_id` (FK users.id, indexed)
- `user_name`
- `content` (text)
- `is_deleted` (bool default false)
- `deleted_at` (nullable)
- `created_at` (indexed)

Индексы:
- (project_id, created_at)

### 8.4 Donations
- `id` (UUID, PK)
- `project_id` (FK projects.id, indexed)
- `user_id` (FK users.id, indexed)
- `amount` (float)
- `status` (succeeded/failed/pending, indexed)
- `created_at` (indexed)
- `processed_at` (nullable)

Индексы:
- (project_id, status, created_at)

### 8.5 Likes
- `project_id` (FK projects.id, PK)
- `user_id` (FK users.id, PK)
- `created_at`

Индексы:
- (project_id)
- (user_id)

### 8.6 Sessions
- `token` (PK, indexed)
- `user_id` (FK users.id, indexed)
- `device_id` (nullable)
- `device_info` (JSON nullable)
- `expires_at` (indexed)
- `created_at`
- `last_activity`

Индексы:
- (user_id, expires_at)

---

## 9. API Endpoints (Backend)

Base: `/api/v1`

### 9.1 Projects
- `GET /projects` — список опубликованных (Redis cache, TTL 5m)
- `GET /projects/{project_id}` — проект по ID (Redis cache, TTL 10m)
- `POST /projects` — создать проект (invalidate cache)
- `GET /projects/mine?token={token}` — проекты пользователя (по токену)

Комментарий: на практике лучше использовать Bearer token в заголовке, а не query param.

### 9.2 Auth
- `POST /auth/register`
- `POST /auth/login`
- `GET /auth/session?token={token}`
- `POST /auth/logout`

### 9.3 Users
- `GET /users/profile?token={token}`
- `GET /users` (желательно admin-only)

### 9.4 Comments
- `GET /comments/{project_id}`
- `POST /comments`

### 9.5 Likes
- `POST /projects/{project_id}/like?user_id={user_id}`
- `DELETE /projects/{project_id}/like?user_id={user_id}`

Комментарий: лучше не передавать `user_id`, а брать пользователя из токена.

### 9.6 Donations
- `POST /projects/{project_id}/support`
  - body: `{ "user_id": string, "amount": float }`

### 9.7 Uploads
- `POST /upload/image`
- `POST /upload/video`

### 9.8 WebSocket
- `WS /ws/updates`

### 9.9 Admin
- `GET /admin`
- `PUT /admin/projects/{project_id}/moderate`
- `PUT /admin/projects/{project_id}/publish`
- `DELETE /admin/projects/{project_id}`

### 9.10 System
- `GET /`
- `GET /health`

---

## 10. Переменные окружения

### 10.1 Backend
```
DATABASE_URL=sqlite:///./jamikifund.db  # или postgresql://...
REDIS_URL=redis://localhost:6379/0
JWT_SECRET_KEY=your-secret-key-change-in-production
JWT_ALGORITHM=HS256
JWT_EXPIRATION_HOURS=24
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:8000
ENVIRONMENT=development
DEBUG=false
USE_MIGRATIONS=false
```

### 10.2 Flutter
```
API_BASE_URL=http://localhost:8000
WS_BASE_URL=ws://localhost:8000
```

---

## 11. Mobile App (Flutter) — экраны и функционал

### 11.1 Экраны (минимум)
- Welcome
- Login / Register
- Feed (список проектов)
- Project Detail
- Create Project
- Comments
- Donation
- Favorites
- Search
- Profile / Edit Profile
- Settings
- Admin Dashboard (если admin)

### 11.2 Функционал
- JWT auth + безопасное хранение токена.
- CRUD в рамках API: проекты/комментарии/лайки/донаты.
- WS подписка на `/ws/updates` (минимально).
- Локализация RU/EN/UZ.
- Офлайн (минимум: кэширование части данных локально).

---

## 12. Deployment

### 12.1 Docker
- Dockerfile для backend
- entrypoint, который применяет миграции при `USE_MIGRATIONS=true`

### 12.2 Railway
- Автодеплой из Git
- Переменные окружения
- Health checks

---

## 13. Приемка (Acceptance Criteria)

Backend:
- Регистрация/логин работают.
- Проекты создаются, модерация и публикация работают.
- Лента возвращает только published.
- Комментарии/лайки/донаты работают и обновляют статистику.
- Upload работает с ограничениями.
- `/health` проверяет DB и Redis.

Flutter:
- Авторизация работает.
- Лента/детали проекта работают.
- Создание проекта/комментарии/лайки/донаты работают.
- Production `.env` корректно переключает на production URL.