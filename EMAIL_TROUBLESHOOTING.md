# 🔍 Диагностика проблемы с отправкой email

## Текущая ситуация

В логах видно:
```
INFO:email_service:Email service initialized: smtp.sendgrid.net:587
```

Это означает, что email сервис инициализирован правильно, но письма не отправляются.

---

## 🔍 Возможные причины

### 1. **Ошибки не видны в логах (production уровень логирования)**

В production логируется только WARNING и выше. Ошибки отправки могут быть на уровне INFO/DEBUG.

**Решение:** Я добавил более детальное логирование для email сервиса. После деплоя вы увидите:
- `INFO:email_service:Attempting to send password reset email to ...`
- `INFO:email_service:Password reset email sent successfully to ...` (если успешно)
- `ERROR:email_service:SMTP authentication failed...` (если ошибка)

### 2. **FROM_EMAIL не verified в SendGrid**

SendGrid требует, чтобы email отправителя был verified. Если используется неverified email, письма могут не отправляться.

**Проверка:**
1. Зайдите в [SendGrid Dashboard](https://app.sendgrid.com/)
2. Settings → Sender Authentication
3. Проверьте, есть ли verified sender для `noreply@jamikifund.com`

**Решение:**
- Для тестирования можно использовать sandbox домен SendGrid
- Или verify ваш email в SendGrid

### 3. **Превышен лимит SendGrid**

Бесплатный план SendGrid: 100 писем/день.

**Проверка:**
1. Зайдите в SendGrid Dashboard
2. Activity → Email Activity
3. Проверьте количество отправленных писем сегодня

### 4. **Ошибка аутентификации SMTP**

Возможна проблема с API ключом или настройками.

**Проверка:** После улучшения логирования вы увидите конкретную ошибку.

---

## 🛠 Что я исправил

1. ✅ Добавил детальное логирование для email операций
2. ✅ Включил INFO логи для email_service даже в production
3. ✅ Добавил логирование на каждом этапе отправки

---

## 📋 Что делать дальше

### Шаг 1: Закоммитьте и задеплойте изменения

```bash
git add backend/email_service.py backend/main.py
git commit -m "Add detailed email logging for troubleshooting"
git push
```

### Шаг 2: После деплоя попробуйте восстановить пароль

### Шаг 3: Проверьте логи Railway

Ищите в логах:
- `INFO:email_service:Attempting to send password reset email to ...`
- `INFO:email_service:Password reset email sent successfully to ...`
- Или ошибки типа `ERROR:email_service:SMTP authentication failed...`

### Шаг 4: Проверьте SendGrid Dashboard

1. Activity → Email Activity
2. Там должны быть записи о попытках отправки
3. Если есть ошибки, они будут показаны там

---

## 🔧 Быстрая проверка настроек

Убедитесь, что в Railway установлены все переменные:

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

## 📊 Ожидаемые логи после исправления

**Если все работает:**
```
INFO:email_service:Attempting to send password reset email to davidgermany2408@gmail.com
INFO:email_service:Email sent successfully to davidgermany2408@gmail.com: Восстановление пароля - JamikiFund
INFO:email_service:Password reset email sent successfully to davidgermany2408@gmail.com
```

**Если есть ошибка:**
```
INFO:email_service:Attempting to send password reset email to davidgermany2408@gmail.com
ERROR:email_service:SMTP authentication failed for davidgermany2408@gmail.com: (535, '5.7.8 Username and Password not accepted')
```

---

## 🆘 Если проблема не решается

1. Проверьте SendGrid Activity - там будут детали ошибок
2. Проверьте, что FROM_EMAIL verified в SendGrid
3. Попробуйте использовать sandbox домен SendGrid для тестирования
4. Проверьте, не превышен ли лимит SendGrid

---

**После деплоя изменений вы увидите детальные логи и сможете точно определить проблему!**
