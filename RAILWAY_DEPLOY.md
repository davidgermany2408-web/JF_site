# Инструкция по деплою на Railway.app

## Подготовка

1. Убедитесь, что у вас есть аккаунт на [Railway.app](https://railway.app)
2. Установите Railway CLI (опционально):
   ```bash
   npm i -g @railway/cli
   ```

## Деплой через веб-интерфейс Railway

### Шаг 1: Создание проекта
1. Зайдите на [railway.app](https://railway.app)
2. Нажмите "New Project"
3. Выберите "Deploy from GitHub repo" (если репозиторий на GitHub) или "Empty Project"

### Шаг 2: Настройка деплоя
1. Если используете GitHub:
   - Подключите репозиторий
   - Railway автоматически определит Dockerfile
   
2. Если используете "Empty Project":
   - Нажмите "New" → "GitHub Repo" или "Deploy from Dockerfile"
   - Укажите путь к Dockerfile: `./Dockerfile`

### Шаг 3: Переменные окружения
В настройках проекта (Settings → Variables) добавьте:
- `ENVIRONMENT=production`
- Любые другие переменные, которые использует ваше приложение

### Шаг 4: Деплой
1. Railway автоматически начнет сборку при push в репозиторий
2. Или нажмите "Deploy" вручную
3. Дождитесь завершения сборки

### Шаг 5: Получение URL
1. После успешного деплоя Railway предоставит публичный URL
2. URL будет вида: `https://your-app-name.up.railway.app`
3. API будет доступно по адресу: `https://your-app-name.up.railway.app/api/v1`

## Деплой через Railway CLI

```bash
# Установка CLI (если еще не установлен)
npm i -g @railway/cli

# Логин
railway login

# Инициализация проекта
railway init

# Деплой
railway up
```

## Обновление .env в Flutter приложении

После получения URL от Railway, обновите файл `.env` в `jamiki_fund/`:

```env
API_BASE_URL=https://your-app-name.up.railway.app/api/v1
WS_BASE_URL=wss://your-app-name.up.railway.app
```

## Проверка работы

1. Откройте URL в браузере: `https://your-app-name.up.railway.app`
2. Проверьте API: `https://your-app-name.up.railway.app/api/v1/health` (если есть)
3. Проверьте админ-панель: `https://your-app-name.up.railway.app/admin`

## Важные замечания

1. **Порт**: Railway автоматически устанавливает переменную `PORT`. Dockerfile настроен для ее использования.

2. **Хранилище**: Railway предоставляет временное хранилище. Для постоянного хранения файлов используйте:
   - Railway Volumes (платно)
   - Внешние сервисы (S3, Cloudinary и т.д.)

3. **База данных**: Если нужна БД, добавьте PostgreSQL через Railway:
   - New → Database → PostgreSQL
   - Railway автоматически создаст переменные окружения для подключения

4. **Логи**: Просматривайте логи в разделе "Deployments" → выберите деплоймент → "View Logs"

5. **Переменные окружения**: Все секретные данные (токены, ключи) добавляйте через Settings → Variables

## Troubleshooting

### Ошибка сборки
- Проверьте логи сборки в Railway
- Убедитесь, что все зависимости в `requirements.txt`
- Проверьте, что Dockerfile корректен

### Приложение не запускается
- Проверьте логи выполнения
- Убедитесь, что порт правильный (Railway использует переменную PORT)
- Проверьте переменные окружения

### 502 Bad Gateway
- Приложение может еще запускаться, подождите 1-2 минуты
- Проверьте логи на наличие ошибок
- Убедитесь, что приложение слушает на `0.0.0.0`, а не `localhost`

## Стоимость

Railway предоставляет:
- $5 бесплатных кредитов каждый месяц
- После исчерпания - платная подписка от $5/месяц

Для тестирования бесплатных кредитов обычно достаточно.
