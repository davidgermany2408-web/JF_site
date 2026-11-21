"""SQLAlchemy модели базы данных"""
from sqlalchemy import Column, String, Float, Text, Boolean, DateTime, Integer, ForeignKey, Index, LargeBinary
from sqlalchemy.dialects.postgresql import JSON
from sqlalchemy.sql import func
from database import Base
import uuid

# Импорт BYTEA для PostgreSQL
try:
    from sqlalchemy.dialects.postgresql import BYTEA
except ImportError:
    BYTEA = LargeBinary  # Fallback для SQLite


def generate_uuid():
    """Генерация UUID"""
    return str(uuid.uuid4())


class UserDB(Base):
    """Модель пользователя"""
    __tablename__ = "users"
    
    id = Column(String, primary_key=True, default=generate_uuid, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, nullable=False)
    password_hash = Column(String, nullable=True)
    avatar_url = Column(String, nullable=True)
    bio = Column(Text, nullable=True)
    phone = Column(String, nullable=True)
    is_admin = Column(Boolean, default=False, nullable=False)
    is_superuser = Column(Boolean, default=False, nullable=False)
    is_deleted = Column(Boolean, default=False, nullable=False)
    deleted_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=func.now(), nullable=False)
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now(), nullable=False)


class ProjectDB(Base):
    """Модель волонтерского проекта"""
    __tablename__ = "projects"

    id = Column(String, primary_key=True, default=generate_uuid, index=True)
    title = Column(String, nullable=False, index=True)
    description = Column(Text, nullable=False)
    # Удалено для волонтерского проекта (закомментировано для сохранения истории)
    # goal = Column(Float, nullable=False)
    # current = Column(Float, default=0.0, nullable=False)
    # ISO 4217 currency code, e.g. USD, RUB, UZS, KZT
    # currency_code = Column(String(3), default="USD", nullable=False)
    # Для волонтерских проектов вместо цели по деньгам указываем:
    max_volunteers = Column(Integer, default=10, nullable=False)  # Макс. количество волонтеров
    volunteers_count = Column(Integer, default=0, nullable=False)  # Текущее количество волонтеров
    volunteer_type = Column(String, default="general", nullable=False, index=True)  # Тип волонтерства
    requirements = Column(Text, nullable=True)  # Требования к волонтерам

    category = Column(String, default="general", nullable=False, index=True)
    video_url = Column(String, nullable=True)

    # Для SQLite используем Text, для PostgreSQL - JSON
    try:
        image_urls = Column(JSON, nullable=True)
    except:
        image_urls = Column(Text, nullable=True)

    creator_id = Column(String, ForeignKey("users.id"), nullable=False, index=True)
    creator_name = Column(String, nullable=True)
    creator_avatar = Column(String, nullable=True)
    is_published = Column(Boolean, default=False, nullable=False, index=True)
    moderation_status = Column(String, default="pending", nullable=False, index=True)
    moderation_notes = Column(Text, nullable=True)
    likes_count = Column(Integer, default=0, nullable=False)
    comments_count = Column(Integer, default=0, nullable=False)
    # supporters_count заменяется на volunteers_count
    # supporters_count = Column(Integer, default=0, nullable=False)
    deadline = Column(DateTime, nullable=True, index=True)
    created_at = Column(DateTime, default=func.now(), nullable=False, index=True)
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now(), nullable=False)

    # Индексы
    __table_args__ = (
        Index('idx_projects_status_published', 'moderation_status', 'is_published'),
    )


class CommentDB(Base):
    """Модель комментария"""
    __tablename__ = "comments"
    
    id = Column(String, primary_key=True, default=generate_uuid, index=True)
    project_id = Column(String, ForeignKey("projects.id"), nullable=False, index=True)
    user_id = Column(String, ForeignKey("users.id"), nullable=False, index=True)
    user_name = Column(String, nullable=False)
    content = Column(Text, nullable=False)
    is_deleted = Column(Boolean, default=False, nullable=False)
    deleted_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=func.now(), nullable=False, index=True)


# Удалено для волонтерского проекта
    # class DonationDB(Base):
    """Модель доната"""
    __tablename__ = "donations"
    
    id = Column(String, primary_key=True, default=generate_uuid, index=True)
    project_id = Column(String, ForeignKey("projects.id"), nullable=False, index=True)
    user_id = Column(String, ForeignKey("users.id"), nullable=False, index=True)
    amount = Column(Float, nullable=False)
    # Currency is derived from the project at donation time (historical record)
    currency_code = Column(String(3), default="USD", nullable=False, index=True)
    status = Column(String, default="succeeded", nullable=False, index=True)
    created_at = Column(DateTime, default=func.now(), nullable=False, index=True)
    processed_at = Column(DateTime, nullable=True)


class LikeDB(Base):
    """Модель лайка"""
    __tablename__ = "likes"
    
    project_id = Column(String, ForeignKey("projects.id"), primary_key=True)
    user_id = Column(String, ForeignKey("users.id"), primary_key=True)
    created_at = Column(DateTime, default=func.now(), nullable=False)


class SessionDB(Base):
    """Модель сессии пользователя"""
    __tablename__ = "sessions"
    
    token = Column(String, primary_key=True, index=True)
    user_id = Column(String, ForeignKey("users.id"), nullable=False, index=True)
    device_id = Column(String, nullable=True)
    
    # Для SQLite используем Text, для PostgreSQL - JSON
    try:
        device_info = Column(JSON, nullable=True)
    except:
        device_info = Column(Text, nullable=True)
    
    expires_at = Column(DateTime, nullable=False, index=True)
    created_at = Column(DateTime, default=func.now(), nullable=False)
    last_activity = Column(DateTime, default=func.now(), nullable=False)


class MediaDB(Base):
    """Модель для хранения любых файлов в БД"""
    __tablename__ = "media"
    
    id = Column(String, primary_key=True, default=generate_uuid, index=True)
    filename = Column(String, nullable=False, index=True)
    content_type = Column(String, nullable=False)  # MIME type: image/jpeg, video/mp4, application/pdf и т.д.
    file_type = Column(String, nullable=True, index=True)  # 'image', 'video', 'document', 'audio' и т.д. (опционально для категоризации)
    
    # Для PostgreSQL используем BYTEA, для SQLite - LargeBinary
    # ПЕРЕХОД НА ФАЙЛОВУЮ СИСТЕМУ:
    # file_data = Column(BYTEA, nullable=False) # Устаревшее поле
    file_path = Column(String, nullable=True, index=True) # Новый путь к файлу

    file_size = Column(Integer, nullable=False)  # Размер в байтах
    created_at = Column(DateTime, default=func.now(), nullable=False, index=True)

    # Индексы для быстрого поиска
    __table_args__ = (
        Index('idx_media_type', 'file_type'),
        Index('idx_media_content_type', 'content_type'),
    )


class FavoriteDB(Base):
    """Модель избранного проекта"""
    __tablename__ = "favorites"

    id = Column(String, primary_key=True, default=generate_uuid, index=True)
    user_id = Column(String, ForeignKey("users.id"), nullable=False, index=True)
    project_id = Column(String, ForeignKey("projects.id"), nullable=False, index=True)
    created_at = Column(DateTime, default=func.now(), nullable=False, index=True)

    # Уникальный индекс для предотвращения дубликатов
    __table_args__ = (
        Index('idx_favorites_user_project', 'user_id', 'project_id', unique=True),
    )


class VolunteerParticipationDB(Base):
    """Модель участия волонтера в проекте"""
    __tablename__ = "volunteer_participations"

    id = Column(String, primary_key=True, default=generate_uuid, index=True)
    project_id = Column(String, ForeignKey("projects.id"), nullable=False, index=True)
    user_id = Column(String, ForeignKey("users.id"), nullable=False, index=True)
    user_name = Column(String, nullable=False)  # Имя пользователя на момент присоединения
    user_avatar = Column(String, nullable=True)  # Аватар на момент присоединения
    status = Column(String, default="active", nullable=False, index=True)  # active, completed, cancelled
    joined_at = Column(DateTime, default=func.now(), nullable=False, index=True)
    completed_at = Column(DateTime, nullable=True)

    # Уникальный индекс для предотвращения дубликатов участия
    __table_args__ = (
        Index('idx_volunteer_user_project', 'user_id', 'project_id', unique=True),
    )


class DeviceTokenDB(Base):
    """FCM device token for push notifications"""
    __tablename__ = "device_tokens"

    id = Column(String, primary_key=True, default=generate_uuid, index=True)
    user_id = Column(String, ForeignKey("users.id"), nullable=False, index=True)
    token = Column(String, nullable=False, unique=True, index=True)
    platform = Column(String, nullable=True, index=True)  # android / ios / web
    created_at = Column(DateTime, default=func.now(), nullable=False, index=True)
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now(), nullable=False)

    __table_args__ = (
        Index('idx_device_tokens_user_platform', 'user_id', 'platform'),
    )