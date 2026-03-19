# 🚀 Быстрый старт: Мониторинг и логирование

## ✅ Что уже сделано

1. ✅ **Sentry SDK** интегрирован в код
2. ✅ **Метрики производительности** собираются автоматически
3. ✅ **Структурированное логирование** настроено для production
4. ✅ **Endpoint `/metrics`** доступен для просмотра метрик

---

## 📋 Что нужно сделать

### 1. Настроить Sentry (опционально, но рекомендуется)

#### Шаг 1: Создайте проект в Sentry

1. Зайдите на [sentry.io](https://sentry.io/)
2. Создайте аккаунт или войдите
3. Создайте проект: **Python** → **FastAPI**
4. Скопируйте **DSN** (Data Source Name)

#### Шаг 2: Добавьте переменные в Railway

В Railway Dashboard → Settings → Variables:

```
SENTRY_ENABLED=true
SENTRY_DSN=https://your-key@sentry.io/project-id
SENTRY_ENVIRONMENT=production
SENTRY_TRACES_SAMPLE_RATE=0.1
SENTRY_PROFILES_SAMPLE_RATE=0.1
```

**Важно:** Замените `your-key@sentry.io/project-id` на ваш реальный DSN.

---

## 📊 Использование метрик

### Просмотр метрик

```bash
curl https://jamikifund-production.up.railway.app/metrics
```

### Что отслеживается:

- ✅ Общее количество запросов
- ✅ Запросы по endpoint'ам (топ 20)
- ✅ Запросы по HTTP статус кодам
- ✅ Среднее время выполнения (avg, min, max, p95)
- ✅ Ошибки по endpoint'ам
- ✅ Медленные запросы (>1 секунда) логируются автоматически

---

## 🔍 Просмотр логов

### В Railway:

1. Railway Dashboard → ваш сервис
2. Вкладка **Logs** или **Deployments** → выберите deployment → **View Logs**

### Что логируется:

- ✅ Все ошибки с полным traceback
- ✅ Медленные запросы (>1 секунда)
- ✅ Email операции
- ✅ Критические операции БД

---

## 🎯 Проверка после настройки

### 1. Проверьте логи Railway

После деплоя должно быть:
```
INFO:main:Sentry initialized for environment: production
INFO:main:Metrics endpoint available at: /metrics
```

### 2. Проверьте метрики

```bash
curl https://jamikifund-production.up.railway.app/metrics
```

### 3. Проверьте Sentry

1. Зайдите в Sentry Dashboard
2. Создайте тестовую ошибку (например, неверный запрос)
3. Ошибка должна появиться в Sentry

---

## 📚 Подробная документация

- **[MONITORING_SETUP.md](backend/MONITORING_SETUP.md)** - Полное руководство по мониторингу

---

**Готово!** Мониторинг настроен. После добавления Sentry DSN все ошибки будут автоматически отслеживаться. 🎉
