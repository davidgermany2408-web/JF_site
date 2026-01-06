# ⚡ БЫСТРЫЙ СТАРТ В PRODUCTION

## 🎯 Минимальные шаги для запуска

### 1️⃣ Генерация JWT_SECRET_KEY

```bash
python -c 'import secrets; print(secrets.token_urlsafe(32))'
```

**Сохраните этот ключ!**

---

### 2️⃣ Railway Setup

1. Создайте проект на [railway.app](https://railway.app)
2. Подключите GitHub репозиторий
3. Добавьте **PostgreSQL** (New → Database → PostgreSQL)
4. Добавьте **Redis** (New → Database → Redis) - опционально, но рекомендуется

---

### 3️⃣ Переменные окружения в Railway

В Settings → Variables добавьте:

```bash
JWT_SECRET_KEY=<ваш-сгенерированный-ключ>
ENVIRONMENT=production
DEBUG=false
ALLOWED_ORIGINS=https://your-app.railway.app
USE_MIGRATIONS=true
```

**✅ Railway автоматически добавит:**
- `DATABASE_URL` (PostgreSQL)
- `REDIS_URL` (если добавили Redis)
- `PORT`

---

### 4️⃣ Настройка домена

1. Settings → Networking → Generate Domain
2. Обновите `ALLOWED_ORIGINS` с новым доменом

---

### 5️⃣ Flutter .env файл

Создайте `jamiki_fund/.env`:

```env
API_BASE_URL=https://your-app.railway.app
WS_BASE_URL=wss://your-app.railway.app
```

---

### 6️⃣ Проверка

```bash
# Health check
curl https://your-app.railway.app/health

# Должен вернуть: {"status": "ok", "database": "ok", "redis": "ok"}
```

---

## ✅ Готово!

**Подробная инструкция:** См. `PRODUCTION_SETUP_GUIDE.md`



