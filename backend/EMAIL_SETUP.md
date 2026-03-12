# 📧 Настройка Email сервиса для JamikiFund

Это руководство поможет вам настроить отправку email через различные SMTP провайдеры.

## 🔧 Переменные окружения

Добавьте следующие переменные в ваш `.env` файл или в настройки Railway:

```env
# Включить отправку email
EMAIL_ENABLED=true

# SMTP настройки
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password

# Отправитель
FROM_EMAIL=your-email@gmail.com
FROM_NAME=JamikiFund

# URL фронтенда для ссылок в письмах
FRONTEND_URL=https://your-app.railway.app
```

---

## 📮 Gmail (Google)

### Шаг 1: Создание App Password

1. Войдите в ваш Google аккаунт
2. Перейдите в [Настройки безопасности](https://myaccount.google.com/security)
3. Включите **2-Step Verification** (двухфакторная аутентификация)
4. Перейдите в [App Passwords](https://myaccount.google.com/apppasswords)
5. Создайте новый App Password для "Mail" и "Other (Custom name)" → "JamikiFund"
6. Скопируйте сгенерированный пароль (16 символов)

### Шаг 2: Настройка переменных окружения

```env
EMAIL_ENABLED=true
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=xxxx xxxx xxxx xxxx  # App Password (без пробелов)
FROM_EMAIL=your-email@gmail.com
FROM_NAME=JamikiFund
FRONTEND_URL=https://your-app.railway.app
```

### ⚠️ Важно для Gmail:

- **НЕ используйте** обычный пароль от аккаунта
- **Используйте только** App Password
- Если у вас корпоративный Google Workspace, может потребоваться разрешение администратора

---

## 📬 SendGrid

### Шаг 1: Создание аккаунта

1. Зарегистрируйтесь на [SendGrid](https://sendgrid.com/)
2. Подтвердите email адрес
3. Создайте API Key:
   - Settings → API Keys → Create API Key
   - Выберите "Full Access" или "Restricted Access" с правами на отправку email
   - Сохраните API Key (показывается только один раз!)

### Шаг 2: Настройка переменных окружения

```env
EMAIL_ENABLED=true
SMTP_HOST=smtp.sendgrid.net
SMTP_PORT=587
SMTP_USER=apikey  # Всегда "apikey" для SendGrid
SMTP_PASSWORD=SG.xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx  # Ваш API Key
FROM_EMAIL=noreply@yourdomain.com  # Должен быть verified в SendGrid
FROM_NAME=JamikiFund
FRONTEND_URL=https://your-app.railway.app
```

### ⚠️ Важно для SendGrid:

- `SMTP_USER` всегда должен быть `"apikey"` (без кавычек)
- `SMTP_PASSWORD` - это ваш API Key
- `FROM_EMAIL` должен быть verified в SendGrid (можно использовать их домен для тестирования)

### Бесплатный план SendGrid:

- 100 emails в день бесплатно
- Отлично подходит для MVP и небольших проектов

---

## 📨 Mailgun

### Шаг 1: Создание аккаунта

1. Зарегистрируйтесь на [Mailgun](https://www.mailgun.com/)
2. Подтвердите email адрес
3. Добавьте и верифицируйте домен (или используйте sandbox домен для тестирования)
4. Получите SMTP credentials:
   - Sending → Domain Settings → SMTP credentials

### Шаг 2: Настройка переменных окружения

```env
EMAIL_ENABLED=true
SMTP_HOST=smtp.mailgun.org
SMTP_PORT=587
SMTP_USER=postmaster@yourdomain.mailgun.org  # Или sandbox домен
SMTP_PASSWORD=your-smtp-password
FROM_EMAIL=noreply@yourdomain.com  # Должен быть на verified домене
FROM_NAME=JamikiFund
FRONTEND_URL=https://your-app.railway.app
```

### ⚠️ Важно для Mailgun:

- Для тестирования можно использовать sandbox домен
- В production используйте verified домен
- Бесплатный план: 5,000 emails в месяц

---

## 🧪 Тестирование

### 1. Проверка подключения

Используйте тестовый endpoint (только в development):

```bash
curl "http://localhost:8000/api/v1/test/email?to_email=your-email@example.com"
```

Ответ:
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

### 2. Проверка отправки письма

После настройки SMTP, попробуйте восстановить пароль через API:

```bash
curl -X POST "http://localhost:8000/api/v1/auth/forgot-password" \
  -H "Content-Type: application/json" \
  -d '{"email": "your-email@example.com"}'
```

Проверьте почтовый ящик (включая папку "Спам").

---

## 🔍 Решение проблем

### Проблема: "SMTP authentication failed"

**Решение:**
- Проверьте правильность `SMTP_USER` и `SMTP_PASSWORD`
- Для Gmail: используйте App Password, а не обычный пароль
- Для SendGrid: убедитесь, что `SMTP_USER=apikey` (буквально)
- Проверьте, что 2FA включен для Gmail

### Проблема: "Connection timeout"

**Решение:**
- Проверьте `SMTP_HOST` и `SMTP_PORT`
- Убедитесь, что порт не заблокирован файрволом
- Попробуйте порт 465 с SSL вместо 587 с STARTTLS (требует изменения кода)

### Проблема: Письма попадают в спам

**Решение:**
- Используйте verified домен (не sandbox)
- Настройте SPF, DKIM, DMARC записи для вашего домена
- Используйте понятное имя отправителя (`FROM_NAME`)
- Избегайте спам-триггеров в тексте письма

### Проблема: "Email service is disabled"

**Решение:**
- Убедитесь, что `EMAIL_ENABLED=true` (не `"true"` в кавычках)
- Проверьте, что переменная окружения загружается правильно

---

## 📊 Сравнение провайдеров

| Провайдер | Бесплатный лимит | Цена после лимита | Рекомендация |
|-----------|------------------|-------------------|--------------|
| **Gmail** | 500/день | N/A | Для тестирования и MVP |
| **SendGrid** | 100/день | $19.95/мес (40k) | Для production |
| **Mailgun** | 5,000/мес | $35/мес (50k) | Для production |

---

## 🚀 Production рекомендации

1. **Используйте verified домен** - это повышает доставляемость
2. **Настройте SPF/DKIM** - защита от подделки писем
3. **Мониторинг** - отслеживайте bounce rate и complaints
4. **Rate limiting** - уже реализован в коде (3 письма/минуту для forgot-password)
5. **Логирование** - все ошибки логируются в `logger`

---

## 📝 Примеры конфигурации для Railway

В Railway Dashboard → Variables:

```
EMAIL_ENABLED=true
SMTP_HOST=smtp.sendgrid.net
SMTP_PORT=587
SMTP_USER=apikey
SMTP_PASSWORD=SG.xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
FROM_EMAIL=noreply@yourdomain.com
FROM_NAME=JamikiFund
FRONTEND_URL=https://your-app.railway.app
```

---

## ✅ Чеклист настройки

- [ ] Выбран SMTP провайдер (Gmail/SendGrid/Mailgun)
- [ ] Создан App Password / API Key
- [ ] Все переменные окружения установлены
- [ ] `EMAIL_ENABLED=true`
- [ ] `FRONTEND_URL` указывает на production домен
- [ ] Протестирован тестовый endpoint
- [ ] Протестирована отправка forgot-password
- [ ] Письма не попадают в спам
- [ ] Логирование работает

---

**Готово!** Теперь ваш email сервис настроен и готов к использованию. 🎉
