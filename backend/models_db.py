"""
SQLAlchemy модели для базы данных
"""
from sqlalchemy import Column, String, Float, DateTime, Boolean, ForeignKey, Integer, Text, JSON, Index
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID, JSONB
from datetime import datetime
import uuid
from database import Base


class UserDB(Base):
    """Модель пользователя в БД"""
    __tablename__ = "users"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    email = Column(String, unique=True, nullable=False, index=True)
    name = Column(String, nullable=False)
    password_hash = Column(String, nullable=True)  # Может быть None для OAuth
    avatar_url = Column(String, nullable=True)
    phone = Column(String, nullable=True)
    bio = Column(Text, nullable=True)
    role = Column(String, default="user")  # user, admin
    is_staff = Column(Boolean, default=False)
    is_superuser = Column(Boolean, default=False)
    email_verified = Column(Boolean, default=False)
    is_2fa_enabled = Column(Boolean, default=False)
    is_deleted = Column(Boolean, default=False)
    deleted_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    last_login = Column(DateTime, nullable=True)

    # Связи
    projects = relationship("ProjectDB", back_populates="creator", foreign_keys="ProjectDB.creator_id")
    comments = relationship("CommentDB", back_populates="user")
    donations = relationship("DonationDB", back_populates="user")
    likes = relationship("LikeDB", back_populates="user")


class ProjectDB(Base):
    """Модель проекта в БД"""
    __tablename__ = "projects"
    __table_args__ = (
        # Составной индекс для быстрого поиска опубликованных проектов
        Index('idx_projects_published_status', 'is_published', 'moderation_status', 'created_at'),
        # Индекс для поиска проектов по создателю и статусу
        Index('idx_projects_creator_status', 'creator_id', 'is_published', 'moderation_status'),
    )

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    creator_id = Column(String, ForeignKey("users.id"), nullable=True, index=True)
    title = Column(String, nullable=False, index=True)
    description = Column(Text, nullable=False)
    goal = Column(Float, nullable=False)
    current = Column(Float, default=0.0, nullable=False)
    category = Column(String, default="general", index=True)
    video_url = Column(String, nullable=True)
    image_urls = Column(JSON, default=list)  # Список URL изображений
    tags = Column(JSON, default=list)  # Список тегов
    creator_name = Column(String, nullable=True)
    creator_avatar = Column(String, nullable=True)
    
    # Модерация
    is_published = Column(Boolean, default=False, index=True)
    moderation_status = Column(String, default="pending", index=True)  # pending, approved, rejected
    moderation_notes = Column(Text, nullable=True)
    
    # Статистика (вычисляемые поля, но храним для производительности)
    likes_count = Column(Integer, default=0)
    comments_count = Column(Integer, default=0)
    supporters_count = Column(Integer, default=0)
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    deadline = Column(DateTime, nullable=True)

    # Связи
    creator = relationship("UserDB", back_populates="projects", foreign_keys=[creator_id])
    comments = relationship("CommentDB", back_populates="project", cascade="all, delete-orphan")
    donations = relationship("DonationDB", back_populates="project", cascade="all, delete-orphan")
    likes_rel = relationship("LikeDB", back_populates="project", cascade="all, delete-orphan")


class CommentDB(Base):
    """Модель комментария в БД"""
    __tablename__ = "comments"
    __table_args__ = (
        # Составной индекс для быстрого поиска комментариев проекта
        Index('idx_comments_project_created', 'project_id', 'is_deleted', 'created_at'),
    )

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    project_id = Column(String, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = Column(String, ForeignKey("users.id"), nullable=False, index=True)
    user_name = Column(String, nullable=False)
    content = Column(Text, nullable=False)
    is_deleted = Column(Boolean, default=False, index=True)
    deleted_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)

    # Связи
    project = relationship("ProjectDB", back_populates="comments")
    user = relationship("UserDB", back_populates="comments")


class DonationDB(Base):
    """Модель доната в БД"""
    __tablename__ = "donations"
    __table_args__ = (
        # Составной индекс для быстрого поиска донатов проекта
        Index('idx_donations_project_status_created', 'project_id', 'status', 'created_at'),
        # Индекс для статистики по пользователям
        Index('idx_donations_user_status', 'user_id', 'status', 'created_at'),
    )

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    project_id = Column(String, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = Column(String, ForeignKey("users.id"), nullable=False, index=True)
    amount = Column(Float, nullable=False)
    currency = Column(String, default="RUB")
    status = Column(String, default="succeeded", index=True)  # pending, succeeded, failed, refunded
    payment_method = Column(String, default="card")
    external_id = Column(String, nullable=True)  # ID из платежной системы
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    processed_at = Column(DateTime, nullable=True)

    # Связи
    project = relationship("ProjectDB", back_populates="donations")
    user = relationship("UserDB", back_populates="donations")


class LikeDB(Base):
    """Модель лайка в БД"""
    __tablename__ = "likes"

    project_id = Column(String, ForeignKey("projects.id", ondelete="CASCADE"), primary_key=True, index=True)
    user_id = Column(String, ForeignKey("users.id"), primary_key=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)

    # Связи
    project = relationship("ProjectDB", back_populates="likes_rel")
    user = relationship("UserDB", back_populates="likes")


class SessionDB(Base):
    """Модель сессии пользователя в БД"""
    __tablename__ = "sessions"

    token = Column(String, primary_key=True)
    user_id = Column(String, ForeignKey("users.id"), nullable=False, index=True)
    device_id = Column(String, nullable=True)
    device_info = Column(JSON, nullable=True)
    expires_at = Column(DateTime, nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    last_activity = Column(DateTime, default=datetime.utcnow, nullable=False)


"""
from sqlalchemy import Column, String, Float, DateTime, Boolean, ForeignKey, Integer, Text, JSON, Index
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID, JSONB
from datetime import datetime
import uuid
from database import Base


class UserDB(Base):
    """Модель пользователя в БД"""
    __tablename__ = "users"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    email = Column(String, unique=True, nullable=False, index=True)
    name = Column(String, nullable=False)
    password_hash = Column(String, nullable=True)  # Может быть None для OAuth
    avatar_url = Column(String, nullable=True)
    phone = Column(String, nullable=True)
    bio = Column(Text, nullable=True)
    role = Column(String, default="user")  # user, admin
    is_staff = Column(Boolean, default=False)
    is_superuser = Column(Boolean, default=False)
    email_verified = Column(Boolean, default=False)
    is_2fa_enabled = Column(Boolean, default=False)
    is_deleted = Column(Boolean, default=False)
    deleted_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    last_login = Column(DateTime, nullable=True)

    # Связи
    projects = relationship("ProjectDB", back_populates="creator", foreign_keys="ProjectDB.creator_id")
    comments = relationship("CommentDB", back_populates="user")
    donations = relationship("DonationDB", back_populates="user")
    likes = relationship("LikeDB", back_populates="user")


class ProjectDB(Base):
    """Модель проекта в БД"""
    __tablename__ = "projects"
    __table_args__ = (
        # Составной индекс для быстрого поиска опубликованных проектов
        Index('idx_projects_published_status', 'is_published', 'moderation_status', 'created_at'),
        # Индекс для поиска проектов по создателю и статусу
        Index('idx_projects_creator_status', 'creator_id', 'is_published', 'moderation_status'),
    )

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    creator_id = Column(String, ForeignKey("users.id"), nullable=True, index=True)
    title = Column(String, nullable=False, index=True)
    description = Column(Text, nullable=False)
    goal = Column(Float, nullable=False)
    current = Column(Float, default=0.0, nullable=False)
    category = Column(String, default="general", index=True)
    video_url = Column(String, nullable=True)
    image_urls = Column(JSON, default=list)  # Список URL изображений
    tags = Column(JSON, default=list)  # Список тегов
    creator_name = Column(String, nullable=True)
    creator_avatar = Column(String, nullable=True)
    
    # Модерация
    is_published = Column(Boolean, default=False, index=True)
    moderation_status = Column(String, default="pending", index=True)  # pending, approved, rejected
    moderation_notes = Column(Text, nullable=True)
    
    # Статистика (вычисляемые поля, но храним для производительности)
    likes_count = Column(Integer, default=0)
    comments_count = Column(Integer, default=0)
    supporters_count = Column(Integer, default=0)
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    deadline = Column(DateTime, nullable=True)

    # Связи
    creator = relationship("UserDB", back_populates="projects", foreign_keys=[creator_id])
    comments = relationship("CommentDB", back_populates="project", cascade="all, delete-orphan")
    donations = relationship("DonationDB", back_populates="project", cascade="all, delete-orphan")
    likes_rel = relationship("LikeDB", back_populates="project", cascade="all, delete-orphan")


class CommentDB(Base):
    """Модель комментария в БД"""
    __tablename__ = "comments"
    __table_args__ = (
        # Составной индекс для быстрого поиска комментариев проекта
        Index('idx_comments_project_created', 'project_id', 'is_deleted', 'created_at'),
    )

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    project_id = Column(String, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = Column(String, ForeignKey("users.id"), nullable=False, index=True)
    user_name = Column(String, nullable=False)
    content = Column(Text, nullable=False)
    is_deleted = Column(Boolean, default=False, index=True)
    deleted_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)

    # Связи
    project = relationship("ProjectDB", back_populates="comments")
    user = relationship("UserDB", back_populates="comments")


class DonationDB(Base):
    """Модель доната в БД"""
    __tablename__ = "donations"
    __table_args__ = (
        # Составной индекс для быстрого поиска донатов проекта
        Index('idx_donations_project_status_created', 'project_id', 'status', 'created_at'),
        # Индекс для статистики по пользователям
        Index('idx_donations_user_status', 'user_id', 'status', 'created_at'),
    )

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    project_id = Column(String, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = Column(String, ForeignKey("users.id"), nullable=False, index=True)
    amount = Column(Float, nullable=False)
    currency = Column(String, default="RUB")
    status = Column(String, default="succeeded", index=True)  # pending, succeeded, failed, refunded
    payment_method = Column(String, default="card")
    external_id = Column(String, nullable=True)  # ID из платежной системы
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    processed_at = Column(DateTime, nullable=True)

    # Связи
    project = relationship("ProjectDB", back_populates="donations")
    user = relationship("UserDB", back_populates="donations")


class LikeDB(Base):
    """Модель лайка в БД"""
    __tablename__ = "likes"

    project_id = Column(String, ForeignKey("projects.id", ondelete="CASCADE"), primary_key=True, index=True)
    user_id = Column(String, ForeignKey("users.id"), primary_key=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)

    # Связи
    project = relationship("ProjectDB", back_populates="likes_rel")
    user = relationship("UserDB", back_populates="likes")


class SessionDB(Base):
    """Модель сессии пользователя в БД"""
    __tablename__ = "sessions"

    token = Column(String, primary_key=True)
    user_id = Column(String, ForeignKey("users.id"), nullable=False, index=True)
    device_id = Column(String, nullable=True)
    device_info = Column(JSON, nullable=True)
    expires_at = Column(DateTime, nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    last_activity = Column(DateTime, default=datetime.utcnow, nullable=False)

