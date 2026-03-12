# 🔧 Исправление проблемы Connection Timeout с SendGrid

## ❌ Проблема

В логах видно:
```
ERROR:email_service:Failed to send email: [Errno 110] Connection timed out
```

Railway не может подключиться к SMTP серверу SendGrid на порту 587.

---

## ✅ Решение: Использовать порт 465 с SSL

Railway иногда блокирует порт 587. SendGrid поддерживает порт 465 с SSL, который работает надежнее.

### Шаг 1: Обновите переменные окружения в Railway

В Railway Dashboard → Settings → Variables измените:

**Было:**
```
SMTP_PORT=587
```

**Должно быть:**
```
SMTP_PORT=465
```

### Шаг 2: Код уже обновлен

Я уже обновил код для поддержки порта 465 с SSL. После изменения переменной `SMTP_PORT` на 465, код автоматически будет использовать `SMTP_SSL` вместо `SMTP` с `STARTTLS`.

---

## 📋 Полный список переменных для Railway

Убедитесь, что все переменные установлены правильно:

```
EMAIL_ENABLED=true
SMTP_HOST=smtp.sendgrid.net
SMTP_PORT=465
SMTP_USER=apikey
SMTP_PASSWORD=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
FROM_EMAIL=noreply@jamikifund.com
FROM_NAME=JamikiFund
FRONTEND_URL=https://jamikifund-production.up.railway.app
```

**Важно:** `SMTP_PORT=465` (не 587!)

---

## 🔄 После изменения переменной

1. Railway автоматически перезапустит сервис
2. Подождите 1-2 минуты
3. Проверьте логи - должно быть:
   ```
   INFO:email_service:Email service initialized: smtp.sendgrid.net:465
   ```

---

## 🧪 Тестирование

После перезапуска попробуйте восстановить пароль. В логах должно быть:

**Успешно:**
```
INFO:email_service:Attempting to send password reset email to ...
INFO:email_service:Email sent successfully to ...
INFO:email_service:Password reset email sent successfully to ...
```

**Если все еще ошибка:**
```
ERROR:email_service:SMTP authentication failed...
```
(тогда проблема в API ключе)

---

## 🔍 Альтернативное решение (если порт 465 не работает)

Если порт 465 тоже не работает, можно попробовать:

1. **Использовать SendGrid API напрямую** (требует изменения кода)
2. **Проверить настройки сети Railway** - возможно нужен прокси
3. **Использовать другой email провайдер** (Mailgun, AWS SES)

Но сначала попробуйте порт 465 - это должно решить проблему в 99% случаев.

---

## ✅ Что я исправил в коде

1. ✅ Добавлена поддержка порта 465 с SSL (`SMTP_SSL`)
2. ✅ Увеличен timeout с 10 до 30 секунд
3. ✅ Автоматическое определение метода подключения по порту

---

**После изменения `SMTP_PORT=465` в Railway, проблема должна решиться!** 🎉
