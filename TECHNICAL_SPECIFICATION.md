# ТЕХНИЧЕСКОЕ ЗАДАНИЕ
## Платформа краудфандинга JamikiFund

---

## 1. ОБЩЕЕ ОПИСАНИЕ

**Название проекта:** JamikiFund  
**Тип:** Платформа для краудфандинга  
**Архитектура:** Backend (FastAPI) + Mobile App (Flutter)  
**База данных:** PostgreSQL (production), SQLite (development)  
**Кэширование:** Redis  
**Deployment:** Docker, Railway.app

---

## 2. ТЕХНИЧЕСКИЙ СТЕК

### Backend (FastAPI)
- **Framework:** FastAPI 0.95.2
- **Python:** 3.11
- **ORM:** SQLAlchemy 2.0.20
- **Миграции:** Alembic 1.11.1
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
- **Уведомления:** Firebase Cloud Messaging, flutter_local_notifications
- **Биометрия:** local_auth 2.1.7
- **Переменные окружения:** flutter_dotenv 5.1.0

---

## 3. АРХИТЕКТУРА БАЗЫ ДАННЫХ

### Модели данных

#### 3.1. Users (Пользователи)
- `id`: String (UUID, PK)
- `email`: String (unique, indexed)
- `name`: String
- `password_hash`: String (nullable)
- `avatar_url`: String (nullable)
- `bio`: Text (nullable)
- `phone`: String (nullable)
- `is_admin`: Boolean (default: false)
- `is_superuser`: Boolean (default: false)
- `is_deleted`: Boolean (default: false)
- `deleted_at`: DateTime (nullable)
- `created_at`: DateTime
- `updated_at`: DateTime

#### 3.2. Projects (Проекты)
- `id`: String (UUID, PK)
- `title`: String (indexed)
- `description`: Text
- `goal`: Float
- `current`: Float (default: 0.0)
- `category`: String (default: "general", indexed)
- `video_url`: String (nullable)
- `image_urls`: JSON (array of strings)
- `creator_id`: String (FK -> users.id, indexed)
- `creator_name`: String (nullable)
- `creator_avatar`: String (nullable)
- `is_published`: Boolean (default: false, indexed)
- `moderation_status`: String (default: "pending", indexed) // pending, approved, rejected
- `moderation_notes`: Text (nullable)
- `likes_count`: Integer (default: 0)
- `comments_count`: Integer (default: 0)
- `supporters_count`: Integer (default: 0)
- `deadline`: DateTime (nullable, indexed) // Дата окончания сбора средств
- `created_at`: DateTime (indexed)
- `updated_at`: DateTime

#### 3.3. Comments (Комментарии)
- `id`: String (UUID, PK)
- `project_id`: String (FK -> projects.id, indexed)
- `user_id`: String (FK -> users.id, indexed)
- `user_name`: String
- `content`: Text
- `is_deleted`: Boolean (default: false)
- `deleted_at`: DateTime (nullable)
- `created_at`: DateTime (indexed)

#### 3.4. Donations (Донаты)
- `id`: String (UUID, PK)
- `project_id`: String (FK -> projects.id, indexed)
- `user_id`: String (FK -> users.id, indexed)
- `amount`: Float
- `status`: String (default: "succeeded", indexed) // succeeded, failed, pending
- `created_at`: DateTime (indexed)
- `processed_at`: DateTime (nullable)

#### 3.5. Likes (Лайки)
- `project_id`: String (FK -> projects.id, PK)
- `user_id`: String (FK -> users.id, PK)
- `created_at`: DateTime

#### 3.6. Sessions (Сессии)
- `token`: String (PK, indexed)
- `user_id`: String (FK -> users.id, indexed)
- `device_id`: String (nullable)
- `device_info`: JSON (nullable)
- `expires_at`: DateTime (indexed)
- `created_at`: DateTime
- `last_activity`: DateTime

---

## 4. API ENDPOINTS (Backend)

### 4.1. Проекты (Projects)
- `GET /api/v1/projects` - Получить список опубликованных проектов (с кэшированием)
- `GET /api/v1/projects/{project_id}` - Получить проект по ID (с кэшированием)
- `POST /api/v1/projects` - Создать новый проект (инвалидирует кэш)
- `GET /api/v1/projects/mine?token={token}` - Получить проекты пользователя (по токену)

### 4.2. Аутентификация (Auth)
- `POST /api/v1/auth/register` - Регистрация нового пользователя
- `POST /api/v1/auth/login` - Вход пользователя (возвращает JWT токен)
- `GET /api/v1/auth/session?token={token}` - Проверка сессии
- `POST /api/v1/auth/logout` - Выход (удаление сессии)

### 4.3. Пользователи (Users)
- `GET /api/v1/users/profile?token={token}` - Получить профиль по токену
- `GET /api/v1/users` - Получить список всех пользователей

### 4.4. Комментарии (Comments)
- `GET /api/v1/comments/{project_id}` - Получить комментарии проекта
- `POST /api/v1/comments` - Добавить комментарий к проекту

### 4.5. Лайки (Likes)
- `POST /api/v1/projects/{project_id}/like?user_id={user_id}` - Лайкнуть проект
- `DELETE /api/v1/projects/{project_id}/like?user_id={user_id}` - Убрать лайк

### 4.6. Донаты (Donations/Support)
- `POST /api/v1/projects/{project_id}/support` - Поддержать проект (сделать донат)
  - Body: `{ "user_id": string, "amount": float }`

### 4.7. Загрузка файлов (Uploads)
- `POST /api/v1/upload/image` - Загрузить изображение
- `POST /api/v1/upload/video` - Загрузить видео

### 4.8. WebSocket
- `WS /ws/updates` - WebSocket для real-time обновлений (новые проекты, комментарии, донаты)

### 4.9. Админ-панель
- `GET /admin` - HTML админ-панель с статистикой
- `PUT /api/v1/admin/projects/{project_id}/moderate` - Модерировать проект (одобрить/отклонить)
- `PUT /api/v1/admin/projects/{project_id}/publish` - Опубликовать/снять с публикации проект
- `DELETE /api/v1/admin/projects/{project_id}` - Удалить проект через админ-панель

### 4.10. Системные
- `GET /` - Root endpoint (health check)
- `GET /health` - Детальный health check (БД, Redis)

---

## 5. ФУНКЦИОНАЛЬНЫЕ ТРЕБОВАНИЯ

### 5.1. Пользователи
- ✅ Регистрация с email и паролем
- ✅ Вход в систему (JWT токены)
- ✅ Профиль пользователя (имя, email, аватар, bio, телефон)
- ✅ Сессии пользователя (multi-device support)
- ✅ Soft delete пользователей

### 5.2. Проекты
- ✅ Создание проектов (название, описание, цель, категория, deadline)
- ✅ Загрузка изображений и видео для проектов
- ✅ Модерация проектов (pending → approved/rejected)
- ✅ Публикация проектов (только одобренные)
- ✅ Просмотр проектов пользователя
- ✅ Статистика проекта (лайки, комментарии, донаты, собранная сумма)
- ✅ Дата окончания сбора средств (deadline)

### 5.3. Комментарии
- ✅ Добавление комментариев к проектам
- ✅ Просмотр комментариев проекта
- ✅ Soft delete комментариев

### 5.4. Лайки
- ✅ Лайк/анлайк проектов
- ✅ Подсчет лайков

### 5.5. Донаты
- ✅ Поддержка проекта (донат)
- ✅ Обновление суммы собранных средств
- ✅ Подсчет количества поддержавших

### 5.6. Кэширование (Redis)
- ✅ Кэширование списка проектов (TTL: 5 минут)
- ✅ Кэширование отдельных проектов (TTL: 10 минут)
- ✅ Инвалидация кэша при создании/обновлении проектов

### 5.7. Админ-панель
- ✅ Статистика (проекты, пользователи, донаты)
- ✅ Список проектов с модерацией
- ✅ Модерация проектов (одобрение/отклонение)
- ✅ Просмотр деталей проекта
- ✅ Удаление проектов
- ✅ Мониторинг системы

### 5.8. WebSocket
- ✅ Real-time обновления (новые проекты, комментарии, донаты)
- ✅ Broadcast сообщений всем подключенным клиентам

---

## 6. БЕЗОПАСНОСТЬ

- ✅ JWT токены для аутентификации (expiration time)
- ✅ Хеширование паролей (bcrypt)
- ✅ CORS настройки
- ✅ Валидация данных (Pydantic)
- ✅ Валидация файлов (тип, размер, MIME type)
- ✅ Защита админ-эндпоинтов
- ✅ Sanitization пользовательского контента
- ✅ Rate limiting (настраиваемый)
- ✅ Security headers

---

## 7. MOBILE APP (Flutter)

### 7.1. Экраны
- Welcome Screen
- Авторизация (Login, Register)
- Feed Screen (список проектов)
- Project Detail Screen
- Create Project Screen
- Profile Screen
- Edit Profile Screen
- Comments Screen
- Notifications Screen
- Search Screen
- Favorites Screen
- Admin Dashboard (для администраторов)
- Settings (язык, уведомления, безопасность)

### 7.2. Функционал
- Авторизация через JWT
- Просмотр проектов с видео/изображениями
- Создание проектов
- Комментирование
- Лайки
- Донаты
- Профиль пользователя
- Поиск проектов
- Избранное
- Уведомления (Firebase)
- Интернационализация (RU, EN, UZ)
- Темная/светлая тема
- Офлайн режим (локальная БД)

---

## 8. DEPLOYMENT

### 8.1. Docker
- Dockerfile для backend
- docker-compose.yml (опционально)

### 8.2. Railway.app
- railway.toml конфигурация
- Автоматический деплой из Git
- Переменные окружения
- Health checks

### 8.3. Миграции
- Alembic для управления схемой БД
- Поддержка PostgreSQL и SQLite
- Автоматическое применение миграций при старте (опционально)

---

## 9. ПЕРЕМЕННЫЕ ОКРУЖЕНИЯ

### Backend
```
DATABASE_URL=sqlite:///./jamikifund.db  # или postgresql://...
REDIS_URL=redis://localhost:6379/0
JWT_SECRET_KEY=your-secret-key
JWT_ALGORITHM=HS256
JWT_EXPIRATION_HOURS=24
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:8000
ENVIRONMENT=development
DEBUG=false
USE_MIGRATIONS=false
```

### Flutter
```
API_BASE_URL=http://localhost:8000
WS_BASE_URL=ws://localhost:8000
```

---

## 10. СТРУКТУРА ПРОЕКТА

```
JAMIKIFUND/
├── backend/                 # FastAPI backend
│   ├── alembic/            # Миграции
│   ├── templates/          # HTML шаблоны (админ-панель)
│   ├── uploads/            # Загруженные файлы
│   ├── main.py             # Основной файл приложения
│   ├── config.py           # Конфигурация
│   ├── database.py         # Настройка БД
│   ├── models_db.py        # SQLAlchemy модели
│   ├── db_service.py       # Сервис работы с БД
│   ├── cache_service.py    # Redis сервис
│   ├── utils.py            # Утилиты
│   ├── requirements.txt    # Python зависимости
│   ├── alembic.ini         # Конфигурация Alembic
│   └── start.sh            # Скрипт запуска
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
├── Dockerfile              # Docker образ
├── railway.toml            # Railway конфигурация
├── docker-compose.yml      # Docker Compose
└── README.md               # Документация
```

---

## 11. ОСОБЕННОСТИ РЕАЛИЗАЦИИ

- Кэширование через Redis для производительности
- WebSocket для real-time обновлений
- Модерация проектов перед публикацией
- Поддержка SQLite для разработки, PostgreSQL для production
- Миграции Alembic для управления схемой БД
- Админ-панель на Jinja2 шаблонах
- Health check endpoints
- Логирование
- Обработка ошибок
- Валидация данных на всех уровнях

---

## 12. ДОПОЛНИТЕЛЬНЫЕ ТРЕБОВАНИЯ

- Код должен быть чистым и документированным
- Все ошибки должны обрабатываться корректно
- API должен возвращать понятные сообщения об ошибках
- Логирование важных событий
- Поддержка офлайн режима в мобильном приложении
- Красивый и современный UI/UX
- Адаптивный дизайн для разных размеров экранов



