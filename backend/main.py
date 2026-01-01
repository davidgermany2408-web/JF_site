
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import uuid
import logging

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException, UploadFile, File, Request, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from jinja2 import Environment, FileSystemLoader
from pydantic import BaseModel
from sqlalchemy.orm import Session
import os
import shutil
from pathlib import Path
import bcrypt
import jwt

# Импорты для БД
from database import get_db, init_db, check_db_connection, SessionLocal
from db_service import DatabaseService
from models_db import UserDB, ProjectDB, CommentDB, DonationDB, LikeDB, SessionDB
from config import (
    ALLOWED_ORIGINS, JWT_SECRET_KEY, JWT_ALGORITHM, JWT_EXPIRATION_HOURS,
    ENVIRONMENT, DEBUG, DATABASE_URL
)
from utils import (
    user_db_to_dict, project_db_to_dict, comment_db_to_dict, donation_db_to_dict,
    hash_password, verify_password, create_access_token, decode_jwt_token
)
from cache_service import get_cache_service, close_cache_service

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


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
    bio: Optional[str] = None
    phone: Optional[str] = None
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
    allow_origins=ALLOWED_ORIGINS if "*" not in ALLOWED_ORIGINS else ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Статические файлы
app.mount("/uploads", StaticFiles(directory=str(UPLOAD_DIR)), name="uploads")

# ----------------------- Redis кэш -----------------------
@app.on_event("startup")
async def startup_event():
    """Инициализация при старте приложения"""
    # Инициализируем таблицы БД
    try:
        init_db()
        logger.info("✅ База данных инициализирована")
    except Exception as e:
        logger.error(f"❌ Ошибка инициализации БД: {e}")
        # Продолжаем запуск, возможно таблицы уже созданы
    
    # Подключаемся к Redis
    try:
        cache_service = await get_cache_service()
        logger.info("✅ Redis подключен")
    except Exception as e:
        logger.warning(f"⚠️ Redis не подключен: {e}")
    
    logger.info("✅ Приложение запущено")

@app.on_event("shutdown")
async def shutdown_event():
    """Очистка при завершении приложения"""
    # Отключаемся от Redis
    await close_cache_service()
    logger.info("Application stopped")


# ----------------------- REST -----------------------
@app.get("/api/v1/projects", response_model=List[Project])
async def list_projects(db: Session = Depends(get_db)):
    """Получить список опубликованных проектов"""
    cache_service = await get_cache_service()
    cache_key = "projects:published"
    
    # Пытаемся получить из кэша
    cached_result = await cache_service.get(cache_key)
    if cached_result:
        return [Project(**item) for item in cached_result]
    
    # Получаем из БД
    db_service = DatabaseService(db)
    projects_db = db_service.get_published_projects()
    result = []
    for project_db in projects_db:
        project_dict = project_db_to_dict(project_db)
        result.append(Project(**project_dict))
    
    # Сохраняем в кэш на 5 минут
    await cache_service.set(cache_key, [p.dict() for p in result], ttl=300)
    
    return result


@app.get("/api/v1/projects/{project_id}", response_model=Project)
async def get_project(project_id: str, db: Session = Depends(get_db)):
    """Получить проект по ID"""
    cache_service = await get_cache_service()
    cache_key = f"project:{project_id}"
    
    # Пытаемся получить из кэша
    cached_result = await cache_service.get(cache_key)
    if cached_result:
        return Project(**cached_result)
    
    # Получаем из БД
    db_service = DatabaseService(db)
    project_db = db_service.get_project(project_id)
    if not project_db:
        raise HTTPException(status_code=404, detail="Project not found")
    project_dict = project_db_to_dict(project_db)
    project = Project(**project_dict)
    
    # Сохраняем в кэш на 10 минут
    await cache_service.set(cache_key, project.dict(), ttl=600)
    
    return project


@app.post("/api/v1/projects", response_model=Project)
async def create_project(payload: ProjectCreate, db: Session = Depends(get_db)):
    """Создать новый проект"""
    db_service = DatabaseService(db)
    project_data = {
        "title": payload.title,
        "description": payload.description,
        "goal": payload.goal,
        "category": payload.category,
        "video_url": payload.video_url,
        "image_urls": payload.image_urls or [],
        "creator_id": payload.creator_id,
        "creator_name": payload.creator_name,
        "creator_avatar": payload.creator_avatar,
    }
    project_db = db_service.create_project(project_data)
    project_dict = project_db_to_dict(project_db)
    project = Project(**project_dict)
    
    # Инвалидируем кэш списка проектов
    cache_service = await get_cache_service()
    await cache_service.delete("projects:published")
    await cache_service.delete_pattern("projects:*")
    
    await manager.broadcast({"type": "project_created", "project": project_dict})
    return project


@app.get("/api/v1/projects/mine", response_model=List[Project])
async def get_my_projects(user_id: str, db: Session = Depends(get_db)):
    """Получить проекты текущего пользователя"""
    db_service = DatabaseService(db)
    
    # Проверяем, что пользователь существует
    user_db = db_service.get_user(user_id)
    if not user_db:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Получаем проекты пользователя
    projects_db = db_service.get_user_projects(user_id)
    result = []
    for project_db in projects_db:
        project_dict = project_db_to_dict(project_db)
        result.append(Project(**project_dict))
    return result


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
async def add_comment(payload: CommentCreate, db: Session = Depends(get_db)):
    """Добавить комментарий к проекту"""
    db_service = DatabaseService(db)
    # Проверяем, что проект существует
    project_db = db_service.get_project(payload.project_id)
    if not project_db:
        raise HTTPException(status_code=404, detail="Project not found")
    
    comment_db = db_service.create_comment(
        project_id=payload.project_id,
        user_id=payload.user_id,
        user_name=payload.user_name,
        content=payload.content
    )
    comment_dict = comment_db_to_dict(comment_db)
    await manager.broadcast({"type": "comment_added", "comment": comment_dict})
    return Comment(**comment_dict)


@app.get("/api/v1/comments/{project_id}", response_model=List[Comment])
async def list_comments(project_id: str, db: Session = Depends(get_db)):
    """Получить комментарии проекта"""
    db_service = DatabaseService(db)
    comments_db = db_service.get_comments(project_id)
    result = []
    for comment_db in comments_db:
        comment_dict = comment_db_to_dict(comment_db)
        result.append(Comment(**comment_dict))
    return result


# ----------------------- Auth -----------------------
@app.post("/api/v1/auth/register", response_model=User)
async def register(payload: UserCreate, db: Session = Depends(get_db)):
    """Регистрация нового пользователя"""
    db_service = DatabaseService(db)
    
    # Проверяем, что пользователь не существует
    existing_user = db_service.get_user_by_email(payload.email)
    if existing_user:
        raise HTTPException(status_code=400, detail="User already exists")
    
    # Хешируем пароль
    password_hash = hash_password(payload.password)
    
    # Создаем пользователя
    user_db = db_service.create_user(
        email=payload.email,
        name=payload.name,
        password_hash=password_hash
    )
    
    user_dict = user_db_to_dict(user_db)
    return User(**user_dict)


@app.post("/api/v1/auth/login")
async def login(payload: UserLogin, db: Session = Depends(get_db)):
    """Вход пользователя"""
    db_service = DatabaseService(db)
    
    # Ищем пользователя по email
    user_db = db_service.get_user_by_email(payload.email)
    if not user_db:
        raise HTTPException(status_code=401, detail="Invalid email or password")
    
    # Проверяем пароль
    if not user_db.password_hash or not verify_password(payload.password, user_db.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    
    # Создаем JWT токен
    token = create_access_token({"user_id": user_db.id, "email": user_db.email})
    
    # Создаем сессию (опционально, для отслеживания устройств)
    db_service.create_session(token, user_db.id)
    
    user_dict = user_db_to_dict(user_db)
    return {
        "user": user_dict,
        "token": token,
    }


@app.get("/api/v1/users/profile")
async def get_profile(token: str, db: Session = Depends(get_db)):
    """Получить профиль пользователя по токену"""
    # Декодируем токен
    payload = decode_jwt_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    user_id = payload.get("user_id")
    if not user_id:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    db_service = DatabaseService(db)
    user_db = db_service.get_user(user_id)
    if not user_db:
        raise HTTPException(status_code=404, detail="User not found")
    
    user_dict = user_db_to_dict(user_db)
    return User(**user_dict)


@app.get("/api/v1/users")
async def list_users(db: Session = Depends(get_db)):
    """Получить список всех пользователей"""
    db_service = DatabaseService(db)
    users_db = db_service.get_all_users()
    result = []
    for user_db in users_db:
        user_dict = user_db_to_dict(user_db)
        result.append(User(**user_dict))
    return result


class UserUpdate(BaseModel):
    name: Optional[str] = None
    avatar_url: Optional[str] = None
    bio: Optional[str] = None
    phone: Optional[str] = None


@app.patch("/api/v1/users/{user_id}", response_model=User)
async def update_user(user_id: str, payload: UserUpdate, db: Session = Depends(get_db)):
    """Обновить профиль пользователя"""
    db_service = DatabaseService(db)
    
    # Преобразуем payload в словарь, исключая None значения
    update_data = {}
    if payload.name is not None:
        update_data["name"] = payload.name
    if payload.avatar_url is not None:
        update_data["avatar_url"] = payload.avatar_url
    if payload.bio is not None:
        update_data["bio"] = payload.bio
    if payload.phone is not None:
        update_data["phone"] = payload.phone
    
    user_db = db_service.update_user(user_id, **update_data)
    if not user_db:
        raise HTTPException(status_code=404, detail="User not found")
    
    user_dict = user_db_to_dict(user_db)
    return User(**user_dict)


# ----------------------- Likes -----------------------
@app.post("/api/v1/projects/{project_id}/like")
async def like_project(project_id: str, user_id: str, db: Session = Depends(get_db)):
    """Лайкнуть проект"""
    db_service = DatabaseService(db)
    
    # Проверяем, что проект существует
    project_db = db_service.get_project(project_id)
    if not project_db:
        raise HTTPException(status_code=404, detail="Project not found")
    
    # Добавляем лайк
    liked = db_service.like_project(project_id, user_id)
    if liked:
        await manager.broadcast({
            "type": "project_liked",
            "project_id": project_id,
            "user_id": user_id,
        })
        # Обновляем статистику проекта
        db_service.update_project_stats(project_id)
    
    # Получаем обновленный проект для подсчета лайков
    project_db = db_service.get_project(project_id)
    likes_count = project_db.likes_count if project_db else 0
    
    return {"liked": True, "likes_count": likes_count}


@app.delete("/api/v1/projects/{project_id}/like")
async def unlike_project(project_id: str, user_id: str, db: Session = Depends(get_db)):
    """Убрать лайк с проекта"""
    db_service = DatabaseService(db)
    
    # Проверяем, что проект существует
    project_db = db_service.get_project(project_id)
    if not project_db:
        raise HTTPException(status_code=404, detail="Project not found")
    
    # Удаляем лайк
    unliked = db_service.unlike_project(project_id, user_id)
    if unliked:
        await manager.broadcast({
            "type": "project_unliked",
            "project_id": project_id,
            "user_id": user_id,
        })
        # Обновляем статистику проекта
        db_service.update_project_stats(project_id)
    
    # Получаем обновленный проект для подсчета лайков
    project_db = db_service.get_project(project_id)
    likes_count = project_db.likes_count if project_db else 0
    
    return {"liked": False, "likes_count": likes_count}


# ----------------------- Donations -----------------------
class SupportRequest(BaseModel):
    amount: float
    user_id: Optional[str] = "guest"


@app.post("/api/v1/projects/{project_id}/support")
async def support_project(project_id: str, request: SupportRequest, db: Session = Depends(get_db)):
    """Поддержать проект (сделать донат)"""
    db_service = DatabaseService(db)
    
    # Проверяем, что проект существует
    project_db = db_service.get_project(project_id)
    if not project_db:
        raise HTTPException(status_code=404, detail="Project not found")
    
    # Создаем донат (это также обновит сумму проекта)
    donation_db = db_service.create_donation(
        project_id=project_id,
        user_id=request.user_id,
        amount=request.amount
    )
    
    # Получаем обновленный проект
    project_db = db_service.get_project(project_id)
    if not project_db:
        raise HTTPException(status_code=404, detail="Project not found")
    
    # Получаем количество донатов
    donations = db_service.get_donations(project_id)
    
    await manager.broadcast({
        "type": "project_supported",
        "project_id": project_id,
        "amount": request.amount,
        "user_id": request.user_id,
    })
    
    return {
        "success": True,
        "current_amount": project_db.current,
        "donations_count": len(donations),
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
async def admin_panel(request: Request, db: Session = Depends(get_db)):
    """Админ-панель для мониторинга бекенда"""
    try:
        db_service = DatabaseService(db)
        
        # Собираем статистику из БД
        all_projects_db = db_service.get_all_projects()
        total_projects = len(all_projects_db)
        active_projects = sum(1 for p in all_projects_db if p.current < p.goal)
        
        all_users_db = db_service.get_all_users()
        total_users = len(all_users_db)
        
        all_comments_db = db_service.get_all_comments()
        total_comments = len(all_comments_db)
        
        all_donations_db = db_service.get_all_donations()
        total_donations = len(all_donations_db)
        total_amount = db_service.get_total_donations_amount()
        
        # Получаем последние комментарии (уже отсортированы в БД)
        recent_comments_db = db_service.get_recent_comments(limit=20)
        
        # Сортируем проекты по дате создания (уже отсортированы в БД)
        projects_list_db = all_projects_db
        users_list_db = all_users_db  # Уже отсортированы в БД
        
        # Добавляем status к проектам для шаблона
        projects_with_status = []
        for p_db in projects_list_db:
            p_dict = project_db_to_dict(p_db)
            # Определяем статус на основе текущей суммы и цели
            if p_db.current >= p_db.goal:
                p_dict['status'] = 'completed'
            elif p_db.current > 0:
                p_dict['status'] = 'active'
            else:
                p_dict['status'] = 'pending'
            # Добавляем поле updated_at для шаблона
            p_dict['updated_at'] = p_db.updated_at
            projects_with_status.append(p_dict)
        
        stats = {
            "projects": {
                "total": total_projects,
                "pending": sum(1 for p in projects_with_status if p.get('status') == 'pending'),
                "approved": sum(1 for p in projects_with_status if p.get('status') == 'active' or p.get('status') == 'completed'),
                "rejected": 0,
            },
            "users": {
                "total": total_users,
            },
            "comments": {
                "total": total_comments,
                "active": total_comments,
            },
            "donations": {
                "total": total_donations,
                "total_amount": round(total_amount, 2),
                "recent_7days": 0,
                "recent_amount": round(db_service.get_recent_donations_amount(days=7), 2),
            },
        }
        
        # Загружаем и рендерим шаблон
        base_dir = Path(__file__).parent
        template_path = base_dir / "templates" / "admin.html"
        
        if template_path.exists():
            with open(template_path, "r", encoding="utf-8") as f:
                template_content = f.read()
            
            # Создаем Environment с кастомным фильтром для форматирования дат
            # Используем FileSystemLoader, который уже настроен в начале файла
            base_dir = Path(__file__).parent
            templates_dir = base_dir / "templates"
            env = Environment(loader=FileSystemLoader(templates_dir))
            
            def format_datetime(value, format_string='%d.%m.%Y %H:%M'):
                """Форматирует datetime в строку"""
                if value is None:
                    return ''
                if isinstance(value, str):
                    try:
                        # Пытаемся распарсить ISO формат
                        value = datetime.fromisoformat(value.replace('Z', '+00:00'))
                    except:
                        return value
                if isinstance(value, datetime):
                    return value.strftime(format_string)
                return str(value)
            
            env.filters['format_datetime'] = format_datetime
            
            template = env.get_template("admin.html")
            
            # Подготавливаем данные для шаблона
            # Преобразуем donations_by_project в формат для шаблона
            all_donations = {}
            donations_by_project_dict = db_service.get_donations_by_project()
            for project_id, donations_list_db in donations_by_project_dict.items():
                donations_dict = []
                for donation_db in donations_list_db:
                    donation_dict = donation_db_to_dict(donation_db)
                    # Добавляем user_name
                    user_db = db_service.get_user(donation_db.user_id)
                    donation_dict['user_name'] = user_db.name if user_db else donation_db.user_id
                    donations_dict.append(donation_dict)
                all_donations[project_id] = donations_dict
            
            # Преобразуем комментарии и пользователей в словари для шаблона
            recent_comments_dict = []
            for comment_db in recent_comments_db:
                comment_dict = comment_db_to_dict(comment_db)
                comment_dict['is_deleted'] = comment_db.is_deleted
                recent_comments_dict.append(comment_dict)
            
            users_dict = []
            for user_db in users_list_db:
                user_dict = user_db_to_dict(user_db)
                users_dict.append(user_dict)
            
            html_content = template.render(
                stats=stats,
                projects=projects_with_status,
                users=users_dict,
                recent_comments=recent_comments_dict,
                all_donations=all_donations,
            )
            return HTMLResponse(content=html_content)
        else:
            # Если шаблон не найден, возвращаем простую HTML страницу
            projects_list_pydantic = [Project(**project_db_to_dict(p_db)) for p_db in projects_list_db[:10]]
            users_list_pydantic = [User(**user_db_to_dict(u_db)) for u_db in users_list_db[:10]]
            comments_list_pydantic = [Comment(**comment_db_to_dict(c_db)) for c_db in recent_comments_db[:10]]
            return HTMLResponse(content=_generate_simple_admin_html(stats, projects_list_pydantic, users_list_pydantic, comments_list_pydantic))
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
async def delete_project_admin(project_id: str, db: Session = Depends(get_db)):
    """Удаление проекта через админ-панель"""
    db_service = DatabaseService(db)
    
    # Проверяем, что проект существует
    project_db = db_service.get_project(project_id)
    if not project_db:
        raise HTTPException(status_code=404, detail="Project not found")
    
    # Удаляем проект (каскадное удаление комментариев, лайков и донатов через БД)
    db_service.delete_project(project_id)
    
    await manager.broadcast({"type": "project_deleted", "project_id": project_id})
    return {"success": True, "message": "Project deleted"}


# ----------------------- Root -----------------------
@app.get("/")
async def root():
    return {"status": "ok", "message": "JamikiFund API"}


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
