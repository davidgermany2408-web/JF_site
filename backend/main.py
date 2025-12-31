
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import uuid

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException, UploadFile, File, Request, Query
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
        is_published=False,  # По умолчанию не опубликован
        moderation_status="pending",  # На модерации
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
        # Собираем статистику по проектам
        total_projects = len(projects)
        pending_projects = sum(1 for p in projects.values() if getattr(p, 'moderation_status', 'pending') == 'pending')
        approved_projects = sum(1 for p in projects.values() if getattr(p, 'moderation_status', 'approved') == 'approved')
        rejected_projects = sum(1 for p in projects.values() if getattr(p, 'moderation_status', 'rejected') == 'rejected')
        active_projects = sum(1 for p in projects.values() if p.current < p.goal and getattr(p, 'is_published', False))
        
        # Статистика по пользователям
        total_users = len(users)
        
        # Статистика по комментариям
        all_comments = []
        for comments_list in comments_by_project.values():
            all_comments.extend(comments_list)
        total_comments = len(all_comments)
        active_comments = total_comments  # Все комментарии активны по умолчанию
        
        # Статистика по донатам
        all_donations = []
        for donations_list in donations_by_project.values():
            all_donations.extend(donations_list)
        total_donations_count = len(all_donations)
        total_amount = sum(d.amount for d in all_donations)
        
        # Донаты за последние 7 дней
        seven_days_ago = datetime.utcnow() - timedelta(days=7)
        recent_donations = [d for d in all_donations if d.created_at >= seven_days_ago]
        recent_amount = sum(d.amount for d in recent_donations)
        
        # Получаем последние комментарии
        recent_comments = sorted(all_comments, key=lambda x: x.created_at, reverse=True)
        
        # Сортируем проекты по дате создания
        projects_list = sorted(projects.values(), key=lambda x: x.created_at, reverse=True)
        users_list = sorted(users.values(), key=lambda x: x.created_at, reverse=True)
        
        # Подготовка данных для финансового раздела
        all_donations_dict = {}
        for project_id, donations_list in donations_by_project.items():
            all_donations_dict[project_id] = donations_list
        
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
                "recent_7days": len(recent_donations),
                "recent_amount": round(recent_amount, 2),
            },
        }
        
        # Добавляем статус для проектов (для отображения в шаблоне)
        for project in projects_list:
            if not hasattr(project, 'status'):
                status = getattr(project, 'moderation_status', 'pending')
                if getattr(project, 'is_published', False):
                    if project.current >= project.goal:
                        project.status = 'completed'
                    else:
                        project.status = 'active'
                else:
                    project.status = status
        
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
                all_donations=all_donations_dict,
            )
            return HTMLResponse(content=html_content)
        else:
            # Если шаблон не найден, возвращаем простую HTML страницу
            return HTMLResponse(content=_generate_simple_admin_html(stats, projects_list, users_list, recent_comments[:20]))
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


# ----------------------- Модерация проектов -----------------------
@app.post("/api/v1/admin/projects/{project_id}/approve")
async def approve_project(project_id: str):
    """Одобрить проект (опубликовать)"""
    project = projects.get(project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    # Обновляем статус проекта
    project_dict = project.dict()
    project_dict["is_published"] = True
    project_dict["moderation_status"] = "approved"
    project_dict["likes_count"] = len(likes_by_project.get(project_id, []))
    project_dict["comments_count"] = len(comments_by_project.get(project_id, []))
    project_dict["supporters_count"] = len(donations_by_project.get(project_id, []))
    
    updated_project = Project(**project_dict)
    projects[project_id] = updated_project
    
    await manager.broadcast({"type": "project_approved", "project_id": project_id})
    return {"success": True, "message": "Project approved", "project": updated_project.dict()}


@app.post("/api/v1/admin/projects/{project_id}/reject")
async def reject_project(project_id: str, reason: Optional[str] = Query(None)):
    """Отклонить проект"""
    project = projects.get(project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    # Обновляем статус проекта
    project_dict = project.dict()
    project_dict["is_published"] = False
    project_dict["moderation_status"] = "rejected"
    project_dict["likes_count"] = len(likes_by_project.get(project_id, []))
    project_dict["comments_count"] = len(comments_by_project.get(project_id, []))
    project_dict["supporters_count"] = len(donations_by_project.get(project_id, []))
    
    updated_project = Project(**project_dict)
    projects[project_id] = updated_project
    
    await manager.broadcast({"type": "project_rejected", "project_id": project_id, "reason": reason})
    return {"success": True, "message": "Project rejected", "reason": reason, "project": updated_project.dict()}


@app.get("/api/v1/admin/projects/pending", response_model=List[Project])
async def get_pending_projects():
    """Получить список проектов на модерации"""
    result = []
    for project in projects.values():
        status = getattr(project, 'moderation_status', 'pending')
        if status == 'pending':
            project_dict = project.dict()
            if 'is_published' not in project_dict:
                project_dict['is_published'] = False
            if 'moderation_status' not in project_dict:
                project_dict['moderation_status'] = 'pending'
            project_dict["likes_count"] = len(likes_by_project.get(project.id, []))
            project_dict["comments_count"] = len(comments_by_project.get(project.id, []))
            project_dict["supporters_count"] = len(donations_by_project.get(project.id, []))
            result.append(Project(**project_dict))
    return result


@app.patch("/api/v1/admin/projects/{project_id}")
async def update_project_admin(project_id: str, updates: dict):
    """Редактировать проект через админ-панель"""
    project = projects.get(project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    # Обновляем поля проекта
    project_dict = project.dict()
    for key, value in updates.items():
        if key in project_dict:
            project_dict[key] = value
    
    # Обновляем статус модерации если изменили status
    if 'status' in updates:
        status = updates['status']
        if status == 'approved':
            project_dict['is_published'] = True
            project_dict['moderation_status'] = 'approved'
        elif status == 'rejected':
            project_dict['is_published'] = False
            project_dict['moderation_status'] = 'rejected'
        elif status == 'pending':
            project_dict['is_published'] = False
            project_dict['moderation_status'] = 'pending'
    
    project_dict["likes_count"] = len(likes_by_project.get(project_id, []))
    project_dict["comments_count"] = len(comments_by_project.get(project_id, []))
    project_dict["supporters_count"] = len(donations_by_project.get(project_id, []))
    
    updated_project = Project(**project_dict)
    projects[project_id] = updated_project
    
    await manager.broadcast({"type": "project_updated", "project_id": project_id})
    return {"success": True, "message": "Project updated", "project": updated_project.dict()}


@app.delete("/api/v1/admin/comments/{comment_id}")
async def delete_comment_admin(comment_id: str, project_id: str = Query(...)):
    """Удалить комментарий через админ-панель"""
    if project_id not in comments_by_project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    comments_list = comments_by_project[project_id]
    comment_to_delete = None
    for comment in comments_list:
        if comment.id == comment_id:
            comment_to_delete = comment
            break
    
    if not comment_to_delete:
        raise HTTPException(status_code=404, detail="Comment not found")
    
    comments_list.remove(comment_to_delete)
    
    await manager.broadcast({"type": "comment_deleted", "project_id": project_id, "comment_id": comment_id})
    return {"success": True, "message": "Comment deleted"}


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

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException, UploadFile, File, Request, Query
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
        is_published=False,  # По умолчанию не опубликован
        moderation_status="pending",  # На модерации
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

# ----------------------- Модерация проектов -----------------------
@app.post("/api/v1/admin/projects/{project_id}/approve")
async def approve_project(project_id: str):
    """Одобрить проект (опубликовать)"""
    project = projects.get(project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    # Обновляем статус проекта
    project_dict = project.dict()
    project_dict["is_published"] = True
    project_dict["moderation_status"] = "approved"
    project_dict["likes_count"] = len(likes_by_project.get(project_id, []))
    project_dict["comments_count"] = len(comments_by_project.get(project_id, []))
    project_dict["supporters_count"] = len(donations_by_project.get(project_id, []))
    
    updated_project = Project(**project_dict)
    projects[project_id] = updated_project
    
    await manager.broadcast({"type": "project_approved", "project_id": project_id})
    return {"success": True, "message": "Project approved", "project": updated_project.dict()}


@app.post("/api/v1/admin/projects/{project_id}/reject")
async def reject_project(project_id: str, reason: Optional[str] = Query(None)):
    """Отклонить проект"""
    project = projects.get(project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    # Обновляем статус проекта
    project_dict = project.dict()
    project_dict["is_published"] = False
    project_dict["moderation_status"] = "rejected"
    project_dict["likes_count"] = len(likes_by_project.get(project_id, []))
    project_dict["comments_count"] = len(comments_by_project.get(project_id, []))
    project_dict["supporters_count"] = len(donations_by_project.get(project_id, []))
    
    updated_project = Project(**project_dict)
    projects[project_id] = updated_project
    
    await manager.broadcast({"type": "project_rejected", "project_id": project_id, "reason": reason})
    return {"success": True, "message": "Project rejected", "reason": reason, "project": updated_project.dict()}


@app.get("/api/v1/admin/projects/pending", response_model=List[Project])
async def get_pending_projects():
    """Получить список проектов на модерации"""
    result = []
    for project in projects.values():
        status = getattr(project, 'moderation_status', 'pending')
        if status == 'pending':
            project_dict = project.dict()
            if 'is_published' not in project_dict:
                project_dict['is_published'] = False
            if 'moderation_status' not in project_dict:
                project_dict['moderation_status'] = 'pending'
            project_dict["likes_count"] = len(likes_by_project.get(project.id, []))
            project_dict["comments_count"] = len(comments_by_project.get(project.id, []))
            project_dict["supporters_count"] = len(donations_by_project.get(project.id, []))
            result.append(Project(**project_dict))
    return result


# ----------------------- Root -----------------------
@app.get("/")
async def root():
    return {"status": "ok", "projects": len(projects)}

@app.get("/health")
async def health():
    return {"status": "healthy", "service": "jamiki-fund-backend"}