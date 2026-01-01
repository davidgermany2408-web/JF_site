# 🚀 Улучшения для Production

## 📋 Быстрый старт

### 1. Установка дополнительных зависимостей

```bash
cd backend
pip install slowapi python-multipart
```

Добавьте в `requirements.txt`:
```
slowapi==0.1.9
python-multipart==0.0.6
```

### 2. Обновление main.py

Добавьте в начало `main.py`:

```python
import logging
from config import config
from middleware import RateLimitMiddleware, LoggingMiddleware, SecurityHeadersMiddleware
from exceptions import validation_exception_handler, database_exception_handler, general_exception_handler
from sqlalchemy.exc import SQLAlchemyError

# Настройка логирования
logging.basicConfig(
    level=getattr(logging, config.LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(config.LOG_FILE),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Валидация конфигурации
config.validate()
```

Обновите создание приложения:

```python
app = FastAPI(title="JamikiFund Backend", version="0.1.0")

# Добавьте middleware
app.add_middleware(SecurityHeadersMiddleware)
app.add_middleware(LoggingMiddleware)
app.add_middleware(
    RateLimitMiddleware,
    requests_per_minute=config.RATE_LIMIT_PER_MINUTE,
    requests_per_hour=config.RATE_LIMIT_PER_HOUR
)

# Обновите CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=config.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "PATCH"],
    allow_headers=["*"],
)

# Добавьте обработчики исключений
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(SQLAlchemyError, database_exception_handler)
app.add_exception_handler(Exception, general_exception_handler)
```

### 3. Улучшение health check

Обновите `/health` endpoint:

```python
@app.get("/health")
async def health(db: Session = Depends(get_db)):
    """Health check с проверкой БД и Redis"""
    checks = {
        "status": "healthy",
        "service": "jamiki-fund-backend",
        "database": "unknown",
        "redis": "unknown"
    }
    
    # Проверка БД
    try:
        db.execute("SELECT 1")
        checks["database"] = "connected"
    except Exception as e:
        logger.error(f"Database health check failed: {e}")
        checks["database"] = "disconnected"
        checks["status"] = "unhealthy"
    
    # Проверка Redis
    if cache_service and cache_service.enabled:
        try:
            cache_service.client.ping()
            checks["redis"] = "connected"
        except Exception as e:
            logger.warning(f"Redis health check failed: {e}")
            checks["redis"] = "disconnected"
    else:
        checks["redis"] = "disabled"
    
    status_code = 200 if checks["status"] == "healthy" else 503
    return JSONResponse(content=checks, status_code=status_code)
```

### 4. Валидация файлов

Обновите эндпоинты загрузки файлов:

```python
from config import config
import aiofiles

@app.post("/api/v1/upload/image")
async def upload_image(file: UploadFile = File(...)):
    """Загрузка изображения с валидацией"""
    # Проверка типа файла
    file_ext = Path(file.filename).suffix.lower().lstrip('.')
    if file_ext not in config.ALLOWED_IMAGE_TYPES:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type. Allowed: {', '.join(config.ALLOWED_IMAGE_TYPES)}"
        )
    
    # Проверка размера файла
    content = await file.read()
    size_mb = len(content) / (1024 * 1024)
    if size_mb > config.MAX_UPLOAD_SIZE_MB:
        raise HTTPException(
            status_code=400,
            detail=f"File too large. Maximum size: {config.MAX_UPLOAD_SIZE_MB}MB"
        )
    
    # Сохранение файла
    file_id = str(uuid.uuid4())
    file_path = UPLOAD_DIR / "images" / f"{file_id}.{file_ext}"
    
    async with aiofiles.open(file_path, "wb") as f:
        await f.write(content)
    
    file_url = f"/uploads/images/{file_id}.{file_ext}"
    return {"url": file_url, "filename": file.filename}
```

### 5. Настройка Alembic для миграций

```bash
cd backend
alembic init alembic
```

Обновите `alembic/env.py`:

```python
from database import Base
from models_db import UserDB, ProjectDB, CommentDB, DonationDB, LikeDB, SessionDB

target_metadata = Base.metadata
```

Создайте первую миграцию:

```bash
alembic revision --autogenerate -m "Initial migration"
alembic upgrade head
```

### 6. Environment Variables в Railway

В Railway добавьте следующие переменные окружения:

```
DATABASE_URL=${{PostgreSQL.DATABASE_URL}}
REDIS_URL=${{Redis.REDIS_URL}}
JWT_SECRET_KEY=<сгенерируйте случайный ключ>
ALLOWED_ORIGINS=https://yourdomain.com,https://www.yourdomain.com
ENVIRONMENT=production
DEBUG=False
LOG_LEVEL=INFO
```

---

## 🔐 Безопасность

### Генерация JWT_SECRET_KEY

```python
import secrets
print(secrets.token_urlsafe(32))
```

### Проверка безопасности

1. ✅ HTTPS (Railway автоматически)
2. ✅ CORS ограничения
3. ✅ Rate limiting
4. ✅ Security headers
5. ✅ Валидация входных данных
6. ✅ Обработка ошибок

---

## 📊 Мониторинг

### Логирование

Логи сохраняются в `logs/app.log` и выводятся в консоль.

### Метрики

Для мониторинга метрик можно использовать:
- Prometheus + Grafana
- Datadog
- New Relic

---

## 🧪 Тестирование

### Unit Tests

Создайте `tests/test_main.py`:

```python
import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
```

Запуск:
```bash
pytest tests/
```

---

## 📝 Дополнительные рекомендации

1. **Бэкапы БД**: Настройте автоматические бэкапы PostgreSQL
2. **CDN**: Используйте CDN для статических файлов
3. **Load Balancer**: Для высокой нагрузки используйте load balancer
4. **Monitoring**: Интегрируйте Sentry для отслеживания ошибок
5. **Documentation**: Обновите API документацию в `/docs`

---

## ✅ Чеклист перед деплоем

- [ ] Все environment variables настроены
- [ ] CORS ограничен разрешенными доменами
- [ ] Rate limiting включен
- [ ] Логирование настроено
- [ ] Health checks работают
- [ ] Миграции БД применены
- [ ] Тесты пройдены
- [ ] Бэкапы настроены
- [ ] HTTPS включен
- [ ] Security headers добавлены

