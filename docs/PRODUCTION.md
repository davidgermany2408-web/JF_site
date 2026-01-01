# 🚀 Production настройки

## ✅ Что реализовано

### Безопасность
- ✅ CORS настройки (ограничение доменов)
- ✅ Rate limiting (защита от DDoS)
- ✅ Security headers
- ✅ Валидация входных данных
- ✅ Input sanitization (HTML/text)
- ✅ Валидация файлов (тип, размер, MIME type)
- ✅ JWT токены с expiration и refresh tokens
- ✅ Хеширование паролей (bcrypt)
- ✅ Защита админ-эндпоинтов

### Мониторинг и Логирование
- ✅ Структурированное логирование с ротацией
- ✅ Error tracking (Sentry)
- ✅ Health check endpoint
- ✅ Логирование в файлы

### База данных
- ✅ Миграции Alembic
- ✅ Автоматические бэкапы
- ✅ Connection pool оптимизация
- ✅ Составные индексы

---

## 🔧 Настройка для Railway

### Обязательные переменные окружения

```env
# Безопасность
JWT_SECRET_KEY=<сгенерируйте безопасный ключ>
ALLOWED_ORIGINS=https://yourdomain.com,https://www.yourdomain.com
ENVIRONMENT=production
DEBUG=False

# База данных (автоматически от Railway)
DATABASE_URL=${{PostgreSQL.DATABASE_URL}}
REDIS_URL=${{Redis.REDIS_URL}}

# Миграции
USE_MIGRATIONS=true
```

### Опциональные переменные

```env
# Rate Limiting
RATE_LIMIT_PER_MINUTE=60
RATE_LIMIT_PER_HOUR=1000

# Connection Pool
DB_POOL_SIZE=10
DB_MAX_OVERFLOW=20
DB_POOL_RECYCLE=3600
DB_POOL_TIMEOUT=30

# Логирование
LOG_LEVEL=INFO
LOG_FILE=logs/app.log
LOG_MAX_BYTES=10485760
LOG_BACKUP_COUNT=5

# File Upload
MAX_UPLOAD_SIZE_MB=10
ALLOWED_IMAGE_TYPES=jpg,jpeg,png,gif,webp
ALLOWED_VIDEO_TYPES=mp4,webm,mov

# Sentry (опционально)
SENTRY_DSN=https://your-dsn@sentry.io/project-id
SENTRY_ENABLED=True

# Бэкапы
BACKUP_RETENTION_DAYS=30
```

### Генерация JWT_SECRET_KEY

```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

---

## 📋 Чеклист перед деплоем

### Переменные окружения
- [ ] `JWT_SECRET_KEY` - сгенерирован безопасный ключ
- [ ] `ALLOWED_ORIGINS` - указаны только ваши домены
- [ ] `ENVIRONMENT=production`
- [ ] `DEBUG=False`
- [ ] `DATABASE_URL` - настроен PostgreSQL
- [ ] `REDIS_URL` - настроен Redis (опционально)

### Безопасность
- [ ] Все секреты в переменных окружениях
- [ ] CORS ограничен вашими доменами
- [ ] Rate limiting настроен
- [ ] Sentry настроен (опционально)

### База данных
- [ ] Миграции применены
- [ ] Бэкапы настроены
- [ ] Connection pool оптимизирован

### Тестирование
- [ ] Локальные тесты пройдены
- [ ] Health check работает
- [ ] Основные функции протестированы

---

## 🧪 Тестирование

### Health Check

```bash
curl https://your-domain.com/health
```

Должен вернуть:
```json
{
  "status": "healthy",
  "service": "jamiki-fund-backend",
  "database": "connected",
  "redis": "connected"
}
```

### CORS

- Запросы с разрешенных доменов должны работать
- Запросы с других доменов должны блокироваться

### Rate Limiting

- Сделайте 61 запрос за минуту - должен вернуть 429

### Валидация

- Попробуйте создать проект с пустым title - должна быть ошибка валидации

---

## 🔄 После деплоя

1. Проверьте логи в Railway
2. Проверьте `/health` endpoint
3. Протестируйте основные функции
4. Проверьте, что CORS работает корректно
5. Мониторьте rate limiting (логи)

---

## 🆘 Troubleshooting

### Если приложение не запускается

1. Проверьте логи в Railway
2. Убедитесь, что `DATABASE_URL` установлен
3. Проверьте, что все зависимости установлены
4. Если ошибка с импортами - проверьте, что файлы `config.py`, `middleware.py`, `exceptions.py` скопированы в Docker контейнер

### Если CORS не работает

1. Проверьте `ALLOWED_ORIGINS` в Railway
2. Убедитесь, что домен указан без trailing slash
3. Проверьте логи - там должны быть предупреждения о CORS

### Если rate limiting слишком строгий

Увеличьте лимиты в Railway:
```env
RATE_LIMIT_PER_MINUTE=120
RATE_LIMIT_PER_HOUR=5000
```

---

## 📚 Дополнительная информация

- [DEPLOY.md](./DEPLOY.md) - инструкция по деплою
- [DATABASE.md](./DATABASE.md) - настройка базы данных
- [MONITORING.md](./MONITORING.md) - настройка мониторинга



## ✅ Что реализовано

### Безопасность
- ✅ CORS настройки (ограничение доменов)
- ✅ Rate limiting (защита от DDoS)
- ✅ Security headers
- ✅ Валидация входных данных
- ✅ Input sanitization (HTML/text)
- ✅ Валидация файлов (тип, размер, MIME type)
- ✅ JWT токены с expiration и refresh tokens
- ✅ Хеширование паролей (bcrypt)
- ✅ Защита админ-эндпоинтов

### Мониторинг и Логирование
- ✅ Структурированное логирование с ротацией
- ✅ Error tracking (Sentry)
- ✅ Health check endpoint
- ✅ Логирование в файлы

### База данных
- ✅ Миграции Alembic
- ✅ Автоматические бэкапы
- ✅ Connection pool оптимизация
- ✅ Составные индексы

---

## 🔧 Настройка для Railway

### Обязательные переменные окружения

```env
# Безопасность
JWT_SECRET_KEY=<сгенерируйте безопасный ключ>
ALLOWED_ORIGINS=https://yourdomain.com,https://www.yourdomain.com
ENVIRONMENT=production
DEBUG=False

# База данных (автоматически от Railway)
DATABASE_URL=${{PostgreSQL.DATABASE_URL}}
REDIS_URL=${{Redis.REDIS_URL}}

# Миграции
USE_MIGRATIONS=true
```

### Опциональные переменные

```env
# Rate Limiting
RATE_LIMIT_PER_MINUTE=60
RATE_LIMIT_PER_HOUR=1000

# Connection Pool
DB_POOL_SIZE=10
DB_MAX_OVERFLOW=20
DB_POOL_RECYCLE=3600
DB_POOL_TIMEOUT=30

# Логирование
LOG_LEVEL=INFO
LOG_FILE=logs/app.log
LOG_MAX_BYTES=10485760
LOG_BACKUP_COUNT=5

# File Upload
MAX_UPLOAD_SIZE_MB=10
ALLOWED_IMAGE_TYPES=jpg,jpeg,png,gif,webp
ALLOWED_VIDEO_TYPES=mp4,webm,mov

# Sentry (опционально)
SENTRY_DSN=https://your-dsn@sentry.io/project-id
SENTRY_ENABLED=True

# Бэкапы
BACKUP_RETENTION_DAYS=30
```

### Генерация JWT_SECRET_KEY

```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

---

## 📋 Чеклист перед деплоем

### Переменные окружения
- [ ] `JWT_SECRET_KEY` - сгенерирован безопасный ключ
- [ ] `ALLOWED_ORIGINS` - указаны только ваши домены
- [ ] `ENVIRONMENT=production`
- [ ] `DEBUG=False`
- [ ] `DATABASE_URL` - настроен PostgreSQL
- [ ] `REDIS_URL` - настроен Redis (опционально)

### Безопасность
- [ ] Все секреты в переменных окружениях
- [ ] CORS ограничен вашими доменами
- [ ] Rate limiting настроен
- [ ] Sentry настроен (опционально)

### База данных
- [ ] Миграции применены
- [ ] Бэкапы настроены
- [ ] Connection pool оптимизирован

### Тестирование
- [ ] Локальные тесты пройдены
- [ ] Health check работает
- [ ] Основные функции протестированы

---

## 🧪 Тестирование

### Health Check

```bash
curl https://your-domain.com/health
```

Должен вернуть:
```json
{
  "status": "healthy",
  "service": "jamiki-fund-backend",
  "database": "connected",
  "redis": "connected"
}
```

### CORS

- Запросы с разрешенных доменов должны работать
- Запросы с других доменов должны блокироваться

### Rate Limiting

- Сделайте 61 запрос за минуту - должен вернуть 429

### Валидация

- Попробуйте создать проект с пустым title - должна быть ошибка валидации

---

## 🔄 После деплоя

1. Проверьте логи в Railway
2. Проверьте `/health` endpoint
3. Протестируйте основные функции
4. Проверьте, что CORS работает корректно
5. Мониторьте rate limiting (логи)

---

## 🆘 Troubleshooting

### Если приложение не запускается

1. Проверьте логи в Railway
2. Убедитесь, что `DATABASE_URL` установлен
3. Проверьте, что все зависимости установлены
4. Если ошибка с импортами - проверьте, что файлы `config.py`, `middleware.py`, `exceptions.py` скопированы в Docker контейнер

### Если CORS не работает

1. Проверьте `ALLOWED_ORIGINS` в Railway
2. Убедитесь, что домен указан без trailing slash
3. Проверьте логи - там должны быть предупреждения о CORS

### Если rate limiting слишком строгий

Увеличьте лимиты в Railway:
```env
RATE_LIMIT_PER_MINUTE=120
RATE_LIMIT_PER_HOUR=5000
```

---

## 📚 Дополнительная информация

- [DEPLOY.md](./DEPLOY.md) - инструкция по деплою
- [DATABASE.md](./DATABASE.md) - настройка базы данных
- [MONITORING.md](./MONITORING.md) - настройка мониторинга



