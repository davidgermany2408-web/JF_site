## ПРОМПТ ДЛЯ ПОЛНОЙ РЕГЕНЕРАЦИИ ПРОЕКТА JAMIKIFUND (FASTAPI + FLUTTER)

Ты — senior full-stack инженер. Сгенерируй полностью рабочий проект JamikiFund по ТЗ ниже. Делай код production-ready, но без излишней сложности. Соблюдай структуру директорий, версии зависимостей и контракт API.

---

## 1) ЦЕЛЬ

Создать полнофункциональную платформу краудфандинга:
- Backend: FastAPI (REST + WebSocket)
- Mobile: Flutter (Android/iOS)
- DB: PostgreSQL (prod) / SQLite (dev)
- Redis: кэширование проектов
- Deployment: Docker + Railway

---

## 2) ТЕХНИЧЕСКИЙ СТЕК (фиксированный)

### Backend
- Python 3.11
- FastAPI 0.95.2
- SQLAlchemy 2.0.x + Alembic 1.11.x
- PostgreSQL (production), SQLite (development)
- Redis 5.x
- PyJWT 2.8.x
- bcrypt 4.1.x
- Uvicorn 0.23.x
- websockets 11.x
- Jinja2 3.1.x
- slowapi (rate limiting)
- bleach (sanitization)
- sentry-sdk[fastapi] (опционально)

### Flutter
- Flutter SDK ^3.5.0
- Provider
- Dio
- flutter_secure_storage
- sqflite
- flutter_dotenv
- intl + flutter_localizations
- cached_network_image, google_fonts
- video_player
- (Опционально) Firebase уведомления — можно оставить заглушкой

---

## 3) СТРУКТУРА ПРОЕКТА (обязательная)

Сгенерируй структуру:

JAMIKIFUND/
- backend/
  - main.py
  - config.py
  - database.py
  - models_db.py
  - schemas.py
  - db_service.py
  - cache_service.py
  - middleware.py
  - utils.py
  - templates/admin.html
  - uploads/images/
  - uploads/videos/
  - alembic/ + versions/
  - requirements.txt
  - alembic.ini
  - Dockerfile
  - entrypoint.sh
  - start.sh
  - railway.toml (если используется в backend)
- jamiki_fund/
  - lib/ (services, providers, screens, models, config/env.dart)
  - assets/
  - pubspec.yaml
  - README.md
- docker-compose.yml (для локальной разработки)
- README.md
- DEPLOYMENT.md
- PRODUCTION_CHECKLIST.md
- TECHNICAL_SPECIFICATION.md
- DOCS_INDEX.md

---

## 4) ФУНКЦИОНАЛ (обязательный минимум)

### Backend API (base /api/v1)

Projects:
- GET /projects (published, cached TTL 5m)
- GET /projects/{id} (cached TTL 10m)
- POST /projects (invalidate cache)
- GET /projects/mine (по token)

Auth:
- POST /auth/register
- POST /auth/login
- GET /auth/session
- POST /auth/logout

Users:
- GET /users/profile (по token)
- GET /users (желательно admin-only)

Comments:
- GET /comments/{project_id}
- POST /comments

Likes:
- POST /projects/{id}/like
- DELETE /projects/{id}/like

Donations:
- POST /projects/{id}/support

Uploads:
- POST /upload/image
- POST /upload/video

WebSocket:
- WS /ws/updates (broadcast)

Admin:
- GET /admin (HTML)
- PUT /admin/projects/{id}/moderate
- PUT /admin/projects/{id}/publish
- DELETE /admin/projects/{id}

---

## 5) ТРЕБОВАНИЯ К БИЗНЕС-ЛОГИКЕ

- Проект публикуется только если moderation_status=approved.
- Кэш инвалидируется при изменениях проектов/донатов/публикации.
- Комментарии и описание проходят sanitization.
- Пароли хешируются bcrypt.
- JWT_SECRET_KEY обязателен в production (>=32), ALLOWED_ORIGINS не может быть "*".

---

## 6) ПЕРЕМЕННЫЕ ОКРУЖЕНИЯ

Backend:
- DATABASE_URL
- REDIS_URL
- JWT_SECRET_KEY
- JWT_ALGORITHM=HS256
- JWT_EXPIRATION_HOURS
- ALLOWED_ORIGINS
- ENVIRONMENT=development|production
- DEBUG=false|true
- USE_MIGRATIONS=true|false

Flutter (.env):
- API_BASE_URL
- WS_BASE_URL

---

## 7) КАЧЕСТВО КОДА (обязательно)

- Чистая структура по файлам (services/schemas/models/utils).
- Pydantic валидация.
- Глобальная обработка ошибок.
- Rate limiting на auth/upload/projects.
- Health-check /health проверяет DB+Redis.
- Понятные логи (уровни, сообщения).

---

## 8) DOCKER И RAILWAY (обязательно)

- Dockerfile для backend.
- entrypoint.sh применяет alembic migrations при USE_MIGRATIONS=true.
- Railway deploy совместим (startCommand через entrypoint).
- Документация: DEPLOYMENT.md + PRODUCTION_CHECKLIST.md.

---

## 9) FLUTTER (обязательно)

- Экран авторизации + хранение токена (flutter_secure_storage).
- Feed проектов + Project detail.
- Создание проекта.
- Комментарии, лайк/анлайк, донат.
- Конфиг через flutter_dotenv (Env.apiBaseUrl / Env.wsBaseUrl).
- Обработка ошибок API (читаемый текст).
- Минимальная реализация WebSocket подписки и обновлений.

---

## 10) ВЫХОДНЫЕ ДАННЫЕ

Сгенерируй весь код и документацию. В конце:
- дай команды локального запуска backend+flutter
- дай команды деплоя на Railway
- перечисли переменные окружения для production
- перечисли основные endpoint’ы
