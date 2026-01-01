"""
Утилиты для преобразования между SQLAlchemy моделями и Pydantic моделями,
а также функции для работы с паролями и JWT токенами
"""
from typing import Optional
from datetime import datetime, timedelta
import bcrypt
import jwt
from models_db import UserDB, ProjectDB, CommentDB, DonationDB
from config import JWT_SECRET_KEY, JWT_ALGORITHM, JWT_EXPIRATION_HOURS


def user_db_to_dict(user: UserDB) -> dict:
    """Преобразовать UserDB в словарь для Pydantic"""
    return {
        "id": user.id,
        "email": user.email,
        "name": user.name,
        "avatar_url": user.avatar_url,
        "bio": user.bio,
        "phone": user.phone,
        "created_at": user.created_at,
    }


def project_db_to_dict(project: ProjectDB) -> dict:
    """Преобразовать ProjectDB в словарь для Pydantic"""
    return {
        "id": project.id,
        "title": project.title,
        "description": project.description,
        "goal": project.goal,
        "current": project.current,
        "category": project.category,
        "video_url": project.video_url,
        "image_urls": project.image_urls if project.image_urls else [],
        "creator_id": project.creator_id,
        "creator_name": project.creator_name,
        "creator_avatar": project.creator_avatar,
        "likes_count": project.likes_count or 0,
        "comments_count": project.comments_count or 0,
        "supporters_count": project.supporters_count or 0,
        "created_at": project.created_at,
    }


def comment_db_to_dict(comment: CommentDB) -> dict:
    """Преобразовать CommentDB в словарь для Pydantic"""
    return {
        "id": comment.id,
        "project_id": comment.project_id,
        "user_id": comment.user_id,
        "user_name": comment.user_name,
        "content": comment.content,
        "created_at": comment.created_at,
    }


def donation_db_to_dict(donation: DonationDB) -> dict:
    """Преобразовать DonationDB в словарь для Pydantic"""
    return {
        "id": donation.id,
        "project_id": donation.project_id,
        "user_id": donation.user_id,
        "amount": donation.amount,
        "created_at": donation.created_at,
    }


# ==================== Password and JWT utilities ====================

def hash_password(password: str) -> str:
    """Хеширует пароль с использованием bcrypt"""
    hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
    return hashed_password.decode('utf-8')


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Проверяет соответствие обычного пароля хешированному"""
    return bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password.encode('utf-8'))


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Создает JWT access токен"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(hours=JWT_EXPIRATION_HOURS)
    to_encode.update({"exp": expire, "sub": "access"})
    encoded_jwt = jwt.encode(to_encode, JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)
    return encoded_jwt


def decode_jwt_token(token: str) -> Optional[dict]:
    """Декодирует JWT токен"""
    try:
        payload = jwt.decode(token, JWT_SECRET_KEY, algorithms=[JWT_ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        return None  # Token has expired
    except jwt.InvalidTokenError:
        return None  # Invalid token

