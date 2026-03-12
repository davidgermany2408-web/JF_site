# 🚀 Настройка Email в Railway - Пошаговая инструкция

## ❌ Проблема

В логах видно:
```
WARNING:email_service:Email sending is disabled. Would send to davidgermany2408@gmail.com
```

Это означает, что `EMAIL_ENABLED=false` или не установлен в Railway.

---

## ✅ Решение: Добавить переменные окружения в Railway

### Шаг 1: Откройте Railway Dashboard

1. Зайдите на [railway.app](https://railway.app)
2. Войдите в свой аккаунт
3. Выберите проект **JamikiFund**

### Шаг 2: Откройте настройки переменных окружения

1. Нажмите на ваш **backend сервис** (не на базу данных)
2. Перейдите во вкладку **Variables** (или **Settings** → **Variables**)

### Шаг 3: Добавьте следующие переменные

Нажмите **"New Variable"** и добавьте каждую переменную:

#### 1. Включить email сервис:
```
Name: EMAIL_ENABLED
Value: true
```

#### 2. SMTP Host (SendGrid):
```
Name: SMTP_HOST
Value: smtp.sendgrid.net
```

#### 3. SMTP Port:
```
Name: SMTP_PORT
Value: 587
```

#### 4. SMTP User (для SendGrid всегда "apikey"):
```
Name: SMTP_USER
Value: apikey
```

#### 5. SMTP Password (ваш API ключ SendGrid):
```
Name: SMTP_PASSWORD
Value: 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
```

#### 6. Email отправителя:
```
Name: FROM_EMAIL
Value: noreply@jamikifund.com
```

#### 7. Имя отправителя:
```
Name: FROM_NAME
Value: JamikiFund
```

#### 8. Frontend URL (для ссылок в письмах):
```
Name: FRONTEND_URL
Value: https://jamikifund-production.up.railway.app
```

---

## 📋 Полный список переменных для копирования

Если Railway поддерживает массовое добавление, используйте этот формат:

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

## 🔄 После добавления переменных

1. **Railway автоматически перезапустит** ваш сервис
2. Подождите 1-2 минуты пока сервис перезапустится
3. Проверьте логи в Railway Dashboard → **Deployments** → выберите последний deployment → **View Logs**

### Ожидаемые логи после перезапуска:

```
INFO:email_service:Email service initialized: smtp.sendgrid.net:587
INFO:Application started successfully
```

**НЕ должно быть:**
```
WARNING:email_service:Email sending is disabled
```

---

## 🧪 Тестирование после настройки

После перезапуска попробуйте восстановить пароль через приложение или API:

```bash
curl -X POST "https://jamikifund-production.up.railway.app/api/v1/auth/forgot-password" \
  -H "Content-Type: application/json" \
  -d '{"email": "davidgermany2408@gmail.com"}'
```

Проверьте почтовый ящик `davidgermany2408@gmail.com` (включая папку "Спам").

---

## ✅ Проверка что все настроено правильно

В логах Railway вы должны увидеть:

✅ **Хорошо:**
```
INFO:email_service:Email service initialized: smtp.sendgrid.net:587
INFO:email_service:Email sent successfully to davidgermany2408@gmail.com: Восстановление пароля - JamikiFund
```

❌ **Плохо:**
```
WARNING:email_service:Email sending is disabled
WARNING:email_service:SMTP credentials not configured
```

---

## 🔍 Если письма все еще не отправляются

1. **Проверьте SendGrid Dashboard:**
   - Зайдите на [SendGrid](https://app.sendgrid.com/)
   - Проверьте Activity → Email Activity
   - Там должны быть записи о попытках отправки

2. **Проверьте лимиты SendGrid:**
   - Бесплатный план: 100 писем/день
   - Если превышен лимит, письма не будут отправляться

3. **Проверьте FROM_EMAIL:**
   - В SendGrid должен быть verified sender
   - Для тестирования можно использовать любой email, но лучше настроить verified sender

4. **Проверьте логи Railway:**
   - Могут быть ошибки подключения к SMTP
   - Могут быть ошибки аутентификации

---

## 📞 Дополнительная помощь

Если проблема не решается:
1. Проверьте все переменные еще раз (особенно `EMAIL_ENABLED=true`)
2. Убедитесь, что Railway перезапустил сервис после добавления переменных
3. Проверьте логи Railway на наличие ошибок
4. Попробуйте протестировать через SendGrid API напрямую

---

**Готово!** После добавления переменных и перезапуска, email должен работать. 🎉
