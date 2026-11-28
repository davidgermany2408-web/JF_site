"""Pydantic схемы для валидации данных"""
from pydantic import BaseModel, EmailStr, constr, validator
from typing import Optional, List
from datetime import datetime


CurrencyCode = constr(min_length=3, max_length=3, regex=r"^[A-Z]{3}$")


def validate_password_strength(password: str) -> str:
    """Проверка сложности пароля с понятными сообщениями для клиента."""
    if len(password) < 8:
        raise ValueError("Пароль должен содержать минимум 8 символов")
    if len(password) > 100:
        raise ValueError("Пароль не должен превышать 100 символов")
    if not any(char.isupper() for char in password):
        raise ValueError("Пароль должен содержать хотя бы одну заглавную букву")
    if not any(char.islower() for char in password):
        raise ValueError("Пароль должен содержать хотя бы одну строчную букву")
    if not any(char.isdigit() for char in password):
        raise ValueError("Пароль должен содержать хотя бы одну цифру")
    if not any(not char.isalnum() for char in password):
        raise ValueError("Пароль должен содержать хотя бы один спецсимвол")
    return password


class UserRegister(BaseModel):
    """Схема регистрации пользователя"""
    email: EmailStr
    name: str
    password: str

    @validator("password")
    def validate_password(cls, value: str) -> str:
        return validate_password_strength(value)


class UserLogin(BaseModel):
    """Схема входа пользователя"""
    email: EmailStr
    password: str


class ForgotPasswordRequest(BaseModel):
    """Схема запроса восстановления пароля"""
    email: EmailStr


class ResetPasswordRequest(BaseModel):
    """Схема сброса пароля"""
    email: EmailStr
    reset_token: str
    new_password: str

    @validator("new_password")
    def validate_new_password(cls, value: str) -> str:
        return validate_password_strength(value)


class DeviceTokenRequest(BaseModel):
    """Схема регистрации FCM токена устройства"""
    token: str
    platform: Optional[str] = None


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
    """Схема создания волонтерского проекта"""
    title: str
    description: str
    max_volunteers: int
    volunteer_type: str = "general"
    requirements: Optional[str] = None
    category: str = "general"
    video_url: Optional[str] = None
    image_urls: Optional[List[str]] = None
    creator_id: str
    creator_name: str
    creator_avatar: Optional[str] = None
    deadline: Optional[datetime] = None

    @validator("max_volunteers")
    def validate_max_volunteers(cls, v: int) -> int:
        if v <= 0:
            raise ValueError("max_volunteers must be greater than 0")
        if v > 1000:
            raise ValueError("max_volunteers must not exceed 1000")
        return v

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
    """Схема ответа волонтерского проекта"""
    id: str
    title: str
    description: str
    max_volunteers: int
    volunteers_count: int
    volunteer_type: str = "general"
    requirements: Optional[str] = None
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
    deadline: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True


class CommentCreate(BaseModel):
    """Схема создания комментария"""
    project_id: Optional[str] = None  # Может быть в URL или в теле запроса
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


class VolunteerParticipationResponse(BaseModel):
    """Схема ответа участия волонтера в проекте"""
    project_id: str
    project_title: str
    project_image_url: Optional[str]
    joined_at: datetime

    class Config:
        orm_mode = True


# class DonationCreate(BaseModel):
#     """Схема создания доната (закомментировано - переход на волонтерскую платформу)"""
#     user_id: str
#     amount: float
#
#     @validator("amount")
#     def validate_amount(cls, v: float) -> float:
#         if v <= 0:
#             raise ValueError("amount must be greater than 0")
#         return v
#
#
# class DonationResponse(BaseModel):
#     """Схема ответа доната (закомментировано - переход на волонтерскую платформу)"""
#     id: str
#     project_id: str
#     user_id: str
#     amount: float
#     currency_code: CurrencyCode = "USD"
#     status: str
#     created_at: datetime
#
#     class Config:
#         orm_mode = True


class SessionResponse(BaseModel):
    """Схема ответа сессии"""
    token: str
    user_id: str
    expires_at: datetime
    
    class Config:
        orm_mode = True


class ProjectUpdate(BaseModel):
    """Схема обновления волонтерского проекта (редактирование автором)"""
    title: Optional[str] = None
    description: Optional[str] = None
    max_volunteers: Optional[int] = None
    volunteer_type: Optional[str] = None
    requirements: Optional[str] = None
    category: Optional[str] = None
    video_url: Optional[str] = None
    image_urls: Optional[List[str]] = None
    deadline: Optional[datetime] = None

    @validator("max_volunteers")
    def validate_max_volunteers_optional(cls, v: Optional[int]) -> Optional[int]:
        if v is None:
            return v
        if v <= 0:
            raise ValueError("max_volunteers must be greater than 0")
        if v > 1000:
            raise ValueError("max_volunteers must not exceed 1000")
        return v
