"""
Middleware для аутентификации и авторизации
"""
import jwt
from fastapi import HTTPException, Security, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import Optional
import os
from dotenv import load_dotenv

from database import get_db
from models_db import UserDB
from config import config

load_dotenv()

# Схема для JWT токенов
security = HTTPBearer()


def get_jwt_secret() -> str:
    """Получить секретный ключ для JWT"""
    return getattr(config, 'JWT_SECRET_KEY', os.getenv('JWT_SECRET_KEY', 'change-me-in-production'))


def get_jwt_algorithm() -> str:
    """Получить алгоритм для JWT"""
    return getattr(config, 'JWT_ALGORITHM', os.getenv('JWT_ALGORITHM', 'HS256'))


def create_access_token(user_id: str, expires_delta: Optional[timedelta] = None) -> str:
    """Создать JWT access token"""
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(
            minutes=int(os.getenv('JWT_ACCESS_TOKEN_EXPIRE_MINUTES', '30'))
        )
    
    payload = {
        "sub": user_id,  # subject (user ID)
        "exp": expire,
        "iat": datetime.utcnow(),  # issued at
        "type": "access"
    }
    
    token = jwt.encode(payload, get_jwt_secret(), algorithm=get_jwt_algorithm())
    return token


def create_refresh_token(user_id: str) -> str:
    """Создать JWT refresh token"""
    expire = datetime.utcnow() + timedelta(
        days=int(os.getenv('JWT_REFRESH_TOKEN_EXPIRE_DAYS', '30'))
    )
    
    payload = {
        "sub": user_id,
        "exp": expire,
        "iat": datetime.utcnow(),
        "type": "refresh"
    }
    
    token = jwt.encode(payload, get_jwt_secret(), algorithm=get_jwt_algorithm())
    return token


def verify_token(token: str) -> dict:
    """Проверить и декодировать JWT token"""
    try:
        payload = jwt.decode(token, get_jwt_secret(), algorithms=[get_jwt_algorithm()])
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Security(security),
    db: Session = Depends(get_db)
) -> UserDB:
    """Получить текущего пользователя из JWT token"""
    token = credentials.credentials
    payload = verify_token(token)
    
    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(status_code=401, detail="Invalid token payload")
    
    user = db.query(UserDB).filter(UserDB.id == user_id).first()
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    
    if user.is_deleted:
        raise HTTPException(status_code=401, detail="User account deleted")
    
    return user


def get_current_admin(
    current_user: UserDB = Depends(get_current_user)
) -> UserDB:
    """Проверить, что текущий пользователь - администратор"""
    if not (current_user.is_staff or current_user.is_superuser or current_user.role == "admin"):
        raise HTTPException(status_code=403, detail="Admin access required")
    return current_user


def optional_auth(
    credentials: Optional[HTTPAuthorizationCredentials] = Security(HTTPBearer(auto_error=False)),
    db: Session = Depends(get_db)
) -> Optional[UserDB]:
    """Опциональная аутентификация (для публичных эндпоинтов)"""
    if not credentials:
        return None
    
    try:
        token = credentials.credentials
        payload = verify_token(token)
        user_id = payload.get("sub")
        if user_id:
            user = db.query(UserDB).filter(UserDB.id == user_id).first()
            if user and not user.is_deleted:
                return user
    except Exception:
        pass
    
    return None

Middleware для аутентификации и авторизации
"""
import jwt
from fastapi import HTTPException, Security, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import Optional
import os
from dotenv import load_dotenv

from database import get_db
from models_db import UserDB
from config import config

load_dotenv()

# Схема для JWT токенов
security = HTTPBearer()


def get_jwt_secret() -> str:
    """Получить секретный ключ для JWT"""
    return getattr(config, 'JWT_SECRET_KEY', os.getenv('JWT_SECRET_KEY', 'change-me-in-production'))


def get_jwt_algorithm() -> str:
    """Получить алгоритм для JWT"""
    return getattr(config, 'JWT_ALGORITHM', os.getenv('JWT_ALGORITHM', 'HS256'))


def create_access_token(user_id: str, expires_delta: Optional[timedelta] = None) -> str:
    """Создать JWT access token"""
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(
            minutes=int(os.getenv('JWT_ACCESS_TOKEN_EXPIRE_MINUTES', '30'))
        )
    
    payload = {
        "sub": user_id,  # subject (user ID)
        "exp": expire,
        "iat": datetime.utcnow(),  # issued at
        "type": "access"
    }
    
    token = jwt.encode(payload, get_jwt_secret(), algorithm=get_jwt_algorithm())
    return token


def create_refresh_token(user_id: str) -> str:
    """Создать JWT refresh token"""
    expire = datetime.utcnow() + timedelta(
        days=int(os.getenv('JWT_REFRESH_TOKEN_EXPIRE_DAYS', '30'))
    )
    
    payload = {
        "sub": user_id,
        "exp": expire,
        "iat": datetime.utcnow(),
        "type": "refresh"
    }
    
    token = jwt.encode(payload, get_jwt_secret(), algorithm=get_jwt_algorithm())
    return token


def verify_token(token: str) -> dict:
    """Проверить и декодировать JWT token"""
    try:
        payload = jwt.decode(token, get_jwt_secret(), algorithms=[get_jwt_algorithm()])
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Security(security),
    db: Session = Depends(get_db)
) -> UserDB:
    """Получить текущего пользователя из JWT token"""
    token = credentials.credentials
    payload = verify_token(token)
    
    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(status_code=401, detail="Invalid token payload")
    
    user = db.query(UserDB).filter(UserDB.id == user_id).first()
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    
    if user.is_deleted:
        raise HTTPException(status_code=401, detail="User account deleted")
    
    return user


def get_current_admin(
    current_user: UserDB = Depends(get_current_user)
) -> UserDB:
    """Проверить, что текущий пользователь - администратор"""
    if not (current_user.is_staff or current_user.is_superuser or current_user.role == "admin"):
        raise HTTPException(status_code=403, detail="Admin access required")
    return current_user


def optional_auth(
    credentials: Optional[HTTPAuthorizationCredentials] = Security(HTTPBearer(auto_error=False)),
    db: Session = Depends(get_db)
) -> Optional[UserDB]:
    """Опциональная аутентификация (для публичных эндпоинтов)"""
    if not credentials:
        return None
    
    try:
        token = credentials.credentials
        payload = verify_token(token)
        user_id = payload.get("sub")
        if user_id:
            user = db.query(UserDB).filter(UserDB.id == user_id).first()
            if user and not user.is_deleted:
                return user
    except Exception:
        pass
    
    return None

