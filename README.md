# JamikiFund - Платформа краудфандинга

Полнофункциональная платформа для краудфандинга с FastAPI backend и Flutter мобильным приложением.

## 🚀 Технологии

- **Backend**: FastAPI (Python 3.11)
- **Frontend**: Flutter (Dart)
- **База данных**: PostgreSQL (production), SQLite (development)
- **Кэширование**: Redis
- **Deployment**: Docker, Railway.app
- **Миграции**: Alembic

## 📁 Структура проекта

```
JAMIKIFUND/
├── backend/              # FastAPI backend
│   ├── main.py          # Основной файл приложения
│   ├── requirements.txt # Python зависимости
│   ├── templates/       # HTML шаблоны (админ-панель)
│   └── uploads/         # Загруженные файлы (изображения, видео)
├── jamiki_fund/         # Flutter приложение
│   ├── lib/             # Исходный код Dart
│   ├── assets/          # Ресурсы (изображения, иконки)
│   └── pubspec.yaml     # Flutter зависимости
├── Dockerfile           # Docker образ для деплоя
├── docker-compose.yml   # Docker Compose конфигурация
├── railway.toml         # Конфигурация Railway.app
└── docs/                # Документация
    ├── DEPLOY.md        # Инструкция по деплою
    ├── PRODUCTION.md    # Production настройки
    ├── DATABASE.md      # Настройка базы данных
    ├── MIGRATIONS.md    # Работа с миграциями
    └── MONITORING.md    # Мониторинг и логирование
```

## 🛠️ Установка и запуск

### Backend (FastAPI)

#### 1. Клонирование и настройка

```bash
# Клонируйте репозиторий
git clone <repository-url>
cd JAMIKIFUND

# Создайте виртуальное окружение
cd backend
python -m venv venv
venv\Scripts\activate  # Windows
# или
source venv/bin/activate  # Linux/Mac

# Установите зависимости
pip install -r requirements.txt
```

#### 2. Настройка переменных окружения

```bash
# Скопируйте пример файла
cp .env.example .env

# Отредактируйте .env и укажите:
# - DATABASE_URL (для локальной разработки можно использовать SQLite)
# - JWT_SECRET_KEY (сгенерируйте безопасный ключ)
# - Другие необходимые переменные
```

#### 3. Инициализация базы данных

```bash
# Примените миграции
alembic upgrade head

# Или для первого запуска создайте миграцию:
alembic revision --autogenerate -m "Initial migration"
alembic upgrade head
```

#### 4. Запуск сервера

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Backend будет доступен по адресу: http://localhost:8000
- API документация: http://localhost:8000/docs
- Админ-панель: http://localhost:8000/admin

### Flutter приложение

```bash
cd jamiki_fund
flutter pub get
flutter run
```

## 🐳 Docker

### Локальное тестирование

```powershell
# Сборка образа
docker build -t jamiki-fund-backend .

# Запуск контейнера
docker run -p 8000:8000 jamiki-fund-backend
```

### Docker Compose

```bash
docker-compose up -d
```

## ☁️ Деплой на Railway

Подробные инструкции в папке `docs/`:
- [docs/DEPLOY.md](docs/DEPLOY.md) - инструкция по деплою
- [docs/PRODUCTION.md](docs/PRODUCTION.md) - production настройки
- [docs/DATABASE.md](docs/DATABASE.md) - настройка базы данных
- [docs/MIGRATIONS.md](docs/MIGRATIONS.md) - работа с миграциями
- [docs/MONITORING.md](docs/MONITORING.md) - мониторинг и логирование

Быстрый старт:
1. Создайте проект на [railway.app](https://railway.app)
2. Добавьте PostgreSQL и Redis сервисы
3. Подключите GitHub репозиторий
4. Установите переменные окружения (см. `.env.example`)
5. Railway автоматически обнаружит Dockerfile и начнет деплой

## 🧪 Тестирование

```bash
# Запуск тестов
cd backend
pytest

# С покрытием
pytest --cov=. --cov-report=html
```

## 📝 Документация

- **API документация**: Доступна автоматически на `/docs` (Swagger UI)
- **Альтернативная документация**: `/redoc` (ReDoc)
- **Документация проекта**: См. папку [docs/](docs/)
  - [DEPLOY.md](docs/DEPLOY.md) - инструкция по деплою на Railway
  - [PRODUCTION.md](docs/PRODUCTION.md) - production настройки и чеклист
  - [DATABASE.md](docs/DATABASE.md) - настройка PostgreSQL, SQLite, Redis
  - [MIGRATIONS.md](docs/MIGRATIONS.md) - работа с миграциями Alembic
  - [MONITORING.md](docs/MONITORING.md) - мониторинг, логирование, Sentry

## 📝 Основные функции

- ✅ Регистрация и аутентификация пользователей
- ✅ Создание и управление проектами
- ✅ Загрузка изображений и видео
- ✅ Система комментариев
- ✅ Система донатов
- ✅ Админ-панель с модерацией
- ✅ Уведомления
- ✅ Поиск проектов
- ✅ Избранное
- ✅ Профиль пользователя

## 🔐 Безопасность

- ✅ JWT токены для аутентификации (с expiration time)
- ✅ Refresh tokens
- ✅ Хеширование паролей (bcrypt)
- ✅ Защита админ-эндпоинтов
- ✅ Валидация данных (Pydantic)
- ✅ Input sanitization (HTML/text)
- ✅ Валидация файлов (тип, размер, MIME type)
- ✅ CORS настройки
- ✅ Rate limiting
- ✅ Security headers
- ✅ Error tracking (Sentry)

## 📊 Мониторинг и Логирование

- ✅ Структурированное логирование с ротацией
- ✅ Health check endpoint
- ✅ Error tracking (Sentry)
- ✅ Логирование в файлы

## 🗄️ База данных

- ✅ PostgreSQL для production
- ✅ SQLite для локальной разработки
- ✅ Миграции Alembic
- ✅ Автоматические бэкапы
- ✅ Оптимизированный connection pool
- ✅ Составные индексы для производительности

## 📱 Поддерживаемые платформы

- Android
- iOS (в разработке)
- Web (в разработке)

## 🤝 Вклад в проект

1. Fork репозитория
2. Создайте ветку для новой функции (`git checkout -b feature/AmazingFeature`)
3. Commit изменения (`git commit -m 'Add some AmazingFeature'`)
4. Push в ветку (`git push origin feature/AmazingFeature`)
5. Откройте Pull Request

## 📄 Лицензия

Этот проект находится под лицензией MIT.

## 👨‍💻 Автор

JamikiFund Team

## 🔗 Полезные ссылки

- [FastAPI документация](https://fastapi.tiangolo.com/)
- [Flutter документация](https://flutter.dev/docs)
- [Railway.app](https://railway.app)

