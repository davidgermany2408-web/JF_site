"""
SQLAlchemy модели для базы данных
"""
from sqlalchemy import Column, String, Float, Integer, Boolean, DateTime, Text, ForeignKey, JSON, Index
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()


class UserDB(Base):
    """Модель пользователя"""
    __tablename__ = "users"
    
    id = Column(String, primary_key=True, index=True)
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
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Индексы
    __table_args__ = (
        Index('idx_users_email', 'email'),
        Index('idx_users_created_at', 'created_at'),
    )


class ProjectDB(Base):
    """Модель проекта"""
    __tablename__ = "projects"
    
    id = Column(String, primary_key=True, index=True)
    title = Column(String, nullable=False, index=True)
    description = Column(Text, nullable=False)
    goal = Column(Float, nullable=False)
    current = Column(Float, default=0.0, nullable=False)
    category = Column(String, default="general", nullable=False, index=True)
    video_url = Column(String, nullable=True)
    image_urls = Column(JSON, default=list, nullable=False)
    creator_id = Column(String, ForeignKey("users.id"), nullable=True, index=True)
    creator_name = Column(String, nullable=True)
    creator_avatar = Column(String, nullable=True)
    is_published = Column(Boolean, default=False, nullable=False, index=True)
    moderation_status = Column(String, default="pending", nullable=False, index=True)  # pending, approved, rejected
    moderation_notes = Column(Text, nullable=True)
    likes_count = Column(Integer, default=0, nullable=False)
    comments_count = Column(Integer, default=0, nullable=False)
    supporters_count = Column(Integer, default=0, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Связи
    creator = relationship("UserDB", foreign_keys=[creator_id])
    
    # Индексы
    __table_args__ = (
        Index('idx_projects_creator_id', 'creator_id'),
        Index('idx_projects_status', 'moderation_status', 'is_published'),
        Index('idx_projects_created_at', 'created_at'),
        Index('idx_projects_category', 'category'),
    )


class CommentDB(Base):
    """Модель комментария"""
    __tablename__ = "comments"
    
    id = Column(String, primary_key=True, index=True)
    project_id = Column(String, ForeignKey("projects.id"), nullable=False, index=True)
    user_id = Column(String, ForeignKey("users.id"), nullable=False, index=True)
    user_name = Column(String, nullable=False)
    content = Column(Text, nullable=False)
    is_deleted = Column(Boolean, default=False, nullable=False)
    deleted_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    
    # Связи
    project = relationship("ProjectDB", foreign_keys=[project_id])
    user = relationship("UserDB", foreign_keys=[user_id])
    
    # Индексы
    __table_args__ = (
        Index('idx_comments_project_id', 'project_id', 'is_deleted'),
        Index('idx_comments_created_at', 'created_at'),
    )


class DonationDB(Base):
    """Модель доната"""
    __tablename__ = "donations"
    
    id = Column(String, primary_key=True, index=True)
    project_id = Column(String, ForeignKey("projects.id"), nullable=False, index=True)
    user_id = Column(String, ForeignKey("users.id"), nullable=False, index=True)
    amount = Column(Float, nullable=False)
    status = Column(String, default="succeeded", nullable=False, index=True)  # succeeded, failed, pending
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    processed_at = Column(DateTime, nullable=True)
    
    # Связи
    project = relationship("ProjectDB", foreign_keys=[project_id])
    user = relationship("UserDB", foreign_keys=[user_id])
    
    # Индексы
    __table_args__ = (
        Index('idx_donations_project_id', 'project_id', 'status'),
        Index('idx_donations_user_id', 'user_id'),
        Index('idx_donations_created_at', 'created_at'),
    )


class LikeDB(Base):
    """Модель лайка"""
    __tablename__ = "likes"
    
    project_id = Column(String, ForeignKey("projects.id"), primary_key=True, nullable=False)
    user_id = Column(String, ForeignKey("users.id"), primary_key=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Связи
    project = relationship("ProjectDB", foreign_keys=[project_id])
    user = relationship("UserDB", foreign_keys=[user_id])
    
    # Индексы
    __table_args__ = (
        Index('idx_likes_project_user', 'project_id', 'user_id'),
    )


class SessionDB(Base):
    """Модель сессии пользователя"""
    __tablename__ = "sessions"
    
    token = Column(String, primary_key=True, index=True)
    user_id = Column(String, ForeignKey("users.id"), nullable=False, index=True)
    device_id = Column(String, nullable=True)
    device_info = Column(JSON, nullable=True)
    expires_at = Column(DateTime, nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    last_activity = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Связи
    user = relationship("UserDB", foreign_keys=[user_id])
    
    # Индексы
    __table_args__ = (
        Index('idx_sessions_user_id', 'user_id'),
        Index('idx_sessions_expires_at', 'expires_at'),
    )
