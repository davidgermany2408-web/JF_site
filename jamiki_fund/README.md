# JamikiFund Flutter App

Мобильное приложение для платформы краудфандинга JamikiFund.

## 🚀 Быстрый старт

### Предварительные требования

- Flutter SDK ^3.5.0
- Dart SDK

### Установка

1. **Установите зависимости:**
   ```bash
   flutter pub get
   ```

2. **Создайте файл `.env` в корне этой директории:**
   ```env
   API_BASE_URL=http://localhost:8000
   WS_BASE_URL=ws://localhost:8000
   ```

   Для production используйте:
   ```env
   API_BASE_URL=https://your-app.railway.app
   WS_BASE_URL=wss://your-app.railway.app
   ```

   Пример: См. `env.production.example`

3. **Запустите приложение:**
   ```bash
   flutter run
   ```

## 📱 Функции

- ✅ Регистрация и вход пользователей
- ✅ Просмотр проектов (Feed)
- ✅ Создание проектов
- ✅ Детали проекта с видео/изображениями
- ✅ Комментарии к проектам
- ✅ Лайки проектов
- ✅ Поддержка проектов (донаты)
- ✅ Профиль пользователя
- ✅ Поиск проектов
- ✅ Избранное
- ✅ Админ-панель (для администраторов)
- ✅ Интернационализация (RU, EN, UZ)
- ✅ Темная/светлая тема

## 🏗 Структура проекта

```
lib/
├── config/         # Конфигурация (env.dart)
├── models/         # Модели данных
├── services/       # Сервисы (API, БД, WebSocket)
├── providers/      # State management (Provider)
├── screens/        # Экраны приложения
├── widgets/        # Переиспользуемые виджеты
├── theme/          # Тема приложения
└── utils/          # Утилиты
```

## 🔧 Настройка для production

1. Создайте `.env` файл с production URL:
   ```env
   API_BASE_URL=https://your-app.railway.app
   WS_BASE_URL=wss://your-app.railway.app
   ```

2. Соберите production версию:
   ```bash
   # Android
   flutter build apk --release
   
   # iOS
   flutter build ios --release
   ```

## 📚 Документация

Основная документация проекта находится в корне репозитория:
- [README.md](../README.md) - Основная документация
- [DEPLOYMENT.md](../DEPLOYMENT.md) - Руководство по деплою
- [TECHNICAL_SPECIFICATION.md](../TECHNICAL_SPECIFICATION.md) - Техническая спецификация

### Решение проблем сборки Android (Gradle/JNI)

Если при сборке Android возникает ошибка `Could not extract native JNI library` или похожие ошибки Gradle/JDK, см.:
- `GRADLE_JNI_FIX.md`

## 🛠 Технологии

- **Flutter SDK** ^3.5.0
- **Provider** 6.1.1 - State management
- **Dio** 5.4.0 - HTTP клиент
- **flutter_secure_storage** 9.0.0 - Безопасное хранилище
- **sqflite** 2.4.1 - Локальная БД
- **flutter_dotenv** 5.1.0 - Переменные окружения
- **intl** 0.19.0 - Интернационализация
- **google_fonts** 6.1.0 - Шрифты
- **cached_network_image** 3.4.0 - Кэширование изображений
- **video_player** 2.8.2 - Воспроизведение видео
- **local_auth** 2.1.7 - Биометрия

## 📝 Лицензия

MIT
