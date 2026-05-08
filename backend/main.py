<<<<<<< Updated upstream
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

from config import ALLOWED_ORIGINS, ENVIRONMENT, FRONTEND_URL, SENTRY_DSN, SENTRY_ENABLED, SENTRY_ENVIRONMENT, SENTRY_TRACES_SAMPLE_RATE
from database import get_db, init_db, check_db_connection
from middleware import global_exception_handler, validation_exception_handler, http_exception_handler
from monitoring import MetricsMiddleware, get_metrics
from models_db import ProjectDB, UserDB, CommentDB, DonationDB, LikeDB, SessionDB, MediaDB, FavoriteDB, DeviceTokenDB  # Импорт всех моделей для регистрации в Base.metadata
from schemas import (
    UserRegister, UserLogin, UserResponse, UserUpdate,
    ProjectCreate, ProjectResponse, ProjectModerate, ProjectPublish, ProjectUpdate,
    CommentCreate, CommentResponse,
    DonationCreate, DonationResponse,
    SessionResponse,
    ForgotPasswordRequest, ResetPasswordRequest, DeviceTokenRequest
)
from db_service import DatabaseService
from cache_service import get_cache_service, CacheService
from utils import hash_password, verify_password, create_jwt_token, verify_jwt_token
from config import MAX_FILE_SIZE, ALLOWED_IMAGE_TYPES, ALLOWED_VIDEO_TYPES
from email_service import get_email_service
from push_service import init_push_service, send_push_to_tokens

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
=======
﻿"""
Минимальный FastAPI backend для локальной синхронизации с мобильным клиентом.
- REST: проекты и комментарии (ин‑мемори, без БД)
- WS: широковещательные уведомления о новых комментариях/обновлениях проекта
"""
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import uuid

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException, UploadFile, File, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from jinja2 import Template
from pydantic import BaseModel
import os
import shutil
from pathlib import Path


# ----------------------- Модели -----------------------
class Project(BaseModel):
    id: str
    title: str
    description: str
    goal: float
    current: float
    created_at: datetime
    category: str = "general"
    video_url: Optional[str] = None
    image_urls: List[str] = []
    creator_id: Optional[str] = None
    creator_name: Optional[str] = None
    creator_avatar: Optional[str] = None
    likes_count: int = 0
    comments_count: int = 0
    supporters_count: int = 0


class Comment(BaseModel):
    id: str
    project_id: str
    user_id: str
    user_name: str
    content: str
    created_at: datetime


class CommentCreate(BaseModel):
    project_id: str
    user_id: str
    user_name: str
    content: str


class ProjectCreate(BaseModel):
    title: str
    description: str
    goal: float
    category: str = "general"
    video_url: Optional[str] = None
    image_urls: List[str] = []
    creator_id: Optional[str] = None
    creator_name: Optional[str] = None
    creator_avatar: Optional[str] = None


class User(BaseModel):
    id: str
    email: str
    name: str
    avatar_url: Optional[str] = None
    created_at: datetime


class UserCreate(BaseModel):
    email: str
    password: str
    name: str


class UserLogin(BaseModel):
    email: str
    password: str


class Like(BaseModel):
    project_id: str
    user_id: str


class Donation(BaseModel):
    project_id: str
    user_id: str
    amount: float
    created_at: datetime


# ----------------------- Данные в памяти -----------------------
projects: Dict[str, Project] = {}
comments_by_project: Dict[str, List[Comment]] = {}
users: Dict[str, User] = {}
likes_by_project: Dict[str, List[str]] = {}  # project_id -> [user_ids]
donations_by_project: Dict[str, List[Donation]] = {}  # project_id -> [donations]
user_sessions: Dict[str, str] = {}  # token -> user_id

# Заполним демо-данными
def _seed():
    p1 = Project(
        id="1",
        title="Demo project",
        description="Локальный демо-проект",
        goal=1000,
        current=200,
        category="demo",
        created_at=datetime.utcnow(),
        video_url="https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/BigBuckBunny.mp4",
        image_urls=["https://picsum.photos/400/600?random=1"],
    )
    projects[p1.id] = p1
    comments_by_project[p1.id] = [
        Comment(
            id=str(uuid.uuid4()),
            project_id=p1.id,
            user_id="demo_user",
            user_name="Demo User",
            content="Удачи проекту!",
            created_at=datetime.utcnow(),
        )
    ]


_seed()


# ----------------------- WS менеджер -----------------------
class ConnectionManager:
    def __init__(self):
        self.active: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active.append(websocket)

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active:
            self.active.remove(websocket)

    async def broadcast(self, message: dict):
        stale = []
        for ws in self.active:
            try:
                await ws.send_json(message)
            except WebSocketDisconnect:
                stale.append(ws)
            except Exception:
                stale.append(ws)
        for ws in stale:
            self.disconnect(ws)


manager = ConnectionManager()


# ----------------------- Настройка папки для файлов -----------------------
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)
(UPLOAD_DIR / "images").mkdir(exist_ok=True)
(UPLOAD_DIR / "videos").mkdir(exist_ok=True)

# ----------------------- Приложение -----------------------
app = FastAPI(title="JamikiFund Local Backend", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
>>>>>>> Stashed changes
    allow_methods=["*"],
    allow_headers=["*"],
)

<<<<<<< Updated upstream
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
    
    logger.info("Application started successfully")
    logger.info("Metrics endpoint available at: /metrics")
    init_push_service()
    
    # Логируем конфигурацию мониторинга
    if ENVIRONMENT == "production":
        if SENTRY_ENABLED:
            logger.info(f"Sentry monitoring enabled for environment: {SENTRY_ENVIRONMENT}")
        else:
            logger.info("Sentry monitoring disabled (set SENTRY_ENABLED=true and SENTRY_DSN to enable)")


@app.get("/")
async def root():
    """Root endpoint"""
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
=======
# Статические файлы
app.mount("/uploads", StaticFiles(directory=str(UPLOAD_DIR)), name="uploads")


# ----------------------- REST -----------------------
@app.get("/api/v1/projects", response_model=List[Project])
async def list_projects():
    result = []
    for project in projects.values():
        project_dict = project.dict()
        project_dict["likes_count"] = len(likes_by_project.get(project.id, []))
        project_dict["comments_count"] = len(comments_by_project.get(project.id, []))
        project_dict["supporters_count"] = len(donations_by_project.get(project.id, []))
        result.append(Project(**project_dict))
    return result


@app.get("/api/v1/projects/{project_id}", response_model=Project)
async def get_project(project_id: str):
    project = projects.get(project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    project_dict = project.dict()
    project_dict["likes_count"] = len(likes_by_project.get(project_id, []))
    project_dict["comments_count"] = len(comments_by_project.get(project_id, []))
    project_dict["supporters_count"] = len(donations_by_project.get(project_id, []))
    return Project(**project_dict)


@app.post("/api/v1/projects", response_model=Project)
async def create_project(payload: ProjectCreate):
    new_id = str(uuid.uuid4())
    project = Project(
        id=new_id,
        title=payload.title,
        description=payload.description,
        goal=payload.goal,
        current=0.0,
        category=payload.category,
        video_url=payload.video_url,
        image_urls=payload.image_urls or [],
        created_at=datetime.utcnow(),
        creator_id=payload.creator_id,
        creator_name=payload.creator_name,
        creator_avatar=payload.creator_avatar,
        likes_count=0,
        comments_count=0,
        supporters_count=0,
    )
    projects[new_id] = project
    comments_by_project[new_id] = []
    likes_by_project[new_id] = []
    donations_by_project[new_id] = []
    await manager.broadcast({"type": "project_created", "project": project.dict()})
    return project


# ----------------------- Загрузка файлов -----------------------
@app.post("/api/v1/upload/image")
async def upload_image(file: UploadFile = File(...)):
    """Загрузка изображения"""
    file_ext = Path(file.filename).suffix
    file_id = str(uuid.uuid4())
    file_path = UPLOAD_DIR / "images" / f"{file_id}{file_ext}"
    
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    # Возвращаем относительный URL (клиент добавит базовый URL)
    file_url = f"/uploads/images/{file_id}{file_ext}"
    return {"url": file_url, "filename": file.filename}


@app.post("/api/v1/upload/video")
async def upload_video(file: UploadFile = File(...)):
    """Загрузка видео"""
    file_ext = Path(file.filename).suffix
    file_id = str(uuid.uuid4())
    file_path = UPLOAD_DIR / "videos" / f"{file_id}{file_ext}"
    
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    # Возвращаем URL для доступа к файлу (используем относительный путь)
    file_url = f"/uploads/videos/{file_id}{file_ext}"
    return {"url": file_url, "filename": file.filename}


@app.post("/api/v1/comments", response_model=Comment)
async def add_comment(payload: CommentCreate):
    if payload.project_id not in projects:
        raise HTTPException(status_code=404, detail="Project not found")

    comment = Comment(
        id=str(uuid.uuid4()),
        project_id=payload.project_id,
        user_id=payload.user_id,
        user_name=payload.user_name,
        content=payload.content,
        created_at=datetime.utcnow(),
    )
    comments_by_project.setdefault(payload.project_id, []).append(comment)
    await manager.broadcast({"type": "comment_added", "comment": comment.dict()})
    return comment


@app.get("/api/v1/comments/{project_id}", response_model=List[Comment])
async def list_comments(project_id: str):
    return comments_by_project.get(project_id, [])


# ----------------------- Auth -----------------------
@app.post("/api/v1/auth/register", response_model=User)
async def register(payload: UserCreate):
    # Проверяем, что пользователь не существует
    for user in users.values():
        if user.email == payload.email:
            raise HTTPException(status_code=400, detail="User already exists")
    
    new_id = str(uuid.uuid4())
    user = User(
        id=new_id,
        email=payload.email,
        name=payload.name,
        created_at=datetime.utcnow(),
    )
    users[new_id] = user
    return user


@app.post("/api/v1/auth/login")
async def login(payload: UserLogin):
    # Простая проверка (в реальном приложении нужен хеш пароля)
    # Ищем пользователя по email
    found_user = None
    for user in users.values():
        if user.email == payload.email:
            found_user = user
            break
    
    # Если пользователь не найден, создаем нового (для совместимости)
    if found_user is None:
        new_id = str(uuid.uuid4())
        found_user = User(
            id=new_id,
            email=payload.email,
            name=payload.email.split('@')[0],
            created_at=datetime.utcnow(),
        )
        users[new_id] = found_user
    
    token = str(uuid.uuid4())
    user_sessions[token] = found_user.id
    return {
        "user": found_user.dict(),
        "token": token,
    }


@app.get("/api/v1/users/profile")
async def get_profile(token: str):
    user_id = user_sessions.get(token)
    if not user_id:
        raise HTTPException(status_code=401, detail="Invalid token")
    user = users.get(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@app.get("/api/v1/users")
async def list_users():
    """Получить список всех пользователей"""
    return list(users.values())


# ----------------------- Likes -----------------------
@app.post("/api/v1/projects/{project_id}/like")
async def like_project(project_id: str, user_id: str):
    if project_id not in projects:
        raise HTTPException(status_code=404, detail="Project not found")
    
    if project_id not in likes_by_project:
        likes_by_project[project_id] = []
    
    if user_id not in likes_by_project[project_id]:
        likes_by_project[project_id].append(user_id)
        await manager.broadcast({
            "type": "project_liked",
            "project_id": project_id,
            "user_id": user_id,
        })
    
    return {"liked": True, "likes_count": len(likes_by_project[project_id])}


@app.delete("/api/v1/projects/{project_id}/like")
async def unlike_project(project_id: str, user_id: str):
    if project_id not in projects:
        raise HTTPException(status_code=404, detail="Project not found")
    
    if project_id in likes_by_project and user_id in likes_by_project[project_id]:
        likes_by_project[project_id].remove(user_id)
        await manager.broadcast({
            "type": "project_unliked",
            "project_id": project_id,
            "user_id": user_id,
        })
    
    return {"liked": False, "likes_count": len(likes_by_project.get(project_id, []))}


# ----------------------- Donations -----------------------
class SupportRequest(BaseModel):
    amount: float
    user_id: Optional[str] = "guest"


@app.post("/api/v1/projects/{project_id}/support")
async def support_project(project_id: str, request: SupportRequest):
    if project_id not in projects:
        raise HTTPException(status_code=404, detail="Project not found")
    
    project = projects[project_id]
    project.current += request.amount
    
    donation = Donation(
        project_id=project_id,
        user_id=request.user_id,
        amount=request.amount,
        created_at=datetime.utcnow(),
    )
    
    if project_id not in donations_by_project:
        donations_by_project[project_id] = []
    donations_by_project[project_id].append(donation)
    
    # Обновляем счетчики
    project_dict = project.dict()
    project_dict["likes_count"] = len(likes_by_project.get(project_id, []))
    project_dict["comments_count"] = len(comments_by_project.get(project_id, []))
    project_dict["supporters_count"] = len(donations_by_project[project_id])
    projects[project_id] = Project(**project_dict)
    
    await manager.broadcast({
        "type": "project_supported",
        "project_id": project_id,
        "amount": request.amount,
        "user_id": request.user_id,
    })
    
    return {
        "success": True,
        "current_amount": project.current,
        "donations_count": len(donations_by_project[project_id]),
    }


# ----------------------- WebSocket -----------------------
@app.websocket("/ws/updates")
async def websocket_updates(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            # echo ping/pong
            data = await websocket.receive_json()
            if data.get("type") == "ping":
                await websocket.send_json({"type": "pong"})
    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception:
        manager.disconnect(websocket)


# ----------------------- Админ-панель -----------------------
@app.get("/admin", response_class=HTMLResponse)
async def admin_panel(request: Request):
    """Админ-панель для мониторинга бекенда"""
    try:
        # Собираем статистику
        total_projects = len(projects)
        active_projects = sum(1 for p in projects.values() if p.current < p.goal)
        total_users = len(users)
        total_comments = sum(len(comments) for comments in comments_by_project.values())
        total_donations = sum(len(donations) for donations in donations_by_project.values())
        total_amount = sum(
            sum(d.amount for d in donations)
            for donations in donations_by_project.values()
        )
        
        # Получаем последние комментарии
        recent_comments = []
        for project_id, comments_list in comments_by_project.items():
            for comment in comments_list:
                recent_comments.append(comment)
        recent_comments.sort(key=lambda x: x.created_at, reverse=True)
        
        # Сортируем проекты по дате создания
        projects_list = sorted(projects.values(), key=lambda x: x.created_at, reverse=True)
        users_list = sorted(users.values(), key=lambda x: x.created_at, reverse=True)
        
        stats = {
            "total_projects": total_projects,
            "active_projects": active_projects,
            "total_users": total_users,
            "total_comments": total_comments,
            "total_donations": total_donations,
            "total_amount": round(total_amount, 2),
        }
        
        # Загружаем и рендерим шаблон
        base_dir = Path(__file__).parent
        template_path = base_dir / "templates" / "admin.html"
        
        if template_path.exists():
            with open(template_path, "r", encoding="utf-8") as f:
                template_content = f.read()
            
            template = Template(template_content)
            html_content = template.render(
                stats=stats,
                projects=projects_list,
                users=users_list,
                recent_comments=recent_comments[:20],
            )
            return HTMLResponse(content=html_content)
        else:
            # Если шаблон не найден, возвращаем простую HTML страницу
            return HTMLResponse(content=_generate_simple_admin_html(stats, projects_list, users_list, recent_comments[:20]))
    except Exception as e:
        error_html = f"""
        <html>
        <head><title>Ошибка админ-панели</title></head>
        <body>
            <h1>Ошибка загрузки админ-панели</h1>
            <p>{str(e)}</p>
            <p>Путь к шаблону: {template_path if 'template_path' in locals() else 'не определен'}</p>
        </body>
        </html>
        """
        return HTMLResponse(content=error_html, status_code=500)


def _generate_simple_admin_html(stats, projects_list, users_list, recent_comments):
    """Генерирует простую HTML страницу админ-панели"""
    projects_html = ""
    for p in projects_list[:10]:
        progress = (p.current / p.goal * 100) if p.goal > 0 else 0
        projects_html += f"""
        <tr>
            <td>{p.id[:8]}...</td>
            <td>{p.title[:30]}</td>
            <td>{p.goal} ₽</td>
            <td>{p.current} ₽</td>
            <td>{progress:.1f}%</td>
            <td><button onclick="deleteProject('{p.id}')">Удалить</button></td>
        </tr>
        """
    
    users_html = ""
    for u in users_list[:10]:
        users_html += f"""
        <tr>
            <td>{u.id[:8]}...</td>
            <td>{u.name}</td>
            <td>{u.email}</td>
            <td>{u.created_at.strftime('%d.%m.%Y')}</td>
        </tr>
        """
    
    comments_html = ""
    for c in recent_comments[:10]:
        comments_html += f"""
        <tr>
            <td>{c.project_id[:8]}...</td>
            <td>{c.user_name}</td>
            <td>{c.content[:50]}</td>
            <td>{c.created_at.strftime('%d.%m.%Y %H:%M')}</td>
        </tr>
        """
    
    return f"""
    <!DOCTYPE html>
    <html lang="ru">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Админ-панель JamikiFund</title>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 20px; background: #f5f5f5; }}
            .container {{ max-width: 1200px; margin: 0 auto; }}
            .header {{ background: white; padding: 20px; border-radius: 10px; margin-bottom: 20px; }}
            .stats {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 15px; margin-bottom: 20px; }}
            .stat-card {{ background: white; padding: 20px; border-radius: 10px; }}
            .stat-card h3 {{ margin: 0 0 10px 0; color: #666; font-size: 14px; }}
            .stat-card .value {{ font-size: 32px; font-weight: bold; color: #333; }}
            .section {{ background: white; padding: 20px; border-radius: 10px; margin-bottom: 20px; }}
            .section h2 {{ margin-top: 0; }}
            table {{ width: 100%; border-collapse: collapse; }}
            th, td {{ padding: 10px; text-align: left; border-bottom: 1px solid #eee; }}
            th {{ background: #f8f9fa; font-weight: 600; }}
            button {{ background: #f44336; color: white; border: none; padding: 5px 10px; border-radius: 5px; cursor: pointer; }}
            button:hover {{ background: #d32f2f; }}
>>>>>>> Stashed changes
        </style>
    </head>
    <body>
        <div class="container">
<<<<<<< Updated upstream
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

    # Ограничения на изменение цели/валюты после донатов
    # currency_code менять нельзя, если уже были успешные донаты (или current > 0)
    if "currency_code" in patch and patch["currency_code"] != getattr(project, "currency_code", "USD"):
        if project.current and project.current > 0:
            raise HTTPException(status_code=400, detail="Cannot change currency after donations")
        existing_donations = db.query(DonationDB).filter(
            DonationDB.project_id == project_id,
            DonationDB.status == "succeeded",
        ).first()
        if existing_donations:
            raise HTTPException(status_code=400, detail="Cannot change currency after donations")

    if "goal" in patch and patch["goal"] is not None:
        if project.current and project.current > 0:
            raise HTTPException(status_code=400, detail="Cannot change goal after donations")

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
                    project_goal=project.goal,
                    currency_code=getattr(project, "currency_code", "USD")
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


# ==================== Донаты ====================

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

@app.post("/api/v1/projects/{project_id}/support", response_model=DonationResponse)
async def support_project(project_id: str, donation_data: DonationCreate, db: Session = Depends(get_db)):
    """Поддержать проект (сделать донат)"""
    project = DatabaseService.get_project_by_id(db, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    donation_dict = donation_data.dict()
    donation_dict["project_id"] = project_id
    donation_dict["status"] = "succeeded"
    # Валюта доната всегда равна валюте проекта (донор донатит в валюте проекта)
    donation_dict["currency_code"] = getattr(project, "currency_code", "USD")
    
    donation = DatabaseService.create_donation(db, donation_dict)

    # Push project creator about a new donation
    if project.creator_id != donation.user_id:
        donor = DatabaseService.get_user_by_id(db, donation.user_id)
        donor_name = donor.name if donor else "Пользователь"
        amount = f"{donation.amount:.0f} {getattr(project, 'currency_code', 'USD')}"
        _send_push_to_user(
            db=db,
            user_id=project.creator_id,
            title="Новый донат",
            body=f"{donor_name} поддержал ваш проект на {amount}.",
            data={
                "type": "new_donation",
                "project_id": str(project_id),
                "donation_id": str(donation.id),
                "amount": str(donation.amount),
            },
        )
    
    # Инвалидация кэша проекта
    cache_service = await get_cache_service()
    await cache_service.delete(f"project:{project_id}")
    await cache_service.delete_pattern("projects:list:*")
    
    # WebSocket уведомление
    await broadcast_message({
        "type": "new_donation",
            "project_id": project_id,
        "donation_id": donation.id,
        "amount": donation.amount
    })
    
    return DonationResponse.from_orm(donation)


# ==================== Загрузка файлов ====================

@app.post("/api/v1/upload/file")
@limiter.limit("20/hour")  # 20 загрузок в час на IP
async def upload_file(request: Request, file: UploadFile = File(...), db: Session = Depends(get_db)):
    """Универсальный endpoint для загрузки любых файлов в БД"""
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
    
    # Проверка размера файла (максимум 100 MB)
    contents = await file.read()
    max_file_size = MAX_FILE_SIZE * 10  # 100 MB
    if len(contents) > max_file_size:
        raise HTTPException(status_code=400, detail=f"File too large. Max size: {max_file_size / 1024 / 1024} MB")
    
    # Сохранение в БД
    filename = f"{datetime.utcnow().timestamp()}_{file.filename or 'file'}"
    filename = "".join(c for c in filename if c.isalnum() or c in "._-")
    
    try:
        media = MediaDB(
            filename=filename,
            content_type=content_type,
            file_type=file_type,
            file_data=contents,
            file_size=len(contents)
        )
        
        db.add(media)
        db.commit()
        db.refresh(media)
        
        logger.info(f"File uploaded to DB: {media.id}, type: {file_type}, size: {len(contents)} bytes")
    except Exception as e:
        logger.error(f"Error saving file to DB: {e}")
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Error saving file: {str(e)}")
    
    # Возвращаем URL для получения медиа из БД
    return {"url": f"/api/v1/media/{media.id}", "filename": filename, "media_id": media.id, "file_type": file_type}

@app.post("/api/v1/upload/image")
@limiter.limit("20/hour")  # 20 загрузок изображений в час
async def upload_image(request: Request, file: UploadFile = File(...), db: Session = Depends(get_db)):
    """Загрузить изображение в БД"""
    if file.content_type not in ALLOWED_IMAGE_TYPES:
        raise HTTPException(status_code=400, detail="Invalid file type")
    
    # Проверка размера файла
    contents = await file.read()
    if len(contents) > MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="File too large")
    
    # Сохранение в БД
    filename = f"{datetime.utcnow().timestamp()}_{file.filename}"
    filename = "".join(c for c in filename if c.isalnum() or c in "._-")
    
    media = MediaDB(
        filename=filename,
        content_type=file.content_type or "image/jpeg",
        file_type="image",
        file_data=contents,
        file_size=len(contents)
    )
    
    db.add(media)
    db.commit()
    db.refresh(media)
    
    logger.info(f"Image uploaded to DB: {media.id}, size: {len(contents)} bytes")
    
    # Возвращаем URL для получения медиа из БД
    return {"url": f"/api/v1/media/{media.id}", "filename": filename, "media_id": media.id}


@app.post("/api/v1/upload/video")
@limiter.limit("10/hour")  # 10 загрузок видео в час (видео больше по размеру)
async def upload_video(request: Request, file: UploadFile = File(...), db: Session = Depends(get_db)):
    """Загрузить видео в БД"""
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
    
    # Проверка размера файла
    contents = await file.read()
    max_video_size = MAX_FILE_SIZE * 10  # 100 MB для видео
    if len(contents) > max_video_size:
        raise HTTPException(status_code=400, detail=f"File too large. Max size: {max_video_size / 1024 / 1024} MB")
    
    # Сохранение в БД
    filename = f"{datetime.utcnow().timestamp()}_{file.filename}"
    filename = "".join(c for c in filename if c.isalnum() or c in "._-")
    
    try:
        media = MediaDB(
            filename=filename,
            content_type=content_type or "video/mp4",
            file_type="video",
            file_data=contents,
            file_size=len(contents)
        )
        
        db.add(media)
        db.commit()
        db.refresh(media)
        
        logger.info(f"Video uploaded to DB: {media.id}, size: {len(contents)} bytes")
    except Exception as e:
        logger.error(f"Error saving video to DB: {e}")
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Error saving video: {str(e)}")
    
    # Возвращаем URL для получения медиа из БД
    return {"url": f"/api/v1/media/{media.id}", "filename": filename, "media_id": media.id}


# ==================== Получение медиа из БД ====================

@app.get("/api/v1/media/{media_id}")
async def get_media(
    media_id: str,
    range_header: Optional[str] = Header(None, alias="range"),
    db: Session = Depends(get_db)
):
    """Получить медиафайл из БД с поддержкой range requests"""
    media = db.query(MediaDB).filter(MediaDB.id == media_id).first()
    if not media:
        raise HTTPException(status_code=404, detail="Media not found")
    
    file_data = media.file_data
    file_size = len(file_data)
    
    # Поддержка range requests для стриминга (важно для больших видео)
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
    
    return StreamingResponse(
        iter([media.file_data]),
        media_type=media.content_type,
        headers={
            "Content-Length": str(media.file_size),
            "Content-Disposition": f'inline; filename="{media.filename}"',
        }
    )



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
async def delete_project_admin(project_id: str, db: Session = Depends(get_db)):
    """Удалить проект через админ-панель"""
    DatabaseService.delete_project(db, project_id)
    
    # Инвалидация кэша
    cache_service = await get_cache_service()
    await cache_service.delete(f"project:{project_id}")
    await cache_service.delete_pattern("projects:list:*")
    await cache_service.delete_pattern("admin:*")  # Инвалидируем кэш админ-панели
    
    return {"message": "Project deleted successfully"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
=======
            <div class="header">
                <h1>🚀 Админ-панель JamikiFund</h1>
                <p>Мониторинг и управление бекендом</p>
            </div>
            
            <div class="stats">
                <div class="stat-card">
                    <h3>Всего проектов</h3>
                    <div class="value">{stats['total_projects']}</div>
                    <div>Активных: {stats['active_projects']}</div>
                </div>
                <div class="stat-card">
                    <h3>Всего пользователей</h3>
                    <div class="value">{stats['total_users']}</div>
                </div>
                <div class="stat-card">
                    <h3>Всего комментариев</h3>
                    <div class="value">{stats['total_comments']}</div>
                </div>
                <div class="stat-card">
                    <h3>Всего донатов</h3>
                    <div class="value">{stats['total_donations']}</div>
                    <div>Сумма: {stats['total_amount']} ₽</div>
                </div>
            </div>
            
            <div class="section">
                <h2>📋 Проекты</h2>
                <table>
                    <thead>
                        <tr>
                            <th>ID</th>
                            <th>Название</th>
                            <th>Цель</th>
                            <th>Собрано</th>
                            <th>Прогресс</th>
                            <th>Действия</th>
                        </tr>
                    </thead>
                    <tbody>
                        {projects_html if projects_html else '<tr><td colspan="6">Нет проектов</td></tr>'}
                    </tbody>
                </table>
            </div>
            
            <div class="section">
                <h2>👥 Пользователи</h2>
                <table>
                    <thead>
                        <tr>
                            <th>ID</th>
                            <th>Имя</th>
                            <th>Email</th>
                            <th>Дата регистрации</th>
                        </tr>
                    </thead>
                    <tbody>
                        {users_html if users_html else '<tr><td colspan="4">Нет пользователей</td></tr>'}
                    </tbody>
                </table>
            </div>
            
            <div class="section">
                <h2>💬 Последние комментарии</h2>
                <table>
                    <thead>
                        <tr>
                            <th>Проект</th>
                            <th>Пользователь</th>
                            <th>Комментарий</th>
                            <th>Дата</th>
                        </tr>
                    </thead>
                    <tbody>
                        {comments_html if comments_html else '<tr><td colspan="4">Нет комментариев</td></tr>'}
                    </tbody>
                </table>
            </div>
        </div>
        
        <script>
            function deleteProject(projectId) {{
                if (confirm('Удалить проект?')) {{
                    fetch(`/api/v1/admin/projects/${{projectId}}`, {{method: 'DELETE'}})
                        .then(r => r.ok ? location.reload() : alert('Ошибка'));
                }}
            }}
            setInterval(() => location.reload(), 30000);
        </script>
    </body>
    </html>
    """


@app.delete("/api/v1/admin/projects/{project_id}")
async def delete_project_admin(project_id: str):
    """Удаление проекта через админ-панель"""
    if project_id not in projects:
        raise HTTPException(status_code=404, detail="Project not found")
    
    del projects[project_id]
    if project_id in comments_by_project:
        del comments_by_project[project_id]
    if project_id in likes_by_project:
        del likes_by_project[project_id]
    if project_id in donations_by_project:
        del donations_by_project[project_id]
    
    await manager.broadcast({"type": "project_deleted", "project_id": project_id})
    return {"success": True, "message": "Project deleted"}


# ----------------------- Root -----------------------
@app.get("/")
async def root():
    return {"status": "ok", "projects": len(projects)}


# - REST: проекты и комментарии (ин‑мемори, без БД)
# - WS: широковещательные уведомления о новых комментариях/обновлениях проекта
"""
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import uuid

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException, UploadFile, File, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from jinja2 import Template
from pydantic import BaseModel
import os
import shutil
from pathlib import Path


# ----------------------- Модели -----------------------
class Project(BaseModel):
    id: str
    title: str
    description: str
    goal: float
    current: float
    created_at: datetime
    category: str = "general"
    video_url: Optional[str] = None
    image_urls: List[str] = []
    creator_id: Optional[str] = None
    creator_name: Optional[str] = None
    creator_avatar: Optional[str] = None
    likes_count: int = 0
    comments_count: int = 0
    supporters_count: int = 0


class Comment(BaseModel):
    id: str
    project_id: str
    user_id: str
    user_name: str
    content: str
    created_at: datetime


class CommentCreate(BaseModel):
    project_id: str
    user_id: str
    user_name: str
    content: str


class ProjectCreate(BaseModel):
    title: str
    description: str
    goal: float
    category: str = "general"
    video_url: Optional[str] = None
    image_urls: List[str] = []
    creator_id: Optional[str] = None
    creator_name: Optional[str] = None
    creator_avatar: Optional[str] = None


class User(BaseModel):
    id: str
    email: str
    name: str
    avatar_url: Optional[str] = None
    created_at: datetime


class UserCreate(BaseModel):
    email: str
    password: str
    name: str


class UserLogin(BaseModel):
    email: str
    password: str


class Like(BaseModel):
    project_id: str
    user_id: str


class Donation(BaseModel):
    project_id: str
    user_id: str
    amount: float
    created_at: datetime


# ----------------------- Данные в памяти -----------------------
projects: Dict[str, Project] = {}
comments_by_project: Dict[str, List[Comment]] = {}
users: Dict[str, User] = {}
likes_by_project: Dict[str, List[str]] = {}  # project_id -> [user_ids]
donations_by_project: Dict[str, List[Donation]] = {}  # project_id -> [donations]
user_sessions: Dict[str, str] = {}  # token -> user_id

# Заполним демо-данными
def _seed():
    p1 = Project(
        id="1",
        title="Demo project",
        description="Локальный демо-проект",
        goal=1000,
        current=200,
        category="demo",
        created_at=datetime.utcnow(),
        video_url="https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/BigBuckBunny.mp4",
        image_urls=["https://picsum.photos/400/600?random=1"],
    )
    projects[p1.id] = p1
    comments_by_project[p1.id] = [
        Comment(
            id=str(uuid.uuid4()),
            project_id=p1.id,
            user_id="demo_user",
            user_name="Demo User",
            content="Удачи проекту!",
            created_at=datetime.utcnow(),
        )
    ]


_seed()


# ----------------------- WS менеджер -----------------------
class ConnectionManager:
    def __init__(self):
        self.active: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active.append(websocket)

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active:
            self.active.remove(websocket)

    async def broadcast(self, message: dict):
        stale = []
        for ws in self.active:
            try:
                await ws.send_json(message)
            except WebSocketDisconnect:
                stale.append(ws)
            except Exception:
                stale.append(ws)
        for ws in stale:
            self.disconnect(ws)


manager = ConnectionManager()


# ----------------------- Настройка папки для файлов -----------------------
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)
(UPLOAD_DIR / "images").mkdir(exist_ok=True)
(UPLOAD_DIR / "videos").mkdir(exist_ok=True)

# ----------------------- Приложение -----------------------
app = FastAPI(title="JamikiFund Local Backend", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Статические файлы
app.mount("/uploads", StaticFiles(directory=str(UPLOAD_DIR)), name="uploads")


# ----------------------- REST -----------------------
@app.get("/api/v1/projects", response_model=List[Project])
async def list_projects():
    result = []
    for project in projects.values():
        project_dict = project.dict()
        project_dict["likes_count"] = len(likes_by_project.get(project.id, []))
        project_dict["comments_count"] = len(comments_by_project.get(project.id, []))
        project_dict["supporters_count"] = len(donations_by_project.get(project.id, []))
        result.append(Project(**project_dict))
    return result


@app.get("/api/v1/projects/{project_id}", response_model=Project)
async def get_project(project_id: str):
    project = projects.get(project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    project_dict = project.dict()
    project_dict["likes_count"] = len(likes_by_project.get(project_id, []))
    project_dict["comments_count"] = len(comments_by_project.get(project_id, []))
    project_dict["supporters_count"] = len(donations_by_project.get(project_id, []))
    return Project(**project_dict)


@app.post("/api/v1/projects", response_model=Project)
async def create_project(payload: ProjectCreate):
    new_id = str(uuid.uuid4())
    project = Project(
        id=new_id,
        title=payload.title,
        description=payload.description,
        goal=payload.goal,
        current=0.0,
        category=payload.category,
        video_url=payload.video_url,
        image_urls=payload.image_urls or [],
        created_at=datetime.utcnow(),
        creator_id=payload.creator_id,
        creator_name=payload.creator_name,
        creator_avatar=payload.creator_avatar,
        likes_count=0,
        comments_count=0,
        supporters_count=0,
    )
    projects[new_id] = project
    comments_by_project[new_id] = []
    likes_by_project[new_id] = []
    donations_by_project[new_id] = []
    await manager.broadcast({"type": "project_created", "project": project.dict()})
    return project
еу

# ----------------------- Загрузка файлов -----------------------
@app.post("/api/v1/upload/image")
async def upload_image(file: UploadFile = File(...)):

    file_ext = Path(file.filename).suffix
    file_id = str(uuid.uuid4())
    file_path = UPLOAD_DIR / "images" / f"{file_id}{file_ext}"
    
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    # Возвращаем относительный URL (клиент добавит базовый URL)
    file_url = f"/uploads/images/{file_id}{file_ext}"
    return {"url": file_url, "filename": file.filename}


@app.post("/api/v1/upload/video")
async def upload_video(file: UploadFile = File(...)):

    file_ext = Path(file.filename).suffix
    file_id = str(uuid.uuid4())
    file_path = UPLOAD_DIR / "videos" / f"{file_id}{file_ext}"
    
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    # Возвращаем URL для доступа к файлу (используем относительный путь)
    file_url = f"/uploads/videos/{file_id}{file_ext}"
    return {"url": file_url, "filename": file.filename}


@app.post("/api/v1/comments", response_model=Comment)
async def add_comment(payload: CommentCreate):
    if payload.project_id not in projects:
        raise HTTPException(status_code=404, detail="Project not found")

    comment = Comment(
        id=str(uuid.uuid4()),
        project_id=payload.project_id,
        user_id=payload.user_id,
        user_name=payload.user_name,
        content=payload.content,
        created_at=datetime.utcnow(),
    )
    comments_by_project.setdefault(payload.project_id, []).append(comment)
    await manager.broadcast({"type": "comment_added", "comment": comment.dict()})
    return comment


@app.get("/api/v1/comments/{project_id}", response_model=List[Comment])
async def list_comments(project_id: str):
    return comments_by_project.get(project_id, [])


# ----------------------- Auth -----------------------
@app.post("/api/v1/auth/register", response_model=User)
async def register(payload: UserCreate):
    # Проверяем, что пользователь не существует
    for user in users.values():
        if user.email == payload.email:
            raise HTTPException(status_code=400, detail="User already exists")
    
    new_id = str(uuid.uuid4())
    user = User(
        id=new_id,
        email=payload.email,
        name=payload.name,
        created_at=datetime.utcnow(),
    )
    users[new_id] = user
    return user


@app.post("/api/v1/auth/login")
async def login(payload: UserLogin):
    # Простая проверка (в реальном приложении нужен хеш пароля)
    # Ищем пользователя по email
    found_user = None
    for user in users.values():
        if user.email == payload.email:
            found_user = user
            break
    
    # Если пользователь не найден, создаем нового (для совместимости)
    if found_user is None:
        new_id = str(uuid.uuid4())
        found_user = User(
            id=new_id,
            email=payload.email,
            name=payload.email.split('@')[0],
            created_at=datetime.utcnow(),
        )
        users[new_id] = found_user
    
    token = str(uuid.uuid4())
    user_sessions[token] = found_user.id
    return {
        "user": found_user.dict(),
        "token": token,
    }


@app.get("/api/v1/users/profile")
async def get_profile(token: str):
    user_id = user_sessions.get(token)
    if not user_id:
        raise HTTPException(status_code=401, detail="Invalid token")
    user = users.get(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@app.get("/api/v1/users")
async def list_users():

    return list(users.values())


# ----------------------- Likes -----------------------
@app.post("/api/v1/projects/{project_id}/like")
async def like_project(project_id: str, user_id: str):
    if project_id not in projects:
        raise HTTPException(status_code=404, detail="Project not found")
    
    if project_id not in likes_by_project:
        likes_by_project[project_id] = []
    
    if user_id not in likes_by_project[project_id]:
        likes_by_project[project_id].append(user_id)
        await manager.broadcast({
            "type": "project_liked",
            "project_id": project_id,
            "user_id": user_id,
        })
    
    return {"liked": True, "likes_count": len(likes_by_project[project_id])}


@app.delete("/api/v1/projects/{project_id}/like")
async def unlike_project(project_id: str, user_id: str):
    if project_id not in projects:
        raise HTTPException(status_code=404, detail="Project not found")
    
    if project_id in likes_by_project and user_id in likes_by_project[project_id]:
        likes_by_project[project_id].remove(user_id)
        await manager.broadcast({
            "type": "project_unliked",
            "project_id": project_id,
            "user_id": user_id,
        })
    
    return {"liked": False, "likes_count": len(likes_by_project.get(project_id, []))}


# ----------------------- Donations -----------------------
class SupportRequest(BaseModel):
    amount: float
    user_id: Optional[str] = "guest"


@app.post("/api/v1/projects/{project_id}/support")
async def support_project(project_id: str, request: SupportRequest):
    if project_id not in projects:
        raise HTTPException(status_code=404, detail="Project not found")
    
    project = projects[project_id]
    project.current += request.amount
    
    donation = Donation(
        project_id=project_id,
        user_id=request.user_id,
        amount=request.amount,
        created_at=datetime.utcnow(),
    )
    
    if project_id not in donations_by_project:
        donations_by_project[project_id] = []
    donations_by_project[project_id].append(donation)
    
    # Обновляем счетчики
    project_dict = project.dict()
    project_dict["likes_count"] = len(likes_by_project.get(project_id, []))
    project_dict["comments_count"] = len(comments_by_project.get(project_id, []))
    project_dict["supporters_count"] = len(donations_by_project[project_id])
    projects[project_id] = Project(**project_dict)
    
    await manager.broadcast({
        "type": "project_supported",
        "project_id": project_id,
        "amount": request.amount,
        "user_id": request.user_id,
    })
    
    return {
        "success": True,
        "current_amount": project.current,
        "donations_count": len(donations_by_project[project_id]),
    }


# ----------------------- WebSocket -----------------------
@app.websocket("/ws/updates")
async def websocket_updates(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            # echo ping/pong
            data = await websocket.receive_json()
            if data.get("type") == "ping":
                await websocket.send_json({"type": "pong"})
    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception:
        manager.disconnect(websocket)


# ----------------------- Админ-панель -----------------------
@app.get("/admin", response_class=HTMLResponse)
async def admin_panel(request: Request):

    try:
        # Собираем статистику
        total_projects = len(projects)
        active_projects = sum(1 for p in projects.values() if p.current < p.goal)
        total_users = len(users)
        total_comments = sum(len(comments) for comments in comments_by_project.values())
        total_donations = sum(len(donations) for donations in donations_by_project.values())
        total_amount = sum(
            sum(d.amount for d in donations)
            for donations in donations_by_project.values()
        )
        
        # Получаем последние комментарии
        recent_comments = []
        for project_id, comments_list in comments_by_project.items():
            for comment in comments_list:
                recent_comments.append(comment)
        recent_comments.sort(key=lambda x: x.created_at, reverse=True)
        
        # Сортируем проекты по дате создания
        projects_list = sorted(projects.values(), key=lambda x: x.created_at, reverse=True)
        users_list = sorted(users.values(), key=lambda x: x.created_at, reverse=True)
        
        stats = {
            "total_projects": total_projects,
            "active_projects": active_projects,
            "total_users": total_users,
            "total_comments": total_comments,
            "total_donations": total_donations,
            "total_amount": round(total_amount, 2),
        }
        
        # Загружаем и рендерим шаблон
        base_dir = Path(__file__).parent
        template_path = base_dir / "templates" / "admin.html"
        
        if template_path.exists():
            with open(template_path, "r", encoding="utf-8") as f:
                template_content = f.read()
            
            template = Template(template_content)
            html_content = template.render(
                stats=stats,
                projects=projects_list,
                users=users_list,
                recent_comments=recent_comments[:20],
            )
            return HTMLResponse(content=html_content)
        else:
            # Если шаблон не найден, возвращаем простую HTML страницу
            return HTMLResponse(content=_generate_simple_admin_html(stats, projects_list, users_list, recent_comments[:20]))
    except Exception as e:
        error_html = f"
        <html>
        <head><title>Ошибка админ-панели</title></head>
        <body>
            <h1>Ошибка загрузки админ-панели</h1>
            <p>{str(e)}</p>
            <p>Путь к шаблону: {template_path if 'template_path' in locals() else 'не определен'}</p>
        </body>
        </html>
        """
        # return HTMLResponse(content=error_html, status_code=500)


def _generate_simple_admin_html(stats, projects_list, users_list, recent_comments):
    """Генерирует простую HTML страницу админ-панели"""
    projects_html = ""
    for p in projects_list[:10]:
        progress = (p.current / p.goal * 100) if p.goal > 0 else 0
        projects_html += f"""
        <tr>
            <td>{p.id[:8]}...</td>
            <td>{p.title[:30]}</td>
            <td>{p.goal} ₽</td>
            <td>{p.current} ₽</td>
            <td>{progress:.1f}%</td>
            <td><button onclick="deleteProject('{p.id}')">Удалить</button></td>
        </tr>
        """
    
    users_html = ""
    for u in users_list[:10]:
        users_html += f"""
        <tr>
            <td>{u.id[:8]}...</td>
            <td>{u.name}</td>
            <td>{u.email}</td>
            <td>{u.created_at.strftime('%d.%m.%Y')}</td>
        </tr>
        """
    
    comments_html = ""
    for c in recent_comments[:10]:
        comments_html += f"""
        <tr>
            <td>{c.project_id[:8]}...</td>
            <td>{c.user_name}</td>
            <td>{c.content[:50]}</td>
            <td>{c.created_at.strftime('%d.%m.%Y %H:%M')}</td>
        </tr>
        """
    
    return f"""
    <!DOCTYPE html>
    <html lang="ru">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Админ-панель JamikiFund</title>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 20px; background: #f5f5f5; }}
            .container {{ max-width: 1200px; margin: 0 auto; }}
            .header {{ background: white; padding: 20px; border-radius: 10px; margin-bottom: 20px; }}
            .stats {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 15px; margin-bottom: 20px; }}
            .stat-card {{ background: white; padding: 20px; border-radius: 10px; }}
            .stat-card h3 {{ margin: 0 0 10px 0; color: #666; font-size: 14px; }}
            .stat-card .value {{ font-size: 32px; font-weight: bold; color: #333; }}
            .section {{ background: white; padding: 20px; border-radius: 10px; margin-bottom: 20px; }}
            .section h2 {{ margin-top: 0; }}
            table {{ width: 100%; border-collapse: collapse; }}
            th, td {{ padding: 10px; text-align: left; border-bottom: 1px solid #eee; }}
            th {{ background: #f8f9fa; font-weight: 600; }}
            button {{ background: #f44336; color: white; border: none; padding: 5px 10px; border-radius: 5px; cursor: pointer; }}
            button:hover {{ background: #d32f2f; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>🚀 Админ-панель JamikiFund</h1>
                <p>Мониторинг и управление бекендом</p>
            </div>
            
            <div class="stats">
                <div class="stat-card">
                    <h3>Всего проектов</h3>
                    <div class="value">{stats['total_projects']}</div>
                    <div>Активных: {stats['active_projects']}</div>
                </div>
                <div class="stat-card">
                    <h3>Всего пользователей</h3>
                    <div class="value">{stats['total_users']}</div>
                </div>
                <div class="stat-card">
                    <h3>Всего комментариев</h3>
                    <div class="value">{stats['total_comments']}</div>
                </div>
                <div class="stat-card">
                    <h3>Всего донатов</h3>
                    <div class="value">{stats['total_donations']}</div>
                    <div>Сумма: {stats['total_amount']} ₽</div>
                </div>
            </div>
            
            <div class="section">
                <h2>📋 Проекты</h2>
                <table>
                    <thead>
                        <tr>
                            <th>ID</th>
                            <th>Название</th>
                            <th>Цель</th>
                            <th>Собрано</th>
                            <th>Прогресс</th>
                            <th>Действия</th>
                        </tr>
                    </thead>
                    <tbody>
                        {projects_html if projects_html else '<tr><td colspan="6">Нет проектов</td></tr>'}
                    </tbody>
                </table>
            </div>
            
            <div class="section">
                <h2>👥 Пользователи</h2>
                <table>
                    <thead>
                        <tr>
                            <th>ID</th>
                            <th>Имя</th>
                            <th>Email</th>
                            <th>Дата регистрации</th>
                        </tr>
                    </thead>
                    <tbody>
                        {users_html if users_html else '<tr><td colspan="4">Нет пользователей</td></tr>'}
                    </tbody>
                </table>
            </div>
            
            <div class="section">
                <h2>💬 Последние комментарии</h2>
                <table>
                    <thead>
                        <tr>
                            <th>Проект</th>
                            <th>Пользователь</th>
                            <th>Комментарий</th>
                            <th>Дата</th>
                        </tr>
                    </thead>
                    <tbody>
                        {comments_html if comments_html else '<tr><td colspan="4">Нет комментариев</td></tr>'}
                    </tbody>
                </table>
            </div>
        </div>
        
        <script>
            function deleteProject(projectId) {{
                if (confirm('Удалить проект?')) {{
                    fetch(`/api/v1/admin/projects/${{projectId}}`, {{method: 'DELETE'}})
                        .then(r => r.ok ? location.reload() : alert('Ошибка'));
                }}
            }}
            setInterval(() => location.reload(), 30000);
        </script>
    </body>
    </html>
    """


@app.delete("/api/v1/admin/projects/{project_id}")
async def delete_project_admin(project_id: str):
    """Удаление проекта через админ-панель"""
    if project_id not in projects:
        raise HTTPException(status_code=404, detail="Project not found")
    
    del projects[project_id]
    if project_id in comments_by_project:
        del comments_by_project[project_id]
    if project_id in likes_by_project:
        del likes_by_project[project_id]
    if project_id in donations_by_project:
        del donations_by_project[project_id]
    
    await manager.broadcast({"type": "project_deleted", "project_id": project_id})
    return {"success": True, "message": "Project deleted"}


# ----------------------- Root -----------------------
@app.get("/")
async def root():
    return {"status": "ok", "projects": len(projects)}
>>>>>>> Stashed changes
