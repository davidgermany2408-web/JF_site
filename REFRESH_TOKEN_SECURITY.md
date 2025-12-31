# Безопасная система Refresh Token

## Обзор изменений

Реализована безопасная система аутентификации с использованием Refresh Token вместо простого device_id.

## Ключевые изменения

### 1. Хеширование Refresh Token

**Было:** SHA-256 хеширование
```python
def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()
```

**Стало:** bcrypt хеширование (более безопасное)
```python
def hash_token(token: str) -> str:
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(token.encode('utf-8'), salt)
    return hashed.decode('utf-8')
```

### 2. Отправка Refresh Token в HTTP-Only Cookie

**Было:** Refresh token в теле ответа
```json
{
  "user": {...},
  "accessToken": "...",
  "refreshToken": "...",  // ❌ Небезопасно
  "expiresAt": "..."
}
```

**Стало:** Refresh token ТОЛЬКО в HTTP-Only cookie
```python
response.set_cookie(
    key="refresh_token",
    value=refresh_token,
    httponly=True,        # ✅ Недоступен для JavaScript
    secure=False,         # В продакшене True (HTTPS)
    samesite="strict",    # ✅ Защита от CSRF
    max_age=30 * 24 * 60 * 60,  # 30 дней
)
```

### 3. Обновление Access Token

**Эндпоинт:** `POST /api/v1/auth/refresh`

**Приоритет получения refresh token:**
1. Из HTTP-Only cookie (безопаснее)
2. Из тела запроса (для обратной совместимости)

```python
@app.post("/api/v1/auth/refresh")
async def refresh_token(
    refresh_token: Optional[str] = Cookie(None, alias="refresh_token"),
    payload: Optional[RefreshTokenRequest] = None,
):
    # Приоритет: cookie, затем тело запроса
    token = refresh_token or (payload.refreshToken if payload else None)
```

### 4. Автоматический вход

**Эндпоинт:** `GET /api/v1/auth/session`

**Приоритет:**
1. Refresh token из cookie (безопасный "билет")
2. Device ID для обратной совместимости

```python
@app.get("/api/v1/auth/session")
async def get_session(
    refresh_token: Optional[str] = Cookie(None, alias="refresh_token"),
    device_id: Optional[str] = Cookie(None),
):
    # 1. Пробуем по refresh_token
    if refresh_token:
        session = get_session_by_refresh_token(refresh_token)
    # 2. Если нет, пробуем по device_id
    if not session and device_id:
        session = get_session_by_device(device_id)
```

### 5. Информация об устройстве

При создании сессии сохраняется:
- User-Agent (браузер/приложение)
- Дополнительная информация об устройстве (X-Device-Info)
- Комбинированная информация: `"{user_agent} | {device_info}"`

### 6. Управление сессиями

**Эндпоинт:** `GET /api/v1/auth/devices`

Возвращает список активных сессий с:
- `session_id` - для удаления сессии
- `device_info` - информация об устройстве
- `created_at` - дата создания
- `last_active` - последняя активность
- `expires_at` - срок истечения

**Удаление сессии:** `DELETE /api/v1/auth/devices/{session_id}`

**Завершение всех сессий:** `POST /api/v1/auth/logout-all`

## UI изменения

### Экран "Безопасность"

- Переименован из "Активные устройства" в "Безопасность"
- Отображает список всех активных сессий
- Показывает информацию об устройстве (user agent)
- Позволяет завершить любую сессию
- Показывает текущее устройство
- Кнопка "Завершить все сессии"

### Пункт меню в профиле

- Иконка: `Icons.security`
- Название: "Безопасность"
- Подзаголовок: "Активные сессии"

## Безопасность

### ✅ Реализовано:

1. **Refresh Token в HTTP-Only cookie**
   - Недоступен для JavaScript (защита от XSS)
   - SameSite=strict (защита от CSRF)
   - Secure flag (в продакшене)

2. **bcrypt хеширование**
   - Более безопасное, чем SHA-256
   - Соль генерируется автоматически

3. **Информация об устройстве**
   - User-Agent сохраняется
   - Помогает идентифицировать устройства

4. **Управление сессиями**
   - Пользователь может видеть все активные сессии
   - Может завершить любую сессию
   - Может завершить все сессии

### ⚠️ Для продакшена:

1. Установить `secure=True` в cookies (требует HTTPS)
2. Использовать переменные окружения для `JWT_SECRET_KEY`
3. Настроить CORS правильно (не `allow_origins=["*"]`)
4. Добавить rate limiting для эндпоинтов аутентификации

## Пример использования (React/Web)

```javascript
// Автоматический вход при загрузке
const checkAuth = async () => {
  // Cookies отправляются автоматически
  const res = await fetch('/api/v1/auth/session', {
    credentials: 'include'
  });
  
  if (res.ok) {
    const { user, accessToken } = await res.json();
    setAuth({ user, token: accessToken });
  }
};

// Обновление токена
const refreshToken = async () => {
  const res = await fetch('/api/v1/auth/refresh', {
    method: 'POST',
    credentials: 'include'  // Отправляет refresh_token cookie
  });
  
  if (res.ok) {
    const { accessToken } = await res.json();
    setAuth(prev => ({ ...prev, token: accessToken }));
  }
};
```

## Пример использования (Flutter/Mobile)

Flutter не может напрямую работать с HTTP-Only cookies, поэтому:
- Для мобильных приложений используется device_id в заголовке
- Refresh token также можно передать в теле запроса (для обратной совместимости)
- В будущем можно использовать cookie_jar для работы с cookies

## Миграция

Старые сессии с SHA-256 хешами будут работать до истечения (30 дней).
Новые сессии используют bcrypt хеширование.


