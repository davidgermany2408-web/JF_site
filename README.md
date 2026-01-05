# JamikiFund

Платформа краудфандинга с backend на FastAPI и mobile приложением на Flutter.

## Структура проекта

```
JAMIKIFUND/
├── backend/                 # FastAPI backend
│   ├── alembic/            # Миграции БД
│   ├── templates/          # HTML шаблоны (админ-панель)
│   ├── uploads/            # Загруженные файлы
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
└── README.md               # Документация
```

## Технологический стек

### Backend
- FastAPI 0.95.2
- Python 3.11
- SQLAlchemy 2.0.20 + Alembic 1.11.1
- PostgreSQL / SQLite
- Redis 5.0.1
- JWT аутентификация
- WebSocket

### Frontend
- Flutter SDK ^3.5.0
- Provider для state management
- Dio для HTTP запросов
- SQLite для локального хранилища
- Firebase Cloud Messaging для уведомлений

## Установка и запуск

### Backend

1. Создайте виртуальное окружение:
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Linux/Mac
# или
venv\Scripts\activate  # Windows
```

2. Установите зависимости:
```bash
pip install -r requirements.txt
```

3. Создайте файл `.env` в директории `backend/`:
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

4. Запустите приложение:
```bash
uvicorn main:app --reload
```

Или используйте скрипт:
```bash
./start.sh
```

### Flutter App

1. Установите Flutter SDK (если еще не установлен)

2. Перейдите в директорию приложения:
```bash
cd jamiki_fund
```

3. Установите зависимости:
```bash
flutter pub get
```

4. Создайте файл `.env` в директории `jamiki_fund/`:
```env
API_BASE_URL=http://localhost:8000
WS_BASE_URL=ws://localhost:8000
```

5. Запустите приложение:
```bash
flutter run
```

## API Endpoints

### Проекты
- `GET /api/v1/projects` - Список опубликованных проектов
- `GET /api/v1/projects/{project_id}` - Проект по ID
- `POST /api/v1/projects` - Создать проект
- `GET /api/v1/projects/mine?user_id={id}` - Проекты пользователя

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
- `POST /api/v1/projects/{project_id}/like?user_id={id}` - Лайкнуть
- `DELETE /api/v1/projects/{project_id}/like?user_id={id}` - Убрать лайк

### Донаты
- `POST /api/v1/projects/{project_id}/support` - Поддержать проект

### Загрузка файлов
- `POST /api/v1/upload/image` - Загрузить изображение
- `POST /api/v1/upload/video` - Загрузить видео

### WebSocket
- `WS /ws/updates` - Real-time обновления

### Админ-панель
- `GET /admin` - HTML админ-панель
- `DELETE /api/v1/admin/projects/{project_id}` - Удалить проект

### Системные
- `GET /` - Root endpoint
- `GET /health` - Health check

## Миграции БД

Для применения миграций Alembic:

```bash
cd backend
alembic upgrade head
```

Для создания новой миграции:

```bash
alembic revision --autogenerate -m "описание миграции"
```

## Docker

Для сборки Docker образа:

```bash
docker build -t jamikifund-backend .
```

Для запуска:

```bash
docker run -p 8000:8000 -e DATABASE_URL=sqlite:///./jamikifund.db jamikifund-backend
```

## Deployment на Railway

1. Подключите репозиторий к Railway
2. Настройте переменные окружения в Railway
3. Railway автоматически обнаружит `railway.toml` и `Dockerfile`
4. Приложение будет развернуто автоматически

## Лицензия

MIT
