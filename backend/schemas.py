"""Pydantic схемы для валидации данных"""
from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime


class UserRegister(BaseModel):
    """Схема регистрации пользователя"""
    email: EmailStr
    name: str
    password: str


class UserLogin(BaseModel):
    """Схема входа пользователя"""
    email: EmailStr
    password: str


class UserUpdate(BaseModel):
    """Схема обновления пользователя"""
    name: Optional[str] = None
    avatar_url: Optional[str] = None
    bio: Optional[str] = None
    phone: Optional[str] = None


class UserResponse(BaseModel):
    """Схема ответа пользователя"""
    id: str
    email: str
    name: str
    avatar_url: Optional[str] = None
    bio: Optional[str] = None
    phone: Optional[str] = None
    is_admin: bool = False
    created_at: datetime
    
    class Config:
        orm_mode = True


class ProjectCreate(BaseModel):
    """Схема создания проекта"""
    title: str
    description: str
    goal: float
    category: str = "general"
    video_url: Optional[str] = None
    image_urls: Optional[List[str]] = None
    creator_id: str
    creator_name: str
    creator_avatar: Optional[str] = None
    deadline: Optional[datetime] = None
    
    class Config:
        orm_mode = True


class ProjectModerate(BaseModel):
    """Схема модерации проекта"""
    status: str  # "approved" или "rejected"
    notes: Optional[str] = None


class ProjectPublish(BaseModel):
    """Схема публикации проекта"""
    publish: bool  # True для публикации, False для снятия с публикации


class ProjectResponse(BaseModel):
    """Схема ответа проекта"""
    id: str
    title: str
    description: str
    goal: float
    current: float
    category: str
    video_url: Optional[str] = None
    image_urls: Optional[List[str]] = None
    creator_id: str
    creator_name: Optional[str] = None
    creator_avatar: Optional[str] = None
    is_published: bool
    moderation_status: str
    moderation_notes: Optional[str] = None
    likes_count: int
    comments_count: int
    supporters_count: int
    deadline: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime
    
    class Config:
        orm_mode = True


class CommentCreate(BaseModel):
    """Схема создания комментария"""
    project_id: str
    user_id: str
    user_name: str
    content: str


class CommentResponse(BaseModel):
    """Схема ответа комментария"""
    id: str
    project_id: str
    user_id: str
    user_name: str
    content: str
    created_at: datetime
    
    class Config:
        orm_mode = True


class DonationCreate(BaseModel):
    """Схема создания доната"""
    user_id: str
    amount: float


class DonationResponse(BaseModel):
    """Схема ответа доната"""
    id: str
    project_id: str
    user_id: str
    amount: float
    status: str
    created_at: datetime
    
    class Config:
        orm_mode = True


class SessionResponse(BaseModel):
    """Схема ответа сессии"""
    token: str
    user_id: str
    expires_at: datetime
    
    class Config:
        orm_mode = True
