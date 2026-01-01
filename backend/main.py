
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import uuid

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException, UploadFile, File, Request, Query, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from jinja2 import Template, Environment
from pydantic import BaseModel
from sqlalchemy.orm import Session
import os
import shutil
from pathlib import Path

# Импорты для работы с БД
from database import get_db, init_db, Base, engine
from models_db import UserDB, ProjectDB, CommentDB, DonationDB, LikeDB, SessionDB
from db_service import DatabaseService
from cache_service import cache_service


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
    is_published: bool = False  # Проект опубликован (прошел модерацию)
    moderation_status: str = "pending"  # pending, approved, rejected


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


# In-memory хранилище удалено - используется только PostgreSQL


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

# Инициализация БД и Redis при старте
@app.on_event("startup")
async def startup_event():
    """Инициализация БД и Redis при запуске приложения"""
    try:
        init_db()
        print("✅ База данных инициализирована")
    except Exception as e:
        print(f"❌ Критическая ошибка инициализации БД: {e}")
        raise  # Останавливаем приложение, если БД не работает
    
    # Проверка Redis (уже инициализирован в cache_service)
    if cache_service and cache_service.enabled:
        print("✅ Redis подключен и готов к работе")
    else:
        print("⚠️ Redis недоступен, кэширование отключено")


# ----------------------- REST -----------------------
@app.get("/api/v1/projects", response_model=List[Project])
async def list_projects(
    limit: int = 100,
    offset: int = 0,
    db: Session = Depends(get_db)
):
    """Получить список опубликованных проектов (с кэшированием)"""
    # Проверяем кэш
    if cache_service and cache_service.enabled:
        cached = cache_service.get_projects(limit=limit, offset=offset)
        if cached is not None:
            return [Project(**p) for p in cached]
    
    # Используем БД
    db_service = DatabaseService(db)
    db_projects = db_service.get_published_projects(limit=limit, offset=offset)
    result = []
    for p in db_projects:
        project_dict = {
            "id": p.id,
            "title": p.title,
            "description": p.description,
            "goal": p.goal,
            "current": p.current,
            "created_at": p.created_at,
            "category": p.category,
            "video_url": p.video_url,
            "image_urls": p.image_urls or [],
            "creator_id": p.creator_id,
            "creator_name": p.creator_name,
            "creator_avatar": p.creator_avatar,
            "likes_count": p.likes_count,
            "comments_count": p.comments_count,
            "supporters_count": p.supporters_count,
            "is_published": p.is_published,
            "moderation_status": p.moderation_status
        }
        result.append(Project(**project_dict))
    
    # Сохраняем в кэш
    if cache_service and cache_service.enabled:
        cache_service.set_projects([p.dict() for p in result], limit=limit, offset=offset)
    
    return result


@app.get("/api/v1/projects/{project_id}", response_model=Project)
async def get_project(
    project_id: str,
    db: Session = Depends(get_db)
):
    """Получить проект по ID (с кэшированием)"""
    # Проверяем кэш
    if cache_service and cache_service.enabled:
        cached = cache_service.get_project(project_id)
        if cached is not None:
            return Project(**cached)
    
    # Используем БД
    db_service = DatabaseService(db)
    db_project = db_service.get_project(project_id)
    if not db_project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    project_dict = {
        "id": db_project.id,
        "title": db_project.title,
        "description": db_project.description,
        "goal": db_project.goal,
        "current": db_project.current,
        "created_at": db_project.created_at,
        "category": db_project.category,
        "video_url": db_project.video_url,
        "image_urls": db_project.image_urls or [],
        "creator_id": db_project.creator_id,
        "creator_name": db_project.creator_name,
        "creator_avatar": db_project.creator_avatar,
        "likes_count": db_project.likes_count,
        "comments_count": db_project.comments_count,
        "supporters_count": db_project.supporters_count,
        "is_published": db_project.is_published,
        "moderation_status": db_project.moderation_status
    }
    project = Project(**project_dict)
    
    # Сохраняем в кэш
    if cache_service and cache_service.enabled:
        cache_service.set_project(project_dict)
    
    return project


@app.post("/api/v1/projects", response_model=Project)
async def create_project(
    payload: ProjectCreate,
    db: Session = Depends(get_db)
):
    """Создать новый проект (по умолчанию на модерации)"""
    # Используем БД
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
    db_project = db_service.create_project(project_data)
    
    # Преобразуем в Pydantic модель
    project = Project(
        id=db_project.id,
        title=db_project.title,
        description=db_project.description,
        goal=db_project.goal,
        current=db_project.current,
        created_at=db_project.created_at,
        category=db_project.category,
        video_url=db_project.video_url,
        image_urls=db_project.image_urls or [],
        creator_id=db_project.creator_id,
        creator_name=db_project.creator_name,
        creator_avatar=db_project.creator_avatar,
        likes_count=db_project.likes_count,
        comments_count=db_project.comments_count,
        supporters_count=db_project.supporters_count,
        is_published=db_project.is_published,
        moderation_status=db_project.moderation_status
    )
    
    # Инвалидируем кэш
    if cache_service and cache_service.enabled:
        cache_service.invalidate_projects()
    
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
async def add_comment(
    payload: CommentCreate,
    db: Session = Depends(get_db)
):
    """Добавить комментарий к проекту"""
    # Проверяем существование проекта
    db_service = DatabaseService(db)
    project = db_service.get_project(payload.project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    # Создаем комментарий
    db_comment = db_service.create_comment(
        project_id=payload.project_id,
        user_id=payload.user_id,
        user_name=payload.user_name,
        content=payload.content
    )
    
    # Преобразуем в Pydantic модель
    comment = Comment(
        id=db_comment.id,
        project_id=db_comment.project_id,
        user_id=db_comment.user_id,
        user_name=db_comment.user_name,
        content=db_comment.content,
        created_at=db_comment.created_at
    )
    
    # Инвалидируем кэш комментариев
    if cache_service and cache_service.enabled:
        cache_service.invalidate_comments(payload.project_id)
    
    await manager.broadcast({"type": "comment_added", "comment": comment.dict()})
    return comment


@app.get("/api/v1/comments/{project_id}", response_model=List[Comment])
async def list_comments(
    project_id: str,
    db: Session = Depends(get_db)
):
    """Получить комментарии проекта"""
    # Проверяем кэш
    if cache_service and cache_service.enabled:
        cached = cache_service.get_comments(project_id)
        if cached is not None:
            return [Comment(**c) for c in cached]
    
    # Используем БД
    db_service = DatabaseService(db)
    db_comments = db_service.get_comments(project_id)
    result = []
    for c in db_comments:
        result.append(Comment(
            id=c.id,
            project_id=c.project_id,
            user_id=c.user_id,
            user_name=c.user_name,
            content=c.content,
            created_at=c.created_at
        ))
    
    # Сохраняем в кэш
    if cache_service and cache_service.enabled:
        cache_service.set_comments(project_id, [c.dict() for c in result])
    
    return result


# ----------------------- Auth -----------------------
# Старые эндпоинты аутентификации удалены - используется только AuthServiceFastApi
# с эндпоинтами /auth/session, /auth/login, /auth/register и т.д.


# ----------------------- Likes -----------------------
@app.post("/api/v1/projects/{project_id}/like")
async def like_project(
    project_id: str,
    user_id: str,
    db: Session = Depends(get_db)
):
    """Лайкнуть проект"""
    db_service = DatabaseService(db)
    
    # Проверяем существование проекта
    project = db_service.get_project(project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    # Лайкаем проект
    liked = db_service.like_project(project_id, user_id)
    if not liked:
        # Уже лайкнуто
        likes_count = db_service.get_project(project_id).likes_count
        return {"liked": True, "likes_count": likes_count}
    
    # Инвалидируем кэш
    if cache_service and cache_service.enabled:
        cache_service.invalidate_project(project_id)
    
    await manager.broadcast({
        "type": "project_liked",
        "project_id": project_id,
        "user_id": user_id,
    })
    
    # Получаем обновленный проект
    updated_project = db_service.get_project(project_id)
    return {"liked": True, "likes_count": updated_project.likes_count}


@app.delete("/api/v1/projects/{project_id}/like")
async def unlike_project(
    project_id: str,
    user_id: str,
    db: Session = Depends(get_db)
):
    """Убрать лайк с проекта"""
    db_service = DatabaseService(db)
    
    # Проверяем существование проекта
    project = db_service.get_project(project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    # Убираем лайк
    unliked = db_service.unlike_project(project_id, user_id)
    
    # Инвалидируем кэш
    if cache_service and cache_service.enabled:
        cache_service.invalidate_project(project_id)
    
    if unliked:
        await manager.broadcast({
            "type": "project_unliked",
            "project_id": project_id,
            "user_id": user_id,
        })
    
    # Получаем обновленный проект
    updated_project = db_service.get_project(project_id)
    return {"liked": False, "likes_count": updated_project.likes_count}


# ----------------------- Donations -----------------------
class SupportRequest(BaseModel):
    amount: float
    user_id: Optional[str] = "guest"


@app.post("/api/v1/projects/{project_id}/support")
async def support_project(
    project_id: str,
    request: SupportRequest,
    db: Session = Depends(get_db)
):
    """Поддержать проект (сделать донат)"""
    db_service = DatabaseService(db)
    
    # Проверяем существование проекта
    project = db_service.get_project(project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    # Создаем донат
    donation = db_service.create_donation(
        project_id=project_id,
        user_id=request.user_id,
        amount=request.amount
    )
    
    # Получаем обновленный проект
    updated_project = db_service.get_project(project_id)
    
    # Инвалидируем кэш
    if cache_service and cache_service.enabled:
        cache_service.invalidate_project(project_id)
        cache_service.invalidate_projects()
    
    await manager.broadcast({
        "type": "project_supported",
        "project_id": project_id,
        "amount": request.amount,
        "user_id": request.user_id,
    })
    
    return {
        "success": True,
        "current_amount": updated_project.current,
        "donations_count": updated_project.supporters_count,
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
async def admin_panel(
    request: Request,
    db: Session = Depends(get_db)
):
    """Админ-панель для мониторинга бекенда"""
    try:
        db_service = DatabaseService(db)
        
        # Получаем все данные из БД
        all_projects = db_service.get_all_projects()
        all_users = db_service.get_all_users()
        all_comments = db_service.get_all_comments()
        all_donations = db_service.get_all_donations()
        donations_by_project_dict = db_service.get_donations_by_project()
        
        # Статистика по проектам
        total_projects = len(all_projects)
        pending_projects = sum(1 for p in all_projects if p.moderation_status == 'pending')
        approved_projects = sum(1 for p in all_projects if p.moderation_status == 'approved')
        rejected_projects = sum(1 for p in all_projects if p.moderation_status == 'rejected')
        active_projects = sum(1 for p in all_projects if p.current < p.goal and p.is_published)
        
        # Статистика по пользователям
        total_users = len(all_users)
        
        # Статистика по комментариям
        total_comments = len(all_comments)
        active_comments = total_comments  # Все комментарии активны по умолчанию
        
        # Статистика по донатам
        total_donations_count = len(all_donations)
        total_amount = db_service.get_total_donations_amount()
        recent_amount = db_service.get_recent_donations_amount(days=7)
        
        # Получаем последние комментарии
        recent_comments = db_service.get_recent_comments(limit=20)
        
        # Сортируем проекты и пользователей (уже отсортированы в БД)
        projects_list = all_projects
        users_list = all_users
        
        # Подготовка данных для финансового раздела
        all_donations_dict = {}
        for project_id, donations_list in donations_by_project_dict.items():
            donations_dict_list = []
            for donation in donations_list:
                donation_dict = {
                    "id": donation.id,
                    "project_id": donation.project_id,
                    "user_id": donation.user_id,
                    "amount": donation.amount,
                    "currency": donation.currency,
                    "status": donation.status,
                    "payment_method": donation.payment_method,
                    "created_at": donation.created_at.isoformat() if isinstance(donation.created_at, datetime) else donation.created_at,
                    "processed_at": donation.processed_at.isoformat() if donation.processed_at and isinstance(donation.processed_at, datetime) else donation.processed_at,
                }
                donations_dict_list.append(donation_dict)
            all_donations_dict[project_id] = donations_dict_list
        
        # Структура данных для шаблона (соответствует ожиданиям admin.html)
        stats = {
            "projects": {
                "total": total_projects,
                "pending": pending_projects,
                "approved": approved_projects,
                "rejected": rejected_projects,
            },
            "users": {
                "total": total_users,
            },
            "comments": {
                "total": total_comments,
                "active": active_comments,
            },
            "donations": {
                "total": total_donations_count,
                "total_amount": round(total_amount, 2),
                "recent_7days": len([d for d in all_donations if (datetime.utcnow() - d.created_at).days <= 7]),
                "recent_amount": round(recent_amount, 2),
            },
        }
        
        # Преобразуем проекты в словари и добавляем статус (для отображения в шаблоне)
        projects_dict_list = []
        for project in projects_list:
            project_dict = project.dict()
            # Вычисляем статус
            moderation_status = getattr(project, 'moderation_status', 'pending')
            is_published = getattr(project, 'is_published', False)
            if is_published:
                if project.current >= project.goal:
                    project_dict['status'] = 'completed'
                else:
                    project_dict['status'] = 'active'
            else:
                project_dict['status'] = moderation_status
            # Убеждаемся, что все поля модерации присутствуют
            if 'is_published' not in project_dict:
                project_dict['is_published'] = False
            if 'moderation_status' not in project_dict:
                project_dict['moderation_status'] = 'pending'
            # Преобразуем datetime в строки для шаблона
            if isinstance(project_dict.get('created_at'), datetime):
                project_dict['created_at'] = project_dict['created_at'].isoformat()
            projects_dict_list.append(project_dict)
        
        # Преобразуем пользователей в словари
        users_dict_list = []
        for user in users_list:
            user_dict = user.dict()
            if isinstance(user_dict.get('created_at'), datetime):
                user_dict['created_at'] = user_dict['created_at'].isoformat()
            users_dict_list.append(user_dict)
        
        # Преобразуем комментарии в словари
        recent_comments_dict = []
        for comment in recent_comments[:20]:
            comment_dict = comment.dict()
            if isinstance(comment_dict.get('created_at'), datetime):
                comment_dict['created_at'] = comment_dict['created_at'].isoformat()
            recent_comments_dict.append(comment_dict)
        
        # Создаем Jinja2 окружение с фильтром для форматирования дат
        def format_datetime(value, format_str='%d.%m.%Y %H:%M'):
            """Форматирует дату из ISO строки или datetime объекта"""
            if not value:
                return 'N/A'
            if isinstance(value, str):
                try:
                    # Пробуем распарсить ISO строку
                    if 'T' in value:
                        dt = datetime.fromisoformat(value.replace('Z', '+00:00'))
                    else:
                        dt = datetime.fromisoformat(value)
                    return dt.strftime(format_str)
                except:
                    return str(value)
            elif isinstance(value, datetime):
                return value.strftime(format_str)
            return str(value)
        
        env = Environment()
        env.filters['format_datetime'] = format_datetime
        
        # Загружаем и рендерим шаблон
        base_dir = Path(__file__).parent
        template_path = base_dir / "templates" / "admin.html"
        
        if template_path.exists():
            with open(template_path, "r", encoding="utf-8") as f:
                template_content = f.read()
            
            template = env.from_string(template_content)
            html_content = template.render(
                stats=stats,
                projects=projects_dict_list,
                users=users_dict_list,
                recent_comments=recent_comments_dict,
                all_donations=all_donations_dict,
            )
            return HTMLResponse(content=html_content)
        else:
            # Если шаблон не найден, возвращаем простую HTML страницу
            return HTMLResponse(content=_generate_simple_admin_html(stats, projects_dict_list, users_dict_list, recent_comments_dict))
    except Exception as e:
        import traceback
        error_html = f"""
        <html>
        <head><title>Ошибка админ-панели</title></head>
        <body>
            <h1>Ошибка загрузки админ-панели</h1>
            <p>{str(e)}</p>
            <pre>{traceback.format_exc()}</pre>
            <p>Путь к шаблону: {template_path if 'template_path' in locals() else 'не определен'}</p>
        </body>
        </html>
        """
        return HTMLResponse(content=error_html, status_code=500)


def _generate_simple_admin_html(stats, projects_list, users_list, recent_comments):
    """Генерирует простую HTML страницу админ-панели"""
    from datetime import datetime as dt
    
    projects_html = ""
    for p in projects_list[:10]:
        goal = p.get('goal', 0) if isinstance(p, dict) else p.goal
        current = p.get('current', 0) if isinstance(p, dict) else p.current
        progress = (current / goal * 100) if goal > 0 else 0
        p_id = p.get('id', '') if isinstance(p, dict) else p.id
        p_title = p.get('title', '') if isinstance(p, dict) else p.title
        projects_html += f"""
        <tr>
            <td>{p_id[:8]}...</td>
            <td>{p_title[:30]}</td>
            <td>{goal} ₽</td>
            <td>{current} ₽</td>
            <td>{progress:.1f}%</td>
            <td><button onclick="deleteProject('{p_id}')">Удалить</button></td>
        </tr>
        """
    
    users_html = ""
    for u in users_list[:10]:
        u_id = u.get('id', '') if isinstance(u, dict) else u.id
        u_name = u.get('name', '') if isinstance(u, dict) else u.name
        u_email = u.get('email', '') if isinstance(u, dict) else u.email
        u_created = u.get('created_at', '') if isinstance(u, dict) else u.created_at
        if isinstance(u_created, str):
            try:
                u_created = dt.fromisoformat(u_created.replace('Z', '+00:00'))
            except:
                u_created = dt.utcnow()
        users_html += f"""
        <tr>
            <td>{u_id[:8]}...</td>
            <td>{u_name}</td>
            <td>{u_email}</td>
            <td>{u_created.strftime('%d.%m.%Y') if isinstance(u_created, dt) else str(u_created)}</td>
        </tr>
        """
    
    comments_html = ""
    for c in recent_comments[:10]:
        c_project_id = c.get('project_id', '') if isinstance(c, dict) else c.project_id
        c_user_name = c.get('user_name', '') if isinstance(c, dict) else c.user_name
        c_content = c.get('content', '') if isinstance(c, dict) else c.content
        c_created = c.get('created_at', '') if isinstance(c, dict) else c.created_at
        if isinstance(c_created, str):
            try:
                c_created = dt.fromisoformat(c_created.replace('Z', '+00:00'))
            except:
                c_created = dt.utcnow()
        comments_html += f"""
        <tr>
            <td>{c_project_id[:8]}...</td>
            <td>{c_user_name}</td>
            <td>{c_content[:50]}</td>
            <td>{c_created.strftime('%d.%m.%Y %H:%M') if isinstance(c_created, dt) else str(c_created)}</td>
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
                    <div class="value">{stats['projects']['total']}</div>
                    <div>Активных: {stats.get('active_projects', 0)}</div>
                </div>
                <div class="stat-card">
                    <h3>Всего пользователей</h3>
                    <div class="value">{stats['users']['total']}</div>
                </div>
                <div class="stat-card">
                    <h3>Всего комментариев</h3>
                    <div class="value">{stats['comments']['total']}</div>
                </div>
                <div class="stat-card">
                    <h3>Всего донатов</h3>
                    <div class="value">{stats['donations']['total']}</div>
                    <div>Сумма: {stats['donations']['total_amount']} ₽</div>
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
async def delete_project_admin(
    project_id: str,
    db: Session = Depends(get_db)
):
    """Удаление проекта через админ-панель"""
    db_service = DatabaseService(db)
    project = db_service.get_project(project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    # Удаляем проект (каскадное удаление комментариев, лайков, донатов через БД)
    db_service.delete_project(project_id)
    
    # Инвалидируем кэш
    if cache_service and cache_service.enabled:
        cache_service.invalidate_projects()
        cache_service.invalidate_project(project_id)
    
    await manager.broadcast({"type": "project_deleted", "project_id": project_id})
    return {"success": True, "message": "Project deleted"}


# ----------------------- Модерация проектов -----------------------
@app.post("/api/v1/admin/projects/{project_id}/approve")
async def approve_project(
    project_id: str,
    db: Session = Depends(get_db)
):
    """Одобрить проект (опубликовать)"""
    # Используем БД
    db_service = DatabaseService(db)
    db_project = db_service.approve_project(project_id)
    
    if not db_project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    # Инвалидируем кэш Redis
    if cache_service and cache_service.enabled:
        cache_service.invalidate_projects()
        cache_service.invalidate_project(project_id)
    
    # Преобразуем в Pydantic модель
    project_dict = {
        "id": db_project.id,
        "title": db_project.title,
        "description": db_project.description,
        "goal": db_project.goal,
        "current": db_project.current,
        "created_at": db_project.created_at,
        "category": db_project.category,
        "video_url": db_project.video_url,
        "image_urls": db_project.image_urls or [],
        "creator_id": db_project.creator_id,
        "creator_name": db_project.creator_name,
        "creator_avatar": db_project.creator_avatar,
        "likes_count": db_project.likes_count,
        "comments_count": db_project.comments_count,
        "supporters_count": db_project.supporters_count,
        "is_published": db_project.is_published,
        "moderation_status": db_project.moderation_status
    }
    updated_project = Project(**project_dict)
    
    await manager.broadcast({"type": "project_approved", "project_id": project_id})
    return {"success": True, "message": "Project approved", "project": updated_project.dict()}


@app.post("/api/v1/admin/projects/{project_id}/reject")
async def reject_project(
    project_id: str,
    reason: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    """Отклонить проект"""
    # Используем БД
    db_service = DatabaseService(db)
    db_project = db_service.reject_project(project_id, reason)
    
    if not db_project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    # Инвалидируем кэш Redis
    if cache_service and cache_service.enabled:
        cache_service.invalidate_projects()
        cache_service.invalidate_project(project_id)
    
    # Преобразуем в Pydantic модель
    project_dict = {
        "id": db_project.id,
        "title": db_project.title,
        "description": db_project.description,
        "goal": db_project.goal,
        "current": db_project.current,
        "created_at": db_project.created_at,
        "category": db_project.category,
        "video_url": db_project.video_url,
        "image_urls": db_project.image_urls or [],
        "creator_id": db_project.creator_id,
        "creator_name": db_project.creator_name,
        "creator_avatar": db_project.creator_avatar,
        "likes_count": db_project.likes_count,
        "comments_count": db_project.comments_count,
        "supporters_count": db_project.supporters_count,
        "is_published": db_project.is_published,
        "moderation_status": db_project.moderation_status
    }
    updated_project = Project(**project_dict)
    
    await manager.broadcast({"type": "project_rejected", "project_id": project_id, "reason": reason})
    return {"success": True, "message": "Project rejected", "reason": reason, "project": updated_project.dict()}


@app.get("/api/v1/admin/projects/pending", response_model=List[Project])
async def get_pending_projects(
    db: Session = Depends(get_db)
):
    """Получить список проектов на модерации"""
    # Используем БД
    db_service = DatabaseService(db)
    db_projects = db_service.get_pending_projects()
    result = []
    for p in db_projects:
        project_dict = {
            "id": p.id,
            "title": p.title,
            "description": p.description,
            "goal": p.goal,
            "current": p.current,
            "created_at": p.created_at,
            "category": p.category,
            "video_url": p.video_url,
            "image_urls": p.image_urls or [],
            "creator_id": p.creator_id,
            "creator_name": p.creator_name,
            "creator_avatar": p.creator_avatar,
            "likes_count": p.likes_count,
            "comments_count": p.comments_count,
            "supporters_count": p.supporters_count,
            "is_published": p.is_published,
            "moderation_status": p.moderation_status
        }
        result.append(Project(**project_dict))
    return result


@app.patch("/api/v1/admin/projects/{project_id}")
async def update_project_admin(
    project_id: str,
    updates: dict,
    db: Session = Depends(get_db)
):
    """Редактировать проект через админ-панель"""
    db_service = DatabaseService(db)
    
    # Обновляем проект в БД
    db_project = db_service.update_project(project_id, updates)
    if not db_project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    # Преобразуем в Pydantic модель
    project_dict = {
        "id": db_project.id,
        "title": db_project.title,
        "description": db_project.description,
        "goal": db_project.goal,
        "current": db_project.current,
        "created_at": db_project.created_at,
        "category": db_project.category,
        "video_url": db_project.video_url,
        "image_urls": db_project.image_urls or [],
        "creator_id": db_project.creator_id,
        "creator_name": db_project.creator_name,
        "creator_avatar": db_project.creator_avatar,
        "likes_count": db_project.likes_count,
        "comments_count": db_project.comments_count,
        "supporters_count": db_project.supporters_count,
        "is_published": db_project.is_published,
        "moderation_status": db_project.moderation_status
    }
    updated_project = Project(**project_dict)
    
    # Инвалидируем кэш
    if cache_service and cache_service.enabled:
        cache_service.invalidate_projects()
        cache_service.invalidate_project(project_id)
    
    await manager.broadcast({"type": "project_updated", "project_id": project_id})
    return {"success": True, "message": "Project updated", "project": updated_project.dict()}


@app.delete("/api/v1/admin/comments/{comment_id}")
async def delete_comment_admin(
    comment_id: str,
    project_id: str = Query(...),
    db: Session = Depends(get_db)
):
    """Удалить комментарий через админ-панель"""
    db_service = DatabaseService(db)
    
    # Проверяем существование проекта
    project = db_service.get_project(project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    # Удаляем комментарий
    db_service.delete_comment(comment_id, project_id)
    
    # Инвалидируем кэш
    if cache_service and cache_service.enabled:
        cache_service.invalidate_comments(project_id)
    
    await manager.broadcast({"type": "comment_deleted", "project_id": project_id, "comment_id": comment_id})
    return {"success": True, "message": "Comment deleted"}


# ----------------------- Root -----------------------
@app.get("/")
async def root(db: Session = Depends(get_db)):
    """Healthcheck endpoint"""
    db_service = DatabaseService(db)
    total_projects = len(db_service.get_all_projects())
    return {"status": "ok", "projects": total_projects}


@app.get("/health")
async def health():
    return {"status": "healthy", "service": "jamiki-fund-backend"}

