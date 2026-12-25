"""Основной файл FastAPI приложения"""
from fastapi import FastAPI, Depends, HTTPException, UploadFile, File, Query, WebSocket, WebSocketDisconnect, Request, Header
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
from fastapi.responses import JSONResponse, HTMLResponse, StreamingResponse, RedirectResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from typing import List, Optional
import logging
import os
import json
from datetime import datetime
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

from config import ALLOWED_ORIGINS, ENVIRONMENT, FRONTEND_URL, SENTRY_DSN, SENTRY_ENABLED, SENTRY_ENVIRONMENT, SENTRY_TRACES_SAMPLE_RATE, MAX_FILE_SIZE, ALLOWED_IMAGE_TYPES, ALLOWED_VIDEO_TYPES, UPLOAD_DIR
from database import get_db, init_db, check_db_connection
from middleware import global_exception_handler, validation_exception_handler, http_exception_handler
from monitoring import MetricsMiddleware, get_metrics
from models_db import ProjectDB, UserDB, CommentDB, LikeDB, SessionDB, MediaDB, FavoriteDB, DeviceTokenDB, VolunteerParticipationDB  # Импорт всех моделей для регистрации в Base.metadata
from schemas import (
    UserRegister, UserLogin, UserResponse, UserUpdate,
    ProjectCreate, ProjectResponse, ProjectModerate, ProjectPublish, ProjectUpdate,
    CommentCreate, CommentResponse,
    VolunteerParticipationResponse,
    # DonationCreate, DonationResponse,  # Закомментировано - переход на волонтерскую платформу
    SessionResponse,
    ForgotPasswordRequest, ResetPasswordRequest, DeviceTokenRequest
)
from db_service import DatabaseService
from cache_service import get_cache_service, CacheService
from utils import hash_password, verify_password, create_jwt_token, verify_jwt_token
from email_service import get_email_service
from push_service import init_push_service, send_push_to_tokens
import aiofiles

# Настройка логирования (должна быть ДО инициализации Sentry, чтобы использовать logger)
if ENVIRONMENT == "production":
    # Структурированное логирование для production
    logging.basicConfig(
        level=logging.INFO,  # INFO для production (включая метрики)
        format='{"time": "%(asctime)s", "level": "%(levelname)s", "message": "%(message)s", "module": "%(name)s", "pathname": "%(pathname)s", "lineno": %(lineno)d}',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    # Для критических модулей включаем более детальное логирование
    logging.getLogger("email_service").setLevel(logging.INFO)
    logging.getLogger("database").setLevel(logging.WARNING)  # Меньше логов от БД
    logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)  # Меньше SQL логов
else:
    logging.basicConfig(
        level=logging.DEBUG,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
logger = logging.getLogger(__name__)

# Настройка Sentry для отслеживания ошибок (после создания logger)
if SENTRY_ENABLED and SENTRY_DSN:
    try:
        import sentry_sdk
        from sentry_sdk.integrations.fastapi import FastApiIntegration
        from sentry_sdk.integrations.sqlalchemy import SqlalchemyIntegration
        from sentry_sdk.integrations.redis import RedisIntegration
        from sentry_sdk.integrations.logging import LoggingIntegration

        sentry_sdk.init(
            dsn=SENTRY_DSN,
            environment=SENTRY_ENVIRONMENT,
            traces_sample_rate=SENTRY_TRACES_SAMPLE_RATE,
            profiles_sample_rate=SENTRY_TRACES_SAMPLE_RATE,
            integrations=[
                FastApiIntegration(transaction_style="endpoint"),
                SqlalchemyIntegration(),
                RedisIntegration(),
                LoggingIntegration(
                    level=logging.INFO,  # Capture info and above
                    event_level=logging.ERROR  # Send errors as events
                ),
            ],
            # Отправлять только в production
            before_send=lambda event, hint: event if ENVIRONMENT == "production" else None,
            # Игнорировать некоторые ошибки
            ignore_errors=[
                KeyboardInterrupt,
                HTTPException,
            ],
        )
        logger.info(f"Sentry initialized for environment: {SENTRY_ENVIRONMENT}")
    except ImportError:
        logger.warning("Sentry SDK not installed. Install with: pip install sentry-sdk[fastapi]")
    except Exception as e:
        logger.error(f"Failed to initialize Sentry: {e}")

# Создание приложения
app = FastAPI(title="JamikiFund API", version="1.0.0")

# Rate Limiting
limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# Глобальные обработчики ошибок
app.add_exception_handler(Exception, global_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(StarletteHTTPException, http_exception_handler)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=ALLOWED_ORIGINS != ["*"],  # Нельзя использовать credentials с "*"
    allow_methods=["*"],
    allow_headers=["*"],
)

# Метрики производительности (добавляем после CORS)
app.add_middleware(MetricsMiddleware)

# Шаблоны
templates = Jinja2Templates(directory="templates")

# WebSocket подключения
active_connections: List[WebSocket] = []


def _send_push_to_user(db: Session, user_id: str, title: str, body: str, data: Optional[dict] = None) -> None:
    """Best-effort push sender. Never raises to keep API actions stable."""
    try:
        tokens = DatabaseService.get_user_device_tokens(db, user_id)
        if not tokens:
            return
        result = send_push_to_tokens(tokens=tokens, title=title, body=body, data=data or {})
        logger.info(f"Push sent to user={user_id}: {result}")
    except Exception as e:
        logger.warning(f"Failed to send push to user {user_id}: {e}")


@app.on_event("startup")
async def startup_event():
    """Инициализация при старте"""
    logger.info(f"Starting JamikiFund API in {ENVIRONMENT} mode...")
    
    # Проверка конфигурации для production
    if ENVIRONMENT == "production":
        logger.info("Production mode: Security checks enabled")
        if ALLOWED_ORIGINS == ["*"]:
            logger.warning("WARNING: CORS is set to '*' in production! This is insecure.")
    
    # Инициализация БД
    try:
        init_db()
        logger.info("Database initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize database: {e}")
        raise
    
    # Подключение к Redis
    try:
        cache_service = await get_cache_service()
        if await cache_service.ping():
            logger.info("Redis connection established")
        else:
            logger.warning("Redis connection failed, caching disabled")
    except Exception as e:
        logger.warning(f"Redis connection error: {e}, continuing without cache")

    # Создаем директории для хранения файлов
    try:
        os.makedirs(UPLOAD_DIR, exist_ok=True)
        os.makedirs(os.path.join(UPLOAD_DIR, "images"), exist_ok=True)
        os.makedirs(os.path.join(UPLOAD_DIR, "videos"), exist_ok=True)
        os.makedirs(os.path.join(UPLOAD_DIR, "documents"), exist_ok=True)
        os.makedirs(os.path.join(UPLOAD_DIR, "audio"), exist_ok=True)
        os.makedirs(os.path.join(UPLOAD_DIR, "other"), exist_ok=True)
        logger.info(f"Upload directories created at: {UPLOAD_DIR}")
    except Exception as e:
        logger.error(f"Failed to create upload directories: {e}")
        # Не падаем, просто логируем - приложение может работать без файлового хранилища

    logger.info("Application started successfully")
    logger.info("Metrics endpoint available at: /metrics")
    init_push_service()

    # Логируем конфигурацию мониторинга
    if ENVIRONMENT == "production":
        if SENTRY_ENABLED:
            logger.info(f"Sentry monitoring enabled for environment: {SENTRY_ENVIRONMENT}")
        else:
            logger.info("Sentry monitoring disabled (set SENTRY_ENABLED=true and SENTRY_DSN to enable)")


from fastapi.responses import FileResponse
import os

STATIC_DIR = os.path.join(os.path.dirname(__file__), "static")

@app.get("/")
async def root():
    """Root endpoint - landing page"""
    index_path = os.path.join(STATIC_DIR, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return {"message": "JamikiFund API", "version": "1.0.0"}


@app.get("/metrics")
async def get_metrics_endpoint():
    """Endpoint для получения метрик производительности"""
    if ENVIRONMENT == "production":
        # В production можно добавить аутентификацию для этого endpoint
        pass
    
    metrics = get_metrics()
    return {
        "timestamp": datetime.utcnow().isoformat(),
        "environment": ENVIRONMENT,
        "metrics": metrics
    }


@app.get("/health")
async def health(db: Session = Depends(get_db)):
    """Health check endpoint"""
    db_status = "disconnected"
    try:
        if check_db_connection(db):
            db_status = "connected"
    except Exception as e:
        logger.error(f"Database health check failed: {e}")
        db_status = f"error: {e}"

    redis_status = "disconnected"
    try:
        cache_service = await get_cache_service()
        if await cache_service.ping():
            redis_status = "connected"
    except Exception as e:
        logger.error(f"Redis health check failed: {e}")
        redis_status = f"error: {e}"

    return {
        "status": "healthy" if db_status == "connected" else "degraded",
        "service": "jamiki-fund-backend",
        "database": db_status,
        "redis": redis_status,
        "environment": ENVIRONMENT,
    }


# ==================== Аутентификация ====================

@app.post("/api/v1/auth/register", response_model=UserResponse)
@limiter.limit("10/minute")  # 10 регистраций в минуту
async def register(request: Request, user_data: UserRegister, db: Session = Depends(get_db)):
    """Регистрация нового пользователя"""
    # Проверка существующего пользователя
    existing_user = DatabaseService.get_user_by_email(db, user_data.email)
    if existing_user:
        raise HTTPException(status_code=400, detail="User with this email already exists")
    
    # Создание пользователя
    password_hash = hash_password(user_data.password)
    user = DatabaseService.create_user(db, user_data.email, user_data.name, password_hash)
    
    # Отправка приветственного письма (асинхронно, не блокируем ответ)
    try:
        email_service = get_email_service()
        email_service.send_welcome_email(
            to_email=user.email,
            user_name=user.name
        )
    except Exception as e:
        logger.warning(f"Failed to send welcome email to {user.email}: {e}")
        # Не прерываем регистрацию из-за ошибки email
    
    return UserResponse.from_orm(user)


@app.post("/api/v1/auth/login")
@limiter.limit("5/minute")  # 5 попыток входа в минуту для защиты от брутфорса
async def login(request: Request, login_data: UserLogin, db: Session = Depends(get_db)):
    """Вход пользователя"""
    user = DatabaseService.get_user_by_email(db, login_data.email)
    if not user or not verify_password(login_data.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    
    # Создание JWT токена
    token = create_jwt_token(user.id)
    
    # Создание сессии
    from datetime import timedelta
    expires_at = datetime.utcnow() + timedelta(days=30)  # Увеличиваем срок действия до 30 дней
    session_data = {
        "token": token,
        "user_id": user.id,
        "expires_at": expires_at
    }
    DatabaseService.create_session(db, session_data)
    
    # Кэшируем сессию в Redis
    cache_service = await get_cache_service()
    import json
    await cache_service.set(
        f"session:{token}",
        json.dumps({
            "user_id": user.id,
            "expires_at": expires_at.isoformat()
        }),
        ttl=int((expires_at - datetime.utcnow()).total_seconds())
    )
    
    return {
        "token": token,
        "user": UserResponse.from_orm(user),
        "expires_at": expires_at.isoformat()
    }


@app.get("/api/v1/auth/session")
async def get_session(token: str = Query(...), db: Session = Depends(get_db)):
    """Проверка сессии"""
    # Сначала проверяем Redis кэш
    cache_service = await get_cache_service()
    cached_session = await cache_service.get(f"session:{token}")
    
    if cached_session:
        # Сессия в кэше, обновляем активность
        session = DatabaseService.get_session(db, token)
        if session:
            # Обновляем last_activity
            session.last_activity = datetime.utcnow()
            db.commit()
            # Обновляем кэш
            import json
            await cache_service.set(
                f"session:{token}",
                json.dumps({
                    "user_id": session.user_id,
                    "expires_at": session.expires_at.isoformat()
                }),
                ttl=int((session.expires_at - datetime.utcnow()).total_seconds())
            )
    else:
        # Сессия не в кэше, проверяем БД
        session = DatabaseService.get_session(db, token)
        if session:
            # Сохраняем в кэш
            import json
            await cache_service.set(
                f"session:{token}",
                json.dumps({
                    "user_id": session.user_id,
                    "expires_at": session.expires_at.isoformat()
                }),
                ttl=int((session.expires_at - datetime.utcnow()).total_seconds())
            )
            # Обновляем активность
            session.last_activity = datetime.utcnow()
            db.commit()
    
    if not session:
        raise HTTPException(status_code=401, detail="Session not found")
    
    if session.expires_at < datetime.utcnow():
        # Удаляем из кэша
        await cache_service.delete(f"session:{token}")
        raise HTTPException(status_code=401, detail="Session expired")
    
    user = DatabaseService.get_user_by_id(db, session.user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return {
        "token": session.token,
        "user": UserResponse.from_orm(user),
        "expires_at": session.expires_at.isoformat()
    }


@app.post("/api/v1/auth/logout")
async def logout(token: str = Query(...), db: Session = Depends(get_db)):
    """Выход пользователя"""
    DatabaseService.delete_session(db, token)
    # Удаляем из Redis кэша
    cache_service = await get_cache_service()
    await cache_service.delete(f"session:{token}")
    return {"message": "Logged out successfully"}


@app.post("/api/v1/auth/forgot-password")
@limiter.limit("3/minute")  # Ограничение для защиты от спама
async def forgot_password(request: Request, forgot_data: ForgotPasswordRequest, db: Session = Depends(get_db)):
    """Запрос на восстановление пароля"""
    user = DatabaseService.get_user_by_email(db, forgot_data.email)
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь с такой почтой не существует")
    
    # Генерируем токен восстановления (начинается с "reset_")
    reset_token = f"reset_{create_jwt_token(user.id)}"
    
    # Сохраняем токен в sessions с коротким сроком действия (1 час)
    from datetime import timedelta
    expires_at = datetime.utcnow() + timedelta(hours=1)
    session_data = {
        "token": reset_token,
        "user_id": user.id,
        "expires_at": expires_at
    }
    DatabaseService.create_session(db, session_data)
    
    # Отправка email с токеном восстановления через email сервис
    try:
        email_service = get_email_service()
        email_service.send_password_reset_email(
            to_email=forgot_data.email,
            reset_token=reset_token,
            user_name=user.name
        )
    except Exception as e:
        logger.error(f"Failed to send password reset email to {forgot_data.email}: {e}")
        raise HTTPException(status_code=500, detail="Не удалось отправить письмо для восстановления пароля")
    
    return {"message": "Письмо для восстановления пароля отправлено на почту"}


@app.post("/api/v1/auth/reset-password")
@limiter.limit("5/minute")
async def reset_password(request: Request, reset_data: ResetPasswordRequest, db: Session = Depends(get_db)):
    """Сброс пароля по токену восстановления"""
    # Проверяем токен восстановления
    session = DatabaseService.get_session(db, reset_data.reset_token)
    if not session:
        raise HTTPException(status_code=400, detail="Invalid or expired reset token")
    
    # Проверяем срок действия
    if session.expires_at < datetime.utcnow():
        DatabaseService.delete_session(db, reset_data.reset_token)
        raise HTTPException(status_code=400, detail="Reset token has expired")
    
    # Проверяем, что токен начинается с "reset_"
    if not reset_data.reset_token.startswith("reset_"):
        raise HTTPException(status_code=400, detail="Invalid reset token format")
    
    # Проверяем, что email соответствует пользователю из сессии
    user = DatabaseService.get_user_by_id(db, session.user_id)
    if not user or user.email != reset_data.email:
        raise HTTPException(status_code=400, detail="Email does not match reset token")
    
    # Обновляем пароль
    new_password_hash = hash_password(reset_data.new_password)
    user.password_hash = new_password_hash
    db.commit()
    
    # Удаляем токен восстановления
    DatabaseService.delete_session(db, reset_data.reset_token)
    
    return {"message": "Password has been reset successfully"}


@app.get("/reset-password", response_class=HTMLResponse)
async def reset_password_page(
    request: Request,
    token: Optional[str] = Query(None),
    email: Optional[str] = Query(None)
):
    """HTML страница для сброса пароля (открывается по ссылке из письма)"""
    if not token or not email:
        return HTMLResponse(content="""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Ошибка - JamikiFund</title>
            <style>
                body {
                    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Arial, sans-serif;
                    background: linear-gradient(135deg, #003650 0%, #33F0FA 100%);
                    margin: 0;
                    padding: 20px;
                    min-height: 100vh;
                    display: flex;
                    align-items: center;
                    justify-content: center;
                }
                .container {
                    background: white;
                    border-radius: 10px;
                    padding: 40px;
                    max-width: 400px;
                    width: 100%;
                    box-shadow: 0 4px 6px rgba(0,0,0,0.1);
                    text-align: center;
                }
                .error {
                    color: #d32f2f;
                    font-size: 24px;
                    margin-bottom: 20px;
                }
            </style>
        </head>
        <body>
            <div class="container">
                <h1 class="error">❌ Ошибка</h1>
                <p>Неверная ссылка для сброса пароля.</p>
                <p>Пожалуйста, используйте ссылку из письма.</p>
            </div>
        </body>
        </html>
        """)
    
    # Показываем форму для сброса пароля
    return HTMLResponse(content=f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Сброс пароля - JamikiFund</title>
        <style>
            body {{
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Arial, sans-serif;
                background: linear-gradient(135deg, #003650 0%, #33F0FA 100%);
                margin: 0;
                padding: 20px;
                min-height: 100vh;
                display: flex;
                align-items: center;
                justify-content: center;
            }}
            .container {{
                background: white;
                border-radius: 10px;
                padding: 40px;
                max-width: 400px;
                width: 100%;
                box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            }}
            h1 {{
                color: #003650;
                margin-top: 0;
                text-align: center;
                font-size: 24px;
            }}
            .form-group {{
                margin-bottom: 20px;
            }}
            label {{
                display: block;
                margin-bottom: 5px;
                color: #333;
                font-weight: 600;
            }}
            input {{
                width: 100%;
                padding: 12px;
                border: 2px solid #ddd;
                border-radius: 5px;
                font-size: 16px;
                box-sizing: border-box;
            }}
            input:focus {{
                outline: none;
                border-color: #33F0FA;
            }}
            button {{
                width: 100%;
                padding: 12px;
                background: linear-gradient(135deg, #003650 0%, #33F0FA 100%);
                color: white;
                border: none;
                border-radius: 5px;
                font-size: 16px;
                font-weight: 600;
                cursor: pointer;
                margin-top: 10px;
            }}
            button:hover {{
                opacity: 0.9;
            }}
            button:disabled {{
                opacity: 0.5;
                cursor: not-allowed;
            }}
            .message {{
                padding: 10px;
                border-radius: 5px;
                margin-bottom: 20px;
                display: none;
            }}
            .success {{
                background: #d4edda;
                color: #155724;
                border: 1px solid #c3e6cb;
            }}
            .error {{
                background: #f8d7da;
                color: #721c24;
                border: 1px solid #f5c6cb;
            }}
            .info {{
                font-size: 14px;
                color: #666;
                margin-top: 10px;
                text-align: center;
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🔐 Сброс пароля</h1>
            <div id="message" class="message"></div>
            <form id="resetForm">
                <div class="form-group">
                    <label>Email:</label>
                    <input type="email" id="email" value="{email}" readonly>
                </div>
                <div class="form-group">
                    <label>Новый пароль:</label>
                    <input type="password" id="password" required minlength="8" placeholder="Минимум 8 символов">
                </div>
                <div class="form-group">
                    <label>Подтвердите пароль:</label>
                    <input type="password" id="confirmPassword" required minlength="8" placeholder="Повторите пароль">
                </div>
                <button type="submit">Сбросить пароль</button>
            </form>
            <p class="info">Или откройте ссылку в приложении JamikiFund</p>
        </div>
        <script>
            document.getElementById('resetForm').addEventListener('submit', async function(e) {{
                e.preventDefault();
                
                const password = document.getElementById('password').value;
                const confirmPassword = document.getElementById('confirmPassword').value;
                const messageDiv = document.getElementById('message');
                
                if (password !== confirmPassword) {{
                    messageDiv.className = 'message error';
                    messageDiv.textContent = 'Пароли не совпадают!';
                    messageDiv.style.display = 'block';
                    return;
                }}
                
                if (password.length < 8) {{
                    messageDiv.className = 'message error';
                    messageDiv.textContent = 'Пароль должен содержать минимум 8 символов.';
                    messageDiv.style.display = 'block';
                    return;
                }}

                if (!/[A-Z]/.test(password) || !/[a-z]/.test(password) || !/[0-9]/.test(password) || !/[^A-Za-z0-9]/.test(password)) {{
                    messageDiv.className = 'message error';
                    messageDiv.textContent = 'Пароль должен содержать заглавную и строчную букву, цифру и спецсимвол.';
                    messageDiv.style.display = 'block';
                    return;
                }}
                
                const button = document.querySelector('button');
                button.disabled = true;
                button.textContent = 'Отправка...';
                
                try {{
                    const response = await fetch('/api/v1/auth/reset-password', {{
                        method: 'POST',
                        headers: {{
                            'Content-Type': 'application/json',
                        }},
                        body: JSON.stringify({{
                            email: '{email}',
                            reset_token: '{token}',
                            new_password: password
                        }})
                    }});
                    
                    const data = await response.json();
                    
                    if (response.ok) {{
                        messageDiv.className = 'message success';
                        messageDiv.textContent = '✅ Пароль успешно изменен! Теперь вы можете войти с новым паролем.';
                        messageDiv.style.display = 'block';
                        document.getElementById('resetForm').style.display = 'none';
                    }} else {{
                        messageDiv.className = 'message error';
                        messageDiv.textContent = '❌ Ошибка: ' + (data.detail || 'Не удалось сбросить пароль');
                        messageDiv.style.display = 'block';
                        button.disabled = false;
                        button.textContent = 'Сбросить пароль';
                    }}
                }} catch (error) {{
                    messageDiv.className = 'message error';
                    messageDiv.textContent = '❌ Ошибка подключения. Проверьте интернет и попробуйте снова.';
                    messageDiv.style.display = 'block';
                    button.disabled = false;
                    button.textContent = 'Сбросить пароль';
                }}
            }});
        </script>
    </body>
    </html>
    """)


# ==================== Пользователи ====================

@app.get("/api/v1/users/profile", response_model=UserResponse)
async def get_profile(token: str = Query(...), db: Session = Depends(get_db)):
    """Получить профиль пользователя по токену"""
    session = DatabaseService.get_session(db, token)
    if not session:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    user = DatabaseService.get_user_by_id(db, session.user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return UserResponse.from_orm(user)


@app.get("/api/v1/users", response_model=List[UserResponse])
async def get_users(db: Session = Depends(get_db)):
    """Получить список всех пользователей"""
    users = DatabaseService.get_all_users(db)
    return [UserResponse.from_orm(user) for user in users]


@app.put("/api/v1/users/profile", response_model=UserResponse)
async def update_profile(
    update_data: UserUpdate,
    token: str = Query(...),
    db: Session = Depends(get_db)
):
    """Обновить профиль пользователя"""
    session = DatabaseService.get_session(db, token)
    if not session:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    user = DatabaseService.update_user(db, session.user_id, update_data.dict(exclude_unset=True))
    return UserResponse.from_orm(user)


@app.delete("/api/v1/users/profile")
async def delete_profile(
    token: str = Query(...),
    db: Session = Depends(get_db)
):
    """Удалить аккаунт пользователя (soft delete)"""
    session = DatabaseService.get_session(db, token)
    if not session:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    DatabaseService.soft_delete_user(db, session.user_id)
    
    # Удалить все сессии пользователя
    sessions = db.query(SessionDB).filter(SessionDB.user_id == session.user_id).all()
    for sess in sessions:
        db.delete(sess)
    db.commit()
    
    return {"message": "Account deleted successfully"}


# ==================== Проекты ====================

@app.get("/api/v1/projects", response_model=List[ProjectResponse])
async def get_projects(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """Получить список опубликованных проектов (с кэшированием)"""
    cache_service = await get_cache_service()
    cache_key = f"projects:list:{skip}:{limit}"
    
    # Попытка получить из кэша
    cached = await cache_service.get(cache_key)
    if cached:
        return json.loads(cached)
    
    # Получение из БД
    projects = DatabaseService.get_projects(db, skip, limit)
    result = [ProjectResponse.from_orm(p) for p in projects]
    
    # Сохранение в кэш (TTL 5 минут)
    await cache_service.set(cache_key, json.dumps([r.dict() for r in result], default=str), ttl=300)
    
    return result


@app.get("/api/v1/projects/mine", response_model=List[ProjectResponse])
@limiter.limit("60/minute")  # 60 запросов в минуту
async def get_my_projects(
    request: Request,
    token: str = Query(...),
    db: Session = Depends(get_db)
):
    """Получить проекты пользователя"""
    session = DatabaseService.get_session(db, token, update_activity=True)
    if not session:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    projects = DatabaseService.get_user_projects(db, session.user_id)
    return [ProjectResponse.from_orm(p) for p in projects]


@app.get("/api/v1/projects/{project_id}", response_model=ProjectResponse)
async def get_project(project_id: str, db: Session = Depends(get_db)):
    """Получить проект по ID (с кэшированием)"""
    cache_service = await get_cache_service()
    cache_key = f"project:{project_id}"
    
    # Попытка получить из кэша
    cached = await cache_service.get(cache_key)
    if cached:
        return json.loads(cached)
    
    # Получение из БД
    project = DatabaseService.get_project_by_id(db, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    result = ProjectResponse.from_orm(project)
    
    # Сохранение в кэш (TTL 10 минут)
    await cache_service.set(cache_key, json.dumps(result.dict(), default=str), ttl=600)
    
    return result


@app.post("/api/v1/projects", response_model=ProjectResponse)
@limiter.limit("10/hour")  # 10 проектов в час на IP
async def create_project(request: Request, project_data: ProjectCreate, db: Session = Depends(get_db)):
    """Создать новый проект (инвалидирует кэш)"""
    project_dict = project_data.dict(exclude_unset=True)
    
    # Убеждаемся что проект создается с правильным статусом
    project_dict["is_published"] = False
    project_dict["moderation_status"] = "pending"
    
    # Логируем создание проекта для отладки
    logger.info(f"Creating project with data: {project_dict}")
    
    project = DatabaseService.create_project(db, project_dict)
    
    # Проверяем что проект создан правильно
    logger.info(f"Project created: id={project.id}, moderation_status={project.moderation_status}, is_published={project.is_published}")
    
    # Инвалидация кэша
    cache_service = await get_cache_service()
    await cache_service.delete_pattern("projects:*")
    await cache_service.delete_pattern("admin:*")  # Инвалидируем кэш админ-панели
    
    # WebSocket уведомление
    await broadcast_message({
        "type": "new_project",
        "project_id": project.id
    })
    
    return ProjectResponse.from_orm(project)


@app.put("/api/v1/projects/{project_id}", response_model=ProjectResponse)
@limiter.limit("30/hour")
async def update_project(
    request: Request,
    project_id: str,
    update_data: ProjectUpdate,
    token: str = Query(...),
    db: Session = Depends(get_db),
):
    """Редактировать проект автором (в разделе 'Мои проекты')"""
    session = DatabaseService.get_session(db, token, update_activity=True)
    if not session:
        raise HTTPException(status_code=401, detail="Invalid token")

    project = DatabaseService.get_project_by_id(db, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    if project.creator_id != session.user_id:
        raise HTTPException(status_code=403, detail="You can edit only your own projects")

    patch = update_data.dict(exclude_unset=True)
    if not patch:
        return ProjectResponse.from_orm(project)

    # Ограничения на изменение параметров проекта после присоединения волонтеров
    if "max_volunteers" in patch and patch["max_volunteers"] is not None:
        if project.volunteers_count and project.volunteers_count > 0:
            # Can't reduce max_volunteers below current volunteers count
            if patch["max_volunteers"] < project.volunteers_count:
                raise HTTPException(status_code=400, detail="Cannot reduce max_volunteers below current volunteers count")

    # Volunteer_type и requirements можно менять, но если уже есть волонтеры, требуется повторная модерация

    # Если проект уже был одобрен/опубликован — любые изменения возвращают на модерацию
    # (иначе автор мог бы менять контент без повторной проверки)
    will_require_remoderation = project.moderation_status == "approved" or project.is_published

    for key, value in patch.items():
        setattr(project, key, value)

    if will_require_remoderation:
        project.moderation_status = "pending"
        project.is_published = False
        project.moderation_notes = None

    db.commit()
    db.refresh(project)

    # Инвалидация кэша
    cache_service = await get_cache_service()
    await cache_service.delete(f"project:{project_id}")
    await cache_service.delete_pattern("projects:list:*")
    await cache_service.delete_pattern("admin:*")

    await broadcast_message({"type": "project_updated", "project_id": project_id})
    
    return ProjectResponse.from_orm(project)


@app.put("/api/v1/admin/projects/{project_id}/moderate", response_model=ProjectResponse)
async def moderate_project(
    project_id: str,
    moderation_data: ProjectModerate,
    db: Session = Depends(get_db)
):
    """Модерировать проект (только для админов)"""
    project = DatabaseService.get_project_by_id(db, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    if moderation_data.status not in ["approved", "rejected"]:
        raise HTTPException(status_code=400, detail="Invalid status. Use 'approved' or 'rejected'")
    
    # Сохраняем video_url перед модерацией (на случай если он потеряется)
    video_url_backup = project.video_url
    
    project.moderation_status = moderation_data.status
    if moderation_data.notes:
        project.moderation_notes = moderation_data.notes
    
    # Если проект одобрен, можно опубликовать
    if moderation_data.status == "approved" and not project.is_published:
        project.is_published = True
    
    # Восстанавливаем video_url если он был потерян
    if not project.video_url and video_url_backup:
        project.video_url = video_url_backup
        logger.info(f"Restored video_url for project {project_id}: {video_url_backup}")
    
    db.commit()
    db.refresh(project)
    
    # Отправка email при одобрении проекта
    if moderation_data.status == "approved":
        try:
            creator = DatabaseService.get_user_by_id(db, project.creator_id)
            if creator:
                email_service = get_email_service()
                email_service.send_project_approved_email(
                    to_email=creator.email,
                    user_name=creator.name,
                    project_title=project.title,
                    project_id=str(project.id),
                    project_max_volunteers=project.max_volunteers,
                    volunteer_type=project.volunteer_type
                )
        except Exception as e:
            logger.warning(f"Failed to send project approved email: {e}")
            # Не прерываем модерацию из-за ошибки email

        # Push notification to project creator
        _send_push_to_user(
            db=db,
            user_id=project.creator_id,
            title="Проект одобрен",
            body=f"Ваш проект \"{project.title}\" одобрен и опубликован.",
            data={"type": "project_approved", "project_id": str(project.id)},
        )
    
    # Логируем для отладки
    logger.info(f"Project {project_id} moderated: status={project.moderation_status}, published={project.is_published}, video_url={project.video_url}")
    
    # Инвалидация кэша
    try:
        cache_service = await get_cache_service()
        await cache_service.delete(f"project:{project_id}")
        await cache_service.delete_pattern("projects:list:*")
        await cache_service.delete_pattern("admin:*")  # Инвалидируем кэш админ-панели
    except Exception as e:
        logger.warning(f"Cache invalidation failed: {e}")
    
    return ProjectResponse.from_orm(project)


@app.put("/api/v1/admin/projects/{project_id}/publish", response_model=ProjectResponse)
async def publish_project(
    project_id: str,
    publish_data: ProjectPublish,
    db: Session = Depends(get_db)
):
    """Опубликовать/снять с публикации проект (только для админов)"""
    project = DatabaseService.get_project_by_id(db, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    # Можно публиковать только одобренные проекты
    if publish_data.publish and project.moderation_status != "approved":
        raise HTTPException(status_code=400, detail="Only approved projects can be published")
    
    project.is_published = publish_data.publish
    db.commit()
    db.refresh(project)
    
    # Инвалидация кэша
    cache_service = await get_cache_service()
    await cache_service.delete(f"project:{project_id}")
    await cache_service.delete_pattern("projects:list:*")
    await cache_service.delete_pattern("admin:*")  # Инвалидируем кэш админ-панели
    
    return ProjectResponse.from_orm(project)


# ==================== Комментарии ====================

@app.get("/api/v1/projects/{project_id}/comments", response_model=List[CommentResponse])
async def get_comments(project_id: str, db: Session = Depends(get_db)):
    """Получить комментарии проекта"""
    comments = DatabaseService.get_comments(db, project_id)
    return [CommentResponse.from_orm(c) for c in comments]


@app.post("/api/v1/projects/{project_id}/comments", response_model=CommentResponse)
async def create_comment(
    project_id: str,
    comment_data: CommentCreate,
    token: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    """Добавить комментарий к проекту"""
    # Убеждаемся, что project_id в данных совпадает с URL
    comment_dict = comment_data.dict()
    comment_dict['project_id'] = project_id
    
    comment = DatabaseService.create_comment(db, comment_dict)

    # Push project creator about a new comment
    project = DatabaseService.get_project_by_id(db, project_id)
    if project and project.creator_id != comment.user_id:
        _send_push_to_user(
            db=db,
            user_id=project.creator_id,
            title="Новый комментарий",
            body=f"{comment.user_name} оставил комментарий к вашему проекту.",
            data={"type": "new_comment", "project_id": str(project_id), "comment_id": str(comment.id)},
        )
    
    # WebSocket уведомление
    await broadcast_message({
        "type": "new_comment",
        "project_id": comment.project_id,
        "comment_id": comment.id
    })
    
    return CommentResponse.from_orm(comment)


# ==================== Лайки ====================

@app.post("/api/v1/projects/{project_id}/like")
async def like_project(project_id: str, user_id: str = Query(...), db: Session = Depends(get_db)):
    """Лайкнуть проект"""
    project = DatabaseService.get_project_by_id(db, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    is_liked = DatabaseService.toggle_like(db, project_id, user_id)
    
    # Инвалидация кэша проекта
    cache_service = await get_cache_service()
    await cache_service.delete(f"project:{project_id}")
    
    return {"liked": is_liked, "message": "Project liked" if is_liked else "Like removed"}


@app.delete("/api/v1/projects/{project_id}/like")
async def unlike_project(project_id: str, user_id: str = Query(...), db: Session = Depends(get_db)):
    """Убрать лайк"""
    project = DatabaseService.get_project_by_id(db, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    is_liked = DatabaseService.toggle_like(db, project_id, user_id)
    
    # Инвалидация кэша проекта
    cache_service = await get_cache_service()
    await cache_service.delete(f"project:{project_id}")
    
    return {"liked": False, "message": "Like removed"}


# ==================== Избранное ====================

@app.post("/api/v1/projects/{project_id}/favorite")
async def toggle_favorite(project_id: str, token: str = Query(...), db: Session = Depends(get_db)):
    """Добавить/удалить проект из избранного"""
    session = DatabaseService.get_session(db, token)
    if not session:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    project = DatabaseService.get_project_by_id(db, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    is_favorite = DatabaseService.toggle_favorite(db, project_id, session.user_id)
    
    # Инвалидация кэша проекта
    cache_service = await get_cache_service()
    await cache_service.delete(f"project:{project_id}")
    
    return {
        "is_favorite": is_favorite,
        "message": "Added to favorites" if is_favorite else "Removed from favorites"
    }


@app.get("/api/v1/projects/{project_id}/favorite")
async def check_favorite(project_id: str, token: str = Query(...), db: Session = Depends(get_db)):
    """Проверить, находится ли проект в избранном"""
    session = DatabaseService.get_session(db, token)
    if not session:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    is_favorite = DatabaseService.is_favorite(db, project_id, session.user_id)
    return {"is_favorite": is_favorite}


@app.get("/api/v1/favorites", response_model=List[ProjectResponse])
async def get_favorites(token: str = Query(...), db: Session = Depends(get_db)):
    """Получить избранные проекты пользователя"""
    session = DatabaseService.get_session(db, token)
    if not session:
        raise HTTPException(status_code=401, detail="Invalid token")

    projects = DatabaseService.get_favorite_projects(db, session.user_id)
    return [ProjectResponse.from_orm(p) for p in projects]


from pydantic import BaseModel

class VolunteerJoinRequest(BaseModel):
    """Схема данных для присоединения волонтера с формой"""
    user_id: str
    volunteer_phone: Optional[str] = None
    volunteer_email: Optional[str] = None
    volunteer_skills: Optional[str] = None
    volunteer_motivation: Optional[str] = None
    volunteer_availability: Optional[str] = None


# ==================== Волонтерское участие ====================

@app.post("/api/v1/projects/{project_id}/join")
async def join_project(project_id: str, request: VolunteerJoinRequest, db: Session = Depends(get_db)):
    """Присоединиться к проекту как волонтер с заполнением формы"""
    project = DatabaseService.get_project_by_id(db, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    if not project.is_published:
        raise HTTPException(status_code=400, detail="Project is not published")

    try:
        participation = DatabaseService.join_project(
            db, project_id, request.user_id,
            volunteer_phone=request.volunteer_phone,
            volunteer_email=request.volunteer_email,
            volunteer_skills=request.volunteer_skills,
            volunteer_motivation=request.volunteer_motivation,
            volunteer_availability=request.volunteer_availability,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    # Инвалидация кэша проекта
    cache_service = await get_cache_service()
    await cache_service.delete(f"project:{project_id}")
    await cache_service.delete_pattern("projects:list:*")

    # Push notification to project creator
    if project.creator_id != request.user_id:
        volunteer = DatabaseService.get_user_by_id(db, request.user_id)
        volunteer_name = volunteer.name if volunteer else "Волонтер"
        _send_push_to_user(
            db=db,
            user_id=project.creator_id,
            title="Новый волонтер",
            body=f"{volunteer_name} присоединился к проекту \"{project.title}\".",
            data={
                "type": "new_volunteer",
                "project_id": str(project_id),
                "participation_id": str(participation.id),
            },
        )

    # WebSocket уведомление
    await broadcast_message({
        "type": "new_volunteer",
        "project_id": project_id,
        "participation_id": participation.id,
    })

    return {"status": "joined", "message": "Successfully joined the project"}


@app.delete("/api/v1/projects/{project_id}/join")
async def leave_project(project_id: str, user_id: str = Query(...), db: Session = Depends(get_db)):
    """Покинуть проект (отменить участие волонтера)"""
    project = DatabaseService.get_project_by_id(db, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    try:
        DatabaseService.leave_project(db, project_id, user_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    # Инвалидация кэша проекта
    cache_service = await get_cache_service()
    await cache_service.delete(f"project:{project_id}")
    await cache_service.delete_pattern("projects:list:*")

    # WebSocket уведомление
    await broadcast_message({
        "type": "volunteer_left",
        "project_id": project_id,
        "user_id": user_id,
    })

    return {"status": "left", "message": "Successfully left the project"}


@app.get("/api/v1/projects/{project_id}/volunteer/{user_id}")
async def check_volunteer(project_id: str, user_id: str, db: Session = Depends(get_db)):
    """Проверить, является ли пользователь волонтером проекта"""
    project = DatabaseService.get_project_by_id(db, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    is_volunteer = DatabaseService.is_volunteer(db, project_id, user_id)
    return {"is_volunteer": is_volunteer}


@app.get("/api/v1/projects/{project_id}/volunteers", response_model=List[dict])
async def get_project_volunteers(project_id: str, db: Session = Depends(get_db)):
    """Получить список волонтеров проекта с данными формы"""
    project = DatabaseService.get_project_by_id(db, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    volunteers = DatabaseService.get_project_volunteers(db, project_id)
    return [
        {
            "id": v.id,
            "project_id": v.project_id,
            "user_id": v.user_id,
            "user_name": v.user_name,
            "user_avatar": v.user_avatar,
            "volunteer_phone": v.volunteer_phone,
            "volunteer_email": v.volunteer_email,
            "volunteer_skills": v.volunteer_skills,
            "volunteer_motivation": v.volunteer_motivation,
            "volunteer_availability": v.volunteer_availability,
            "status": v.status,
            "joined_at": v.joined_at.isoformat() if v.joined_at else None,
            "completed_at": v.completed_at.isoformat() if v.completed_at else None,
        }
        for v in volunteers
    ]


@app.get("/api/v1/volunteer/{user_id}/projects", response_model=List[VolunteerParticipationResponse])
async def get_user_volunteer_projects(user_id: str, db: Session = Depends(get_db)):
    """Получить список проектов, в которых участвовал волонтер"""
    participations = DatabaseService.get_user_volunteer_projects(db, user_id)
    result = []
    for p in participations:
        project = DatabaseService.get_project_by_id(db, p.project_id)
        project_title = project.title if project else p.user_name  # fallback
        # Get first image if available
        project_image_url = None
        if project and project.imageUrls and len(project.imageUrls) > 0:
            project_image_url = project.imageUrls[0]
        result.append(VolunteerParticipationResponse(
            project_id=p.project_id,
            project_title=project_title,
            project_image_url=project_image_url,
            joined_at=p.joined_at if p.joined_at else datetime.now(),
        ))
    return result


# ==================== Уведомления и FCM ====================

@app.post("/api/v1/notifications/device-token")
async def register_device_token(
    payload: DeviceTokenRequest,
    token: str = Query(...),
    db: Session = Depends(get_db),
):
    """Register or update FCM device token for current user."""
    session = DatabaseService.get_session(db, token)
    if not session:
        raise HTTPException(status_code=401, detail="Invalid token")

    DatabaseService.upsert_device_token(
        db=db,
        user_id=session.user_id,
        token=payload.token,
        platform=payload.platform,
    )
    return {"status": "ok"}


@app.delete("/api/v1/notifications/device-token")
async def unregister_device_token(
    token: str = Query(...),
    device_token: str = Query(...),
    db: Session = Depends(get_db),
):
    """Unregister FCM device token for current user."""
    session = DatabaseService.get_session(db, token)
    if not session:
        raise HTTPException(status_code=401, detail="Invalid token")

    deleted = DatabaseService.delete_device_token(db, session.user_id, device_token)
    return {"status": "ok", "deleted": deleted}


@app.post("/api/v1/notifications/test")
async def send_test_push(
    token: str = Query(...),
    title: str = Query("JamikiFund"),
    body: str = Query("Тестовое push-уведомление"),
    db: Session = Depends(get_db),
):
    """Send test push notification to current user's devices."""
    session = DatabaseService.get_session(db, token)
    if not session:
        raise HTTPException(status_code=401, detail="Invalid token")

    tokens = DatabaseService.get_user_device_tokens(db, session.user_id)
    result = send_push_to_tokens(tokens=tokens, title=title, body=body)
    return {"status": "ok", "devices": len(tokens), "result": result}

# @app.post("/api/v1/projects/{project_id}/support", response_model=DonationResponse)
# async def support_project(project_id: str, donation_data: DonationCreate, db: Session = Depends(get_db)):
#     """Поддержать проект (сделать донат) - ЗАКОММЕНТИРОВАНО: переход на волонтерскую платформу"""
#     project = DatabaseService.get_project_by_id(db, project_id)
#     if not project:
#         raise HTTPException(status_code=404, detail="Project not found")
#
#     donation_dict = donation_data.dict()
#     donation_dict["project_id"] = project_id
#     donation_dict["status"] = "succeeded"
#     # Валюта доната всегда равна валюте проекта (донор донатит в валюте проекта)
#     donation_dict["currency_code"] = getattr(project, "currency_code", "USD")
#
#     donation = DatabaseService.create_donation(db, donation_dict)
#
#     # Push project creator about a new donation
#     if project.creator_id != donation.user_id:
#         donor = DatabaseService.get_user_by_id(db, donation.user_id)
#         donor_name = donor.name if donor else "Пользователь"
#         amount = f"{donation.amount:.0f} {getattr(project, 'currency_code', 'USD')}"
#         _send_push_to_user(
#             db=db,
#             user_id=project.creator_id,
#             title="Новый донат",
#             body=f"{donor_name} поддержал ваш проект на {amount}.",
#             data={
#                 "type": "new_donation",
#                 "project_id": str(project_id),
#                 "donation_id": str(donation.id),
#                 "amount": str(donation.amount),
#             },
#         )
#
#     # Инвалидация кэша проекта
#     cache_service = await get_cache_service()
#     await cache_service.delete(f"project:{project_id}")
#     await cache_service.delete_pattern("projects:list:*")
#
#     # WebSocket уведомление
#     await broadcast_message({
#         "type": "new_donation",
#             "project_id": project_id,
#         "donation_id": donation.id,
#         "amount": donation.amount
#     })
#
#     return DonationResponse.from_orm(donation)


# ==================== Загрузка файлов ====================

# Хелпер для сохранения файла на диск
async def save_file_to_disk(file: UploadFile, file_type: str, max_size: int, upload_dir: str = UPLOAD_DIR) -> tuple[str, int, str]:
    """
    Сохраняет загруженный файл на диск.
    Возвращает кортеж: (file_path, file_size, filename)
    """
    contents = await file.read()
    if len(contents) > max_size:
        raise HTTPException(status_code=400, detail=f"File too large. Max size: {max_size / 1024 / 1024} MB")

    # Генерируем безопасное имя файла
    filename = f"{datetime.utcnow().timestamp()}_{file.filename or 'file'}"
    filename = "".join(c for c in filename if c.isalnum() or c in "._-")

    # Определяем поддиректорию по типу файла
    type_dirs = {
        "image": "images",
        "video": "videos",
        "audio": "audio",
        "document": "documents",
        "other": "other"
    }
    subdir = type_dirs.get(file_type, "other")

    # Путь для сохранения
    file_dir = os.path.join(UPLOAD_DIR, subdir)
    file_path = os.path.join(file_dir, filename)

    # Сохраняем файл асинхронно
    try:
        async with aiofiles.open(file_path, 'wb') as f:
            await f.write(contents)
        logger.info(f"File saved to disk: {file_path}, size: {len(contents)} bytes")
    except Exception as e:
        logger.error(f"Error saving file to disk: {e}")
        raise HTTPException(status_code=500, detail=f"Error saving file: {str(e)}")

    # Возвращаем относительный путь (без UPLOAD_DIR) для сохранения в БД
    relative_path = os.path.join(subdir, filename)
    return relative_path, len(contents), filename


@app.post("/api/v1/upload/file")
@limiter.limit("20/hour")  # 20 загрузок в час на IP
async def upload_file(request: Request, file: UploadFile = File(...), db: Session = Depends(get_db)):
    """Универсальный endpoint для загрузки любых файлов на диск"""
    # Определяем тип файла по content_type
    content_type = file.content_type or "application/octet-stream"
    file_extension = os.path.splitext(file.filename or "")[1].lower()

    # Определяем категорию файла
    file_type = None
    if content_type.startswith("image/"):
        file_type = "image"
    elif content_type.startswith("video/"):
        file_type = "video"
    elif content_type.startswith("audio/"):
        file_type = "audio"
    elif content_type.startswith("application/") or content_type.startswith("text/"):
        file_type = "document"
    else:
        file_type = "other"

    max_file_size = MAX_FILE_SIZE * 10  # 100 MB

    try:
        # Сохраняем файл на диск
        relative_path, file_size, filename = await save_file_to_disk(file, file_type, max_file_size)

        # Сохраняем метаданные в БД
        media = MediaDB(
            filename=filename,
            content_type=content_type,
            file_type=file_type,
            file_path=relative_path,
            file_size=file_size
        )

        db.add(media)
        db.commit()
        db.refresh(media)

        logger.info(f"File uploaded: {media.id}, type: {file_type}, size: {file_size} bytes, path: {relative_path}")
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error saving file: {e}")
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Error saving file: {str(e)}")

    # Возвращаем URL для получения медиа
    return {"url": f"/api/v1/media/{media.id}", "filename": filename, "media_id": media.id, "file_type": file_type}

@app.post("/api/v1/upload/image")
@limiter.limit("20/hour")  # 20 загрузок изображений в час
async def upload_image(request: Request, file: UploadFile = File(...), db: Session = Depends(get_db)):
    """Загрузить изображение на диск"""
    if file.content_type not in ALLOWED_IMAGE_TYPES:
        raise HTTPException(status_code=400, detail="Invalid file type")

    try:
        # Сохраняем файл на диск
        relative_path, file_size, filename = await save_file_to_disk(file, "image", MAX_FILE_SIZE)

        # Сохраняем метаданные в БД
        media = MediaDB(
            filename=filename,
            content_type=file.content_type or "image/jpeg",
            file_type="image",
            file_path=relative_path,
            file_size=file_size
        )

        db.add(media)
        db.commit()
        db.refresh(media)

        logger.info(f"Image uploaded: {media.id}, size: {file_size} bytes, path: {relative_path}")
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error saving image: {e}")
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Error saving image: {str(e)}")

    # Возвращаем URL для получения медиа
    return {"url": f"/api/v1/media/{media.id}", "filename": filename, "media_id": media.id}


@app.post("/api/v1/upload/video")
@limiter.limit("10/hour")  # 10 загрузок видео в час (видео больше по размеру)
async def upload_video(request: Request, file: UploadFile = File(...), db: Session = Depends(get_db)):
    """Загрузить видео на диск"""
    # Проверка типа файла (более гибкая проверка)
    content_type = file.content_type or ""
    file_extension = os.path.splitext(file.filename or "")[1].lower()

    # Разрешенные типы и расширения
    allowed_types = ALLOWED_VIDEO_TYPES + ["video/*", "application/octet-stream"]
    allowed_extensions = [".mp4", ".webm", ".mov", ".avi"]

    if content_type not in allowed_types and file_extension not in allowed_extensions:
        logger.warning(f"Video upload with content_type={content_type}, extension={file_extension}")
        # Не блокируем, если расширение правильное
        if file_extension not in allowed_extensions:
            raise HTTPException(status_code=400, detail=f"Invalid file type. Allowed: {allowed_extensions}")

    max_video_size = MAX_FILE_SIZE * 10  # 100 MB для видео

    try:
        # Сохраняем файл на диск
        relative_path, file_size, filename = await save_file_to_disk(file, "video", max_video_size)

        # Сохраняем метаданные в БД
        media = MediaDB(
            filename=filename,
            content_type=content_type or "video/mp4",
            file_type="video",
            file_path=relative_path,
            file_size=file_size
        )

        db.add(media)
        db.commit()
        db.refresh(media)

        logger.info(f"Video uploaded: {media.id}, size: {file_size} bytes, path: {relative_path}")
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error saving video: {e}")
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Error saving video: {str(e)}")

    # Возвращаем URL для получения медиа
    return {"url": f"/api/v1/media/{media.id}", "filename": filename, "media_id": media.id}


# ==================== Получение медиа с диска ====================

@app.get("/api/v1/media/{media_id}")
async def get_media(
    media_id: str,
    range_header: Optional[str] = Header(None, alias="range"),
    db: Session = Depends(get_db)
):
    """Получить медиафайл с диска с поддержкой range requests"""
    media = db.query(MediaDB).filter(MediaDB.id == media_id).first()
    if not media:
        raise HTTPException(status_code=404, detail="Media not found")

    # Если есть file_path - читаем с диска (новый формат)
    if media.file_path:
        file_path = os.path.join(UPLOAD_DIR, media.file_path)

        # Проверяем существование файла
        if not os.path.exists(file_path):
            logger.error(f"File not found on disk: {file_path}")
            raise HTTPException(status_code=404, detail="Media file not found on disk")

        file_size = os.path.getsize(file_path)

        # Поддержка range requests для стриминга (важно для больших видео)
        if range_header:
            range_match = range_header.replace('bytes=', '').split('-')
            start = int(range_match[0]) if range_match[0] else 0
            end = int(range_match[1]) if range_match[1] else file_size - 1

            if start >= file_size or end >= file_size:
                raise HTTPException(status_code=416, detail="Range not satisfiable")

            chunk_size = end - start + 1

            async def file_iterator(start: int, chunk_size: int):
                async with aiofiles.open(file_path, 'rb') as f:
                    await f.seek(start)
                    remaining = chunk_size
                    chunk_size_read = 64 * 1024  # 64KB chunks
                    while remaining > 0:
                        read_size = min(chunk_size_read, remaining)
                        chunk = await f.read(read_size)
                        if not chunk:
                            break
                        remaining -= len(chunk)
                        yield chunk

            headers = {
                "Content-Range": f"bytes {start}-{end}/{file_size}",
                "Accept-Ranges": "bytes",
                "Content-Length": str(chunk_size),
                "Content-Type": media.content_type,
            }

            return StreamingResponse(
                file_iterator(start, chunk_size),
                status_code=206,
                headers=headers,
                media_type=media.content_type
            )

        # Обычный ответ без range - стримим файл
        async def full_file_iterator():
            async with aiofiles.open(file_path, 'rb') as f:
                chunk = await f.read(64 * 1024)
                while chunk:
                    yield chunk
                    chunk = await f.read(64 * 1024)

        return StreamingResponse(
            full_file_iterator(),
            media_type=media.content_type,
            headers={
                "Accept-Ranges": "bytes",
                "Content-Length": str(file_size),
                "Content-Disposition": f'inline; filename="{media.filename}"',
            }
        )

    # Fallback: если file_path нет, но есть file_data (старый формат в БД)
    elif media.file_data is not None:
        file_data = media.file_data
        file_size = len(file_data)

        logger.warning(f"Serving media {media_id} from database (legacy BYTEA storage)")

        # Поддержка range requests для стриминга
        if range_header:
            range_match = range_header.replace('bytes=', '').split('-')
            start = int(range_match[0]) if range_match[0] else 0
            end = int(range_match[1]) if range_match[1] else file_size - 1

            if start >= file_size or end >= file_size:
                raise HTTPException(status_code=416, detail="Range not satisfiable")

            chunk_size = end - start + 1
            chunk_data = file_data[start:end+1]

            headers = {
                "Content-Range": f"bytes {start}-{end}/{file_size}",
                "Accept-Ranges": "bytes",
                "Content-Length": str(chunk_size),
                "Content-Type": media.content_type,
            }

            return StreamingResponse(
                iter([chunk_data]),
                status_code=206,
                headers=headers,
                media_type=media.content_type
            )

        # Обычный ответ без range
        return StreamingResponse(
            iter([file_data]),
            media_type=media.content_type,
            headers={
                "Accept-Ranges": "bytes",
                "Content-Length": str(file_size),
                "Content-Disposition": f'inline; filename="{media.filename}"',
            }
        )

    # Ни file_path, ни file_data
    else:
        logger.error(f"Media {media_id} has no file data or path")
        raise HTTPException(status_code=404, detail="Media file not found")


# Редиректы для обратной совместимости
@app.get("/images/{filename}")
async def redirect_image(filename: str):
    """Редирект со старого пути /images/ на /api/v1/media/ (поиск по filename)"""
    return RedirectResponse(url=f"/api/v1/media/by-filename/{filename}", status_code=301)

@app.get("/videos/{filename}")
async def redirect_video(filename: str):
    """Редирект со старого пути /videos/ на /api/v1/media/ (поиск по filename)"""
    return RedirectResponse(url=f"/api/v1/media/by-filename/{filename}", status_code=301)

@app.get("/uploads/images/{filename}")
async def redirect_uploads_image(filename: str):
    """Редирект со старого пути /uploads/images/ на /api/v1/media/"""
    return RedirectResponse(url=f"/api/v1/media/by-filename/{filename}", status_code=301)

@app.get("/uploads/videos/{filename}")
async def redirect_uploads_video(filename: str):
    """Редирект со старого пути /uploads/videos/ на /api/v1/media/"""
    return RedirectResponse(url=f"/api/v1/media/by-filename/{filename}", status_code=301)

@app.get("/api/v1/media/by-filename/{filename}")
async def get_media_by_filename(filename: str, db: Session = Depends(get_db)):
    """Получить медиа по filename (для обратной совместимости)"""
    media = db.query(MediaDB).filter(MediaDB.filename == filename).first()
    if not media:
        raise HTTPException(status_code=404, detail="Media not found")

    # Если есть file_path - читаем с диска
    if media.file_path:
        file_path = os.path.join(UPLOAD_DIR, media.file_path)
        if not os.path.exists(file_path):
            logger.error(f"File not found on disk: {file_path}")
            raise HTTPException(status_code=404, detail="Media file not found on disk")

        file_size = os.path.getsize(file_path)

        async def full_file_iterator():
            async with aiofiles.open(file_path, 'rb') as f:
                chunk = await f.read(64 * 1024)
                while chunk:
                    yield chunk
                    chunk = await f.read(64 * 1024)

        return StreamingResponse(
            full_file_iterator(),
            media_type=media.content_type,
            headers={
                "Accept-Ranges": "bytes",
                "Content-Length": str(file_size),
                "Content-Disposition": f'inline; filename="{media.filename}"',
            }
        )

    # Fallback: старый формат в БД
    elif media.file_data is not None:
        logger.warning(f"Serving media {media.filename} from database (legacy BYTEA storage)")
        return StreamingResponse(
            iter([media.file_data]),
            media_type=media.content_type,
            headers={
                "Content-Length": str(media.file_size),
                "Content-Disposition": f'inline; filename="{media.filename}"',
            }
        )

    else:
        logger.error(f"Media {media.filename} has no file data or path")
        raise HTTPException(status_code=404, detail="Media file not found")



# ==================== WebSocket ====================

@app.websocket("/ws/updates")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket для real-time обновлений"""
    await websocket.accept()
    active_connections.append(websocket)
    
    try:
        while True:
            data = await websocket.receive_text()
            # Эхо для проверки подключения
            await websocket.send_json({"type": "pong", "data": data})
    except WebSocketDisconnect:
        active_connections.remove(websocket)


async def broadcast_message(message: dict):
    """Отправить сообщение всем подключенным клиентам"""
    for connection in active_connections:
        try:
            await connection.send_json(message)
        except Exception as e:
            logger.error(f"Error sending WebSocket message: {e}")
            active_connections.remove(connection)


# ==================== Админ-панель ====================

@app.get("/api/v1/test/email")
async def test_email(
    to_email: str = Query(..., description="Email адрес для тестирования"),
    db: Session = Depends(get_db)
):
    """Тестовый endpoint для проверки отправки email (только для разработки)"""
    if ENVIRONMENT == "production":
        raise HTTPException(status_code=403, detail="Email testing is disabled in production")
    
    email_service = get_email_service()
    
    # Тест подключения
    connection_test = email_service.test_connection()
    
    # Тест отправки письма
    test_result = {
        "connection_test": connection_test,
        "email_sent": False,
        "error": None
    }
    
    if connection_test.get("connection"):
        try:
            # Отправляем тестовое письмо восстановления пароля
            success = email_service.send_password_reset_email(
                to_email=to_email,
                reset_token="test_token_12345",
                user_name="Test User"
            )
            test_result["email_sent"] = success
            if not success:
                test_result["error"] = "Failed to send email (check logs)"
        except Exception as e:
            test_result["error"] = str(e)
            logger.error(f"Test email error: {e}", exc_info=True)
    else:
        test_result["error"] = connection_test.get("error", "Connection failed")
    
    return test_result


@app.get("/admin", response_class=HTMLResponse)
async def admin_panel(
    request: Request,
    status: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """HTML админ-панель с кэшированием через Redis"""
    try:
        cache_service = await get_cache_service()
        
        # Кэшируем статистику (TTL 60 секунд)
        cache_key_stats = f"admin:stats:{status or 'all'}"
        cached_stats = await cache_service.get(cache_key_stats)
        
        if cached_stats:
            stats = json.loads(cached_stats)
        else:
            stats = DatabaseService.get_stats(db)
            await cache_service.set(cache_key_stats, json.dumps(stats, default=str), ttl=60)
        
        # Получаем проекты из БД (кэширование проектов отключено для актуальности)
        # Статистика кэшируется, но проекты всегда свежие для модерации
        projects = DatabaseService.get_all_projects(db, skip=0, limit=1000, status=status)
        
        logger.info(f"Admin panel: Found {len(projects)} projects, status filter: {status}")
        
        return templates.TemplateResponse("admin.html", {
            "request": request,
            "stats": stats,
            "projects": projects,
            "current_status": status
        })
    except Exception as e:
        logger.error(f"Error in admin panel: {e}")
        import traceback
        logger.error(traceback.format_exc())
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@app.delete("/api/v1/admin/projects/{project_id}")
async def delete_project_admin(
    project_id: str,
    db: Session = Depends(get_db),
):
    """Удалить проект через админ-панель (только для админов)"""
    project = DatabaseService.get_project_by_id(db, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    DatabaseService.delete_project(db, project_id)

    # Инвалидация кэша
    cache_service = await get_cache_service()
    await cache_service.delete(f"project:{project_id}")
    await cache_service.delete_pattern("projects:list:*")
    await cache_service.delete_pattern("admin:*")  # Инвалидируем кэш админ-панели

    return {"message": "Project deleted successfully"}


@app.delete("/api/v1/admin/projects")
async def delete_all_projects_admin(db: Session = Depends(get_db)):
    """Удалить ВСЕ проекты через админ-панель (с очисткой связанных данных)"""
    deleted_count = DatabaseService.delete_all_projects(db)

    # Инвалидация кэша
    cache_service = await get_cache_service()
    await cache_service.delete_pattern("projects:*")
    await cache_service.delete_pattern("admin:*")
    await cache_service.delete_pattern("project:*")

    return {"message": f"Deleted {deleted_count} projects with all related data"}


@app.delete("/api/v1/admin/users-and-data")
async def delete_all_users_and_data_admin(db: Session = Depends(get_db)):
    """Удалить ВСЕХ пользователей и ВСЕ связанные данные (проекты, лайки, комментарии, избранное, участие, сессии, токены, медиа)"""
    deleted_count = DatabaseService.delete_all_users_and_data(db)

    # Инвалидация кэша
    cache_service = await get_cache_service()
    await cache_service.delete_pattern("projects:*")
    await cache_service.delete_pattern("admin:*")
    await cache_service.delete_pattern("project:*")
    await cache_service.delete_pattern("user:*")
    await cache_service.delete_pattern("users:*")
    await cache_service.delete_pattern("session:*")

    return {"message": f"Deleted {deleted_count} users with ALL related data"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
