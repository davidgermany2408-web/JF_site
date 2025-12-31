# ⚡ Быстрый деплой на Railway

## 🚀 За 5 минут

### 1. Подготовьте код

```powershell
git add .
git commit -m "Ready for Railway"
git push origin main
```

### 2. Создайте проект на Railway

1. Откройте [railway.app](https://railway.app)
2. **New Project** → **Deploy from GitHub repo**
3. Выберите ваш репозиторий

### 3. Добавьте базы данных

1. **+ New** → **Database** → **Add PostgreSQL**
2. **+ New** → **Database** → **Add Redis** (опционально)

### 4. Готово! 🎉

Railway автоматически:
- ✅ Определит Dockerfile
- ✅ Установит зависимости
- ✅ Запустит приложение
- ✅ Настроит переменные окружения

### 5. Проверьте

1. Откройте **Settings** → **Networking**
2. Скопируйте **Public Domain**
3. Откройте в браузере

## ✅ Что должно работать

- `https://your-app.railway.app/` - Healthcheck
- `https://your-app.railway.app/api/v1/projects` - API
- `https://your-app.railway.app/admin` - Админ-панель

## 🔧 Если что-то не работает

1. Проверьте **Logs** в Railway
2. Убедитесь, что PostgreSQL добавлен
3. Проверьте переменные окружения

## 📝 Обновление

```powershell
git push origin main
```

Railway автоматически задеплоит новую версию!

