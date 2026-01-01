# 🔧 Настройка подключения к Railway Backend

## Проблема
Приложение не подключено к backend на Railway, потому что отсутствует файл `.env` с правильным URL.

## Решение

### Шаг 1: Получите Railway URL

1. Откройте [Railway Dashboard](https://railway.app)
2. Выберите ваш проект
3. Перейдите в **Settings** → **Networking**
4. Скопируйте **Public Domain** (например: `your-app.up.railway.app`)

### Шаг 2: Создайте файл `.env`

Создайте файл `jamiki_fund/.env` со следующим содержимым:

```env
API_BASE_URL=https://YOUR_RAILWAY_URL/api/v1
WS_BASE_URL=wss://YOUR_RAILWAY_URL
```

**Пример:**
```env
API_BASE_URL=https://your-app.up.railway.app/api/v1
WS_BASE_URL=wss://your-app.up.railway.app
```

⚠️ **Важно:** Замените `YOUR_RAILWAY_URL` на ваш реальный Railway URL!

### Шаг 3: Пересоберите приложение

```powershell
cd jamiki_fund
flutter clean
flutter pub get
flutter run
```

### Шаг 4: Проверьте подключение

После запуска приложения, в консоли должны увидеть:
```
📡 API Base URL: https://your-app.up.railway.app/api/v1
🔌 WS Base URL: wss://your-app.up.railway.app
```

## Для локальной разработки

Если хотите тестировать на локальном backend, используйте:

```env
API_BASE_URL=http://localhost:8000/api/v1
WS_BASE_URL=ws://localhost:8000
```

## Примечания

- Файл `.env` уже добавлен в `pubspec.yaml` в секцию `assets`
- Приложение автоматически загрузит `.env` при старте
- Если `.env` не найден, используется дефолт: `http://localhost:8000/api/v1`

