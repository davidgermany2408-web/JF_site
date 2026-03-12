# 🚀 Быстрая настройка SendGrid для JamikiFund

## ✅ Ваш API ключ уже готов!

API Key: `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`

---

## 📝 Настройка для локальной разработки

### 1. Создайте файл `.env` в папке `backend/`

Создайте файл `backend/.env` со следующим содержимым:

```env
# Основные настройки
ENVIRONMENT=development
DEBUG=false
ALLOWED_ORIGINS=*

# База данных
DATABASE_URL=sqlite:///./jamikifund.db
REDIS_URL=redis://localhost:6379/0

# JWT
JWT_SECRET_KEY=your-secret-key-change-in-production
JWT_ALGORITHM=HS256
JWT_EXPIRATION_HOURS=24

# Email - SendGrid
EMAIL_ENABLED=true
SMTP_HOST=smtp.sendgrid.net
SMTP_PORT=587
SMTP_USER=apikey
SMTP_PASSWORD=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
FROM_EMAIL=noreply@jamikifund.com
FROM_NAME=JamikiFund
FRONTEND_URL=http://localhost:8000

# Миграции
USE_MIGRATIONS=false
```

### ⚠️ Важно:
- **НЕ коммитьте** файл `.env` в git (он уже в .gitignore)
- `SMTP_USER` должен быть **буквально** `apikey` (без кавычек)
- `FROM_EMAIL` должен быть verified в SendGrid (для тестирования можно использовать любой email)

---

## 🚀 Настройка для Production (Railway)

В Railway Dashboard → Settings → Variables добавьте:

```
EMAIL_ENABLED=true
SMTP_HOST=smtp.sendgrid.net
SMTP_PORT=587
SMTP_USER=apikey
SMTP_PASSWORD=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
FROM_EMAIL=noreply@jamikifund.com
FROM_NAME=JamikiFund
FRONTEND_URL=https://jamikifund-production.up.railway.app
```

---

## 🧪 Тестирование

### 1. Проверьте подключение к SendGrid

```bash
curl "http://localhost:8000/api/v1/test/email?to_email=your-email@example.com"
```

Ожидаемый ответ:
```json
{
  "connection_test": {
    "enabled": true,
    "configured": true,
    "connection": true,
    "message": "SMTP connection successful"
  },
  "email_sent": true,
  "error": null
}
```

### 2. Протестируйте отправку письма восстановления пароля

```bash
curl -X POST "http://localhost:8000/api/v1/auth/forgot-password" \
  -H "Content-Type: application/json" \
  -d '{"email": "your-email@example.com"}'
```

Проверьте почтовый ящик (включая папку "Спам").

---

## 📧 Настройка FROM_EMAIL в SendGrid

### Для тестирования (можно использовать любой email):
- Просто укажите любой email в `FROM_EMAIL` (например, `test@example.com`)
- SendGrid отправит письмо, но в поле "From" будет указан ваш verified sender

### Для production (рекомендуется):
1. Зайдите в SendGrid Dashboard
2. Settings → Sender Authentication
3. Verify Single Sender или Domain
4. Используйте verified email в `FROM_EMAIL`

---

## ✅ Чеклист

- [ ] Файл `.env` создан в `backend/` с правильными настройками
- [ ] `SMTP_USER=apikey` (буквально, без кавычек)
- [ ] `SMTP_PASSWORD` содержит ваш API ключ
- [ ] `EMAIL_ENABLED=true`
- [ ] Протестирован endpoint `/api/v1/test/email`
- [ ] Протестирована отправка forgot-password
- [ ] Письма приходят в почтовый ящик
- [ ] Для production: переменные добавлены в Railway

---

## 🔍 Решение проблем

### Ошибка: "SMTP authentication failed"
- Убедитесь, что `SMTP_USER=apikey` (буквально, без кавычек)
- Проверьте, что API ключ скопирован полностью (без пробелов)

### Ошибка: "Connection timeout"
- Проверьте, что порт 587 не заблокирован файрволом
- Попробуйте перезапустить приложение

### Письма попадают в спам
- Настройте verified sender в SendGrid
- Добавьте SPF/DKIM записи для вашего домена (для production)

---

**Готово!** Теперь ваш email сервис настроен с SendGrid. 🎉
