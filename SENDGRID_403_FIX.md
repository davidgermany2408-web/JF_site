# 🔧 Исправление ошибки 403 Forbidden от SendGrid API

## ❌ Проблема

В логах видно:
```
ERROR:email_service:Failed to send email: HTTP Error 403: Forbidden
```

SendGrid API возвращает 403 Forbidden при попытке отправить письмо.

---

## 🔍 Причины ошибки 403

1. **FROM_EMAIL не verified в SendGrid** (самая частая причина)
2. **API ключ не имеет прав "Mail Send"**
3. **Использование несуществующего или заблокированного email**

---

## ✅ Решение 1: Verify Sender в SendGrid (Рекомендуется)

### Шаг 1: Зайдите в SendGrid Dashboard

1. Откройте [SendGrid Dashboard](https://app.sendgrid.com/)
2. Войдите в свой аккаунт

### Шаг 2: Verify Single Sender

1. Перейдите в **Settings** → **Sender Authentication**
2. Нажмите **"Verify a Single Sender"**
3. Заполните форму:
   - **From Email Address:** `noreply@jamikifund.com` (или ваш email)
   - **From Name:** `JamikiFund`
   - **Reply To:** `noreply@jamikifund.com`
   - **Company Address:** Ваш адрес
   - **City:** Ваш город
   - **State:** Ваш регион
   - **Country:** Ваша страна
   - **Zip Code:** Ваш почтовый индекс
4. Нажмите **"Create"**

### Шаг 3: Подтвердите email

1. SendGrid отправит письмо на указанный email
2. Откройте письмо и нажмите на ссылку подтверждения
3. После подтверждения sender будет verified

### Шаг 4: Обновите FROM_EMAIL в Railway

В Railway Dashboard → Variables установите:
```
FROM_EMAIL=noreply@jamikifund.com  # Тот же email, который вы verified
```

---

## ✅ Решение 2: Использовать SendGrid Sandbox (Для тестирования)

Если вы хотите быстро протестировать без верификации:

1. В SendGrid Dashboard → **Settings** → **Sender Authentication**
2. Найдите **Sandbox Mode** (должен быть включен по умолчанию)
3. Используйте sandbox email в `FROM_EMAIL`:
   ```
   FROM_EMAIL=noreply@your-sandbox-domain.sendgrid.net
   ```
   Или используйте любой email, но письма будут отправляться только на verified адреса.

**Важно:** В sandbox mode письма отправляются только на адреса, которые вы verified в SendGrid.

---

## ✅ Решение 3: Проверить права API ключа

1. В SendGrid Dashboard → **Settings** → **API Keys**
2. Найдите ваш API ключ
3. Убедитесь, что у него есть права **"Mail Send"**
4. Если нет - создайте новый API ключ с полными правами или правами на отправку email

---

## 📋 Проверка текущих настроек

В Railway Dashboard → Variables проверьте:

```
EMAIL_ENABLED=true
SMTP_PASSWORD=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
FROM_EMAIL=noreply@jamikifund.com  ← Должен быть verified в SendGrid!
FROM_NAME=JamikiFund
```

---

## 🧪 Тестирование после настройки

1. **Verify sender** в SendGrid (см. выше)
2. **Обновите FROM_EMAIL** в Railway (если нужно)
3. **Попробуйте восстановить пароль** через приложение
4. **Проверьте логи Railway:**
   ```
   INFO:email_service:Email sent successfully to ... (status: 202)
   ```

---

## 🔍 Проверка в SendGrid Dashboard

После попытки отправки:

1. Зайдите в **Activity** → **Email Activity**
2. Там будут записи о всех попытках отправки
3. Если есть ошибки, они будут показаны с деталями

---

## ⚠️ Важно

- **FROM_EMAIL должен быть verified** в SendGrid перед отправкой
- **Sandbox mode** позволяет отправлять только на verified адреса
- **API ключ** должен иметь права "Mail Send"

---

## 📞 Если проблема не решается

1. Проверьте, что sender verified в SendGrid
2. Проверьте права API ключа
3. Проверьте Activity в SendGrid Dashboard для деталей ошибки
4. Попробуйте создать новый API ключ с полными правами

---

**После verification sender в SendGrid, ошибка 403 должна исчезнуть!** 🎉
