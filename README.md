# JamikiFund - Платформа краудфандинга

Полнофункциональная платформа для краудфандинга с FastAPI backend и Flutter мобильным приложением.

## 🚀 Технологии

- **Backend**: FastAPI (Python 3.11)
- **Frontend**: Flutter (Dart)
- **База данных**: In-memory (можно легко переключить на PostgreSQL)
- **Deployment**: Docker, Railway.app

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
└── railway.json         # Конфигурация Railway.app
```

## 🛠️ Установка и запуск

### Backend (FastAPI)

```bash
cd backend
python -m venv venv
venv\Scripts\activate  # Windows
# или
source venv/bin/activate  # Linux/Mac

pip install -r requirements.txt
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Backend будет доступен по адресу: http://localhost:8000
Админ-панель: http://localhost:8000/admin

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

# Или используйте скрипт
.\test-docker.ps1
```

### Docker Compose

```bash
docker-compose up -d
```

## ☁️ Деплой на Railway

Подробные инструкции в файле [RAILWAY_DEPLOY.md](RAILWAY_DEPLOY.md)

Быстрый старт:
1. Создайте проект на [railway.app](https://railway.app)
2. Подключите GitHub репозиторий
3. Railway автоматически обнаружит Dockerfile и начнет деплой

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

- JWT токены для аутентификации
- Refresh tokens
- Хеширование паролей (bcrypt)
- Защита от CSRF
- Валидация данных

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

