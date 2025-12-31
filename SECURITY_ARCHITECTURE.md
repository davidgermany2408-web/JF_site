# Архитектура безопасности аутентификации

## Обзор

Реализована безопасная система аутентификации с использованием:
- **JWT access tokens** (15 минут) - хранятся только в памяти клиента
- **Refresh tokens** (30 дней) - хранятся в БД в хешированном виде
- **Device ID** - в httpOnly cookie для автоматического входа

## Безопасность

### ✅ Правильная реализация:

1. **Access token (JWT)**:
   - Генерируется на сервере, но НЕ хранится
   - Передается клиенту в теле ответа
   - Хранится только в памяти клиента (React state, Flutter memory)
   - Срок жизни: 15 минут
   - Подписан секретным ключом

2. **Refresh token**:
   - Случайная строка (32 байта)
   - Хранится в БД в хешированном виде (SHA-256)
   - Срок жизни: 30 дней
   - Используется для обновления access token

3. **Device ID**:
   - Уникальный идентификатор устройства
   - Хранится в httpOnly cookie
   - Используется для автоматического входа
   - Срок жизни: 30 дней

## Эндпоинты

### POST /api/v1/auth/register
Регистрация нового пользователя.

**Request:**
```json
{
  "email": "user@example.com",
  "password": "password123",
  "name": "User Name"
}
```

**Response:**
```json
{
  "user": {...},
  "accessToken": "eyJ...",
  "refreshToken": "abc123...",
  "expiresAt": "2024-01-01T12:15:00Z"
}
```

**Cookie:** `device_id` (httpOnly, Secure, SameSite=lax)

### POST /api/v1/auth/login
Вход пользователя.

**Request:**
```json
{
  "email": "user@example.com",
  "password": "password123"
}
```

**Response:** Аналогично register

### GET /api/v1/auth/session
Автоматический вход по device_id cookie.

**Headers:** Cookie: device_id=...

**Response:**
```json
{
  "user": {...},
  "accessToken": "eyJ...",
  "expiresAt": "2024-01-01T12:15:00Z"
}
```

### GET /api/v1/auth/me
Получить информацию о текущем пользователе (требует JWT).

**Headers:** Authorization: Bearer <accessToken>

**Response:**
```json
{
  "id": "...",
  "email": "...",
  "name": "..."
}
```

### POST /api/v1/auth/refresh
Обновить access token по refresh token.

**Request:**
```json
{
  "refreshToken": "abc123..."
}
```

**Response:**
```json
{
  "accessToken": "eyJ...",
  "expiresAt": "2024-01-01T12:15:00Z"
}
```

### POST /api/v1/auth/logout
Выход из текущего устройства.

**Headers:** Cookie: device_id=...

**Response:**
```json
{
  "success": true,
  "message": "Logged out successfully"
}
```

### POST /api/v1/auth/logout-all
Выход из всех устройств.

**Headers:** Authorization: Bearer <accessToken>

**Response:**
```json
{
  "success": true,
  "message": "Logged out from 3 devices"
}
```

### GET /api/v1/auth/devices
Список активных устройств.

**Headers:** Authorization: Bearer <accessToken>

**Response:**
```json
{
  "devices": [
    {
      "device_id": "...",
      "device_info": "Android 13",
      "created_at": "...",
      "last_active": "...",
      "expires_at": "..."
    }
  ]
}
```

### DELETE /api/v1/auth/devices/{device_id}
Удалить устройство.

**Headers:** Authorization: Bearer <accessToken>

**Response:**
```json
{
  "success": true,
  "message": "Device session deleted"
}
```

## Middleware аутентификации

```python
async def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    device_id: Optional[str] = Cookie(None),
) -> User:
    """
    1. Проверяет JWT access token из Authorization header
    2. Если нет - проверяет device_id cookie и ищет активную сессию
    3. Если сессия есть - возвращает пользователя
    """
```

## Структура БД (in-memory)

```python
class Session(BaseModel):
    id: str
    user_id: str
    device_id: str
    refresh_token_hash: str  # ТОЛЬКО refresh token
    created_at: datetime
    last_active: datetime
    expires_at: datetime
    device_info: Optional[str] = None
    is_active: bool = True
```

**Важно:** Access token НЕ хранится в БД!

## Пример использования (React)

См. `examples/react_auth_example.js`


