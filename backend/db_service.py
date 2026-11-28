"""Сервис для работы с базой данных"""
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, or_
from typing import List, Optional
from datetime import datetime
from models_db import UserDB, ProjectDB, CommentDB, LikeDB, SessionDB, FavoriteDB, DeviceTokenDB, VolunteerParticipationDB, MediaDB
import logging

logger = logging.getLogger(__name__)


class DatabaseService:
    """Сервис для работы с БД"""
    
    @staticmethod
    def get_user_by_email(db: Session, email: str) -> Optional[UserDB]:
        """Получить пользователя по email"""
        return db.query(UserDB).filter(UserDB.email == email, UserDB.is_deleted == False).first()
    
    @staticmethod
    def get_user_by_id(db: Session, user_id: str) -> Optional[UserDB]:
        """Получить пользователя по ID"""
        return db.query(UserDB).filter(UserDB.id == user_id, UserDB.is_deleted == False).first()
    
    @staticmethod
    def create_user(db: Session, email: str, name: str, password_hash: str) -> UserDB:
        """Создать пользователя"""
        user = UserDB(email=email, name=name, password_hash=password_hash)
        db.add(user)
        db.commit()
        db.refresh(user)
        return user
    
    @staticmethod
    def update_user(db: Session, user_id: str, update_data: dict) -> UserDB:
        """Обновить пользователя"""
        user = db.query(UserDB).filter(UserDB.id == user_id, UserDB.is_deleted == False).first()
        if not user:
            raise ValueError("User not found")
        
        for key, value in update_data.items():
            if value is not None:
                setattr(user, key, value)
        
        db.commit()
        db.refresh(user)
        return user
    
    @staticmethod
    def soft_delete_user(db: Session, user_id: str):
        """Мягкое удаление пользователя"""
        user = db.query(UserDB).filter(UserDB.id == user_id, UserDB.is_deleted == False).first()
        if not user:
            raise ValueError("User not found")
        
        user.is_deleted = True
        user.deleted_at = datetime.utcnow()
        db.commit()
    
    @staticmethod
    def get_projects(db: Session, skip: int = 0, limit: int = 100) -> List[ProjectDB]:
        """Получить список опубликованных проектов"""
        return db.query(ProjectDB).filter(
            ProjectDB.is_published == True,
            ProjectDB.moderation_status == "approved"
        ).order_by(ProjectDB.created_at.desc()).offset(skip).limit(limit).all()
    
    @staticmethod
    def get_all_projects(db: Session, skip: int = 0, limit: int = 100, status: Optional[str] = None) -> List[ProjectDB]:
        """Получить все проекты (для админ-панели)"""
        query = db.query(ProjectDB)
        if status:
            query = query.filter(ProjectDB.moderation_status == status)
        return query.order_by(ProjectDB.created_at.desc()).offset(skip).limit(limit).all()
    
    @staticmethod
    def get_project_by_id(db: Session, project_id: str) -> Optional[ProjectDB]:
        """Получить проект по ID"""
        return db.query(ProjectDB).filter(ProjectDB.id == project_id).first()
    
    @staticmethod
    def get_user_projects(db: Session, user_id: str) -> List[ProjectDB]:
        """Получить проекты пользователя"""
        return db.query(ProjectDB).filter(ProjectDB.creator_id == user_id).order_by(ProjectDB.created_at.desc()).all()
    
    @staticmethod
    def create_project(db: Session, project_data: dict) -> ProjectDB:
        """Создать проект"""
        project = ProjectDB(**project_data)
        db.add(project)
        db.commit()
        db.refresh(project)
        return project
    
    @staticmethod
    def update_project_stats(db: Session, project_id: str):
        """Обновить статистику проекта"""
        project = db.query(ProjectDB).filter(ProjectDB.id == project_id).first()
        if project:
            # Обновить количество лайков
            project.likes_count = db.query(LikeDB).filter(LikeDB.project_id == project_id).count()
            # Обновить количество комментариев
            project.comments_count = db.query(CommentDB).filter(
                CommentDB.project_id == project_id,
                CommentDB.is_deleted == False
            ).count()
            # Для волонтерского проекта supporters_count заменяется на volunteers_count
            # volunteers_count обновляется через методы участия в проекте
            db.commit()
    
    @staticmethod
    def get_comments(db: Session, project_id: str) -> List[CommentDB]:
        """Получить комментарии проекта"""
        return db.query(CommentDB).filter(
            CommentDB.project_id == project_id,
            CommentDB.is_deleted == False
        ).order_by(CommentDB.created_at.asc()).all()
    
    @staticmethod
    def create_comment(db: Session, comment_data: dict) -> CommentDB:
        """Создать комментарий"""
        comment = CommentDB(**comment_data)
        db.add(comment)
        db.commit()
        db.refresh(comment)
        # Обновить статистику проекта
        DatabaseService.update_project_stats(db, comment.project_id)
        return comment

    @staticmethod
    def toggle_like(db: Session, project_id: str, user_id: str) -> bool:
        """Переключить лайк (вернуть True если добавлен, False если удален)"""
        like = db.query(LikeDB).filter(
            LikeDB.project_id == project_id,
            LikeDB.user_id == user_id
        ).first()

        if like:
            db.delete(like)
            db.commit()
            DatabaseService.update_project_stats(db, project_id)
            return False
        else:
            like = LikeDB(project_id=project_id, user_id=user_id)
            db.add(like)
            db.commit()
            DatabaseService.update_project_stats(db, project_id)
            return True

    # === Методы для волонтерского участия ===

    @staticmethod
    def join_project(db: Session, project_id: str, user_id: str, user_name: Optional[str] = None, user_avatar: Optional[str] = None,
                     volunteer_phone: Optional[str] = None, volunteer_email: Optional[str] = None,
                     volunteer_skills: Optional[str] = None, volunteer_motivation: Optional[str] = None,
                     volunteer_availability: Optional[str] = None) -> VolunteerParticipationDB:
        """Присоединиться к проекту как волонтер (возвращает объект участия или выбрасывает ValueError)"""

        project = db.query(ProjectDB).filter(ProjectDB.id == project_id).first()
        if not project:
            raise ValueError("Project not found")

        # Проверяем, не участвует ли уже
        existing = db.query(VolunteerParticipationDB).filter(
            VolunteerParticipationDB.project_id == project_id,
            VolunteerParticipationDB.user_id == user_id
        ).first()

        if existing:
            raise ValueError("Already participating in this project")

        # Проверяем лимит волонтеров
        if project.volunteers_count >= project.max_volunteers:
            raise ValueError("Project has reached maximum volunteers")

        # Если имя пользователя не передано, берем из БД
        if not user_name:
            user = db.query(UserDB).filter(UserDB.id == user_id).first()
            if user:
                user_name = user.name
                user_avatar = user_avatar or user.avatar_url  # было avatar
            else:
                user_name = "Волонтер"

        # Создаем участие
        participation = VolunteerParticipationDB(
            project_id=project_id,
            user_id=user_id,
            user_name=user_name,
            user_avatar=user_avatar,
            volunteer_phone=volunteer_phone,
            volunteer_email=volunteer_email,
            volunteer_skills=volunteer_skills,
            volunteer_motivation=volunteer_motivation,
            volunteer_availability=volunteer_availability,
            status="active"
        )
        db.add(participation)

        # Увеличиваем счетчик волонтеров
        project.volunteers_count += 1
        db.commit()
        db.refresh(participation)
        return participation

    @staticmethod
    def leave_project(db: Session, project_id: str, user_id: str) -> bool:
        """Покинуть проект (вернуть True если успешно, False если не участвовал)"""

        participation = db.query(VolunteerParticipationDB).filter(
            VolunteerParticipationDB.project_id == project_id,
            VolunteerParticipationDB.user_id == user_id
        ).first()

        if not participation:
            return False  # Не участвовал

        db.delete(participation)

        # Уменьшаем счетчик волонтеров
        project = db.query(ProjectDB).filter(ProjectDB.id == project_id).first()
        if project and project.volunteers_count > 0:
            project.volunteers_count -= 1

        db.commit()
        return True

    @staticmethod
    def is_volunteer(db: Session, project_id: str, user_id: str) -> bool:
        """Проверить, участвует ли пользователь в проекте"""

        participation = db.query(VolunteerParticipationDB).filter(
            VolunteerParticipationDB.project_id == project_id,
            VolunteerParticipationDB.user_id == user_id,
            VolunteerParticipationDB.status == "active"
        ).first()
        return participation is not None

    @staticmethod
    def get_project_volunteers(db: Session, project_id: str) -> List[VolunteerParticipationDB]:
        """Получить список волонтеров проекта"""

        return db.query(VolunteerParticipationDB).filter(
            VolunteerParticipationDB.project_id == project_id,
            VolunteerParticipationDB.status == "active"
        ).order_by(VolunteerParticipationDB.joined_at.asc()).all()

    @staticmethod
    def get_user_volunteer_projects(db: Session, user_id: str) -> List[VolunteerParticipationDB]:
        """Получить проекты, в которых участвует пользователь"""

        return db.query(VolunteerParticipationDB).filter(
            VolunteerParticipationDB.user_id == user_id,
            VolunteerParticipationDB.status == "active"
        ).order_by(VolunteerParticipationDB.joined_at.desc()).all()

    @staticmethod
    def get_session(db: Session, token: str, update_activity: bool = False) -> Optional[SessionDB]:
        """Получить сессию по токену"""
        session = db.query(SessionDB).filter(SessionDB.token == token).first()
        if session and update_activity:
            # Обновляем last_activity при каждом обращении
            session.last_activity = datetime.utcnow()
            db.commit()
        return session
    
    @staticmethod
    def create_session(db: Session, session_data: dict) -> SessionDB:
        """Создать сессию"""
        session = SessionDB(**session_data)
        db.add(session)
        db.commit()
        db.refresh(session)
        return session
    
    @staticmethod
    def delete_session(db: Session, token: str):
        """Удалить сессию"""
        session = db.query(SessionDB).filter(SessionDB.token == token).first()
        if session:
            db.delete(session)
            db.commit()
    
    @staticmethod
    def delete_all_projects(db: Session):
        """Удалить все проекты со всеми связанными данными"""
        # Получаем все ID проектов
        project_ids = [p.id for p in db.query(ProjectDB.id).all()]

        if project_ids:
            # Удаляем связанные записи для всех проектов
            db.query(VolunteerParticipationDB).filter(VolunteerParticipationDB.project_id.in_(project_ids)).delete()
            db.query(FavoriteDB).filter(FavoriteDB.project_id.in_(project_ids)).delete()
            db.query(LikeDB).filter(LikeDB.project_id.in_(project_ids)).delete()
            db.query(CommentDB).filter(CommentDB.project_id.in_(project_ids)).delete()
            # Удаляем медиа-файлы, связанные с проектами
            db.query(MediaDB).filter(MediaDB.filename.like(f"%project%")).delete()
            # Удаляем сами проекты
            db.query(ProjectDB).delete()
            db.commit()

        return len(project_ids)

    @staticmethod
    def delete_all_users_and_data(db: Session):
        """Удалить всех пользователей и ВСЕ связанные данные (проекты, лайки, комментарии, избранное, участие, сессии, токены, медиа)"""
        # Сначала удаляем все проекты (вместе с их связанными данными)
        DatabaseService.delete_all_projects(db)

        # Получаем все ID пользователей
        user_ids = [u.id for u in db.query(UserDB.id).all()]

        if user_ids:
            # Удаляем связанные данные пользователей
            # DeviceTokenDB - токены устройств
            db.query(DeviceTokenDB).filter(DeviceTokenDB.user_id.in_(user_ids)).delete()
            # SessionDB - сессии
            db.query(SessionDB).filter(SessionDB.user_id.in_(user_ids)).delete()
            # FavoriteDB - избранное (user_id)
            db.query(FavoriteDB).filter(FavoriteDB.user_id.in_(user_ids)).delete()
            # LikeDB - лайки (user_id)
            db.query(LikeDB).filter(LikeDB.user_id.in_(user_ids)).delete()
            # CommentDB - комментарии (user_id)
            db.query(CommentDB).filter(CommentDB.user_id.in_(user_ids)).delete()
            # VolunteerParticipationDB - участие (user_id)
            db.query(VolunteerParticipationDB).filter(VolunteerParticipationDB.user_id.in_(user_ids)).delete()
            # MediaDB - медиа файлы пользователей (аватары и т.д.)
            db.query(MediaDB).filter(MediaDB.filename.like(f"%user%")).delete()
            # Удаляем самих пользователей
            db.query(UserDB).delete()
            db.commit()

        return len(user_ids)

    @staticmethod
    def get_all_users(db: Session) -> List[UserDB]:
        """Получить всех пользователей"""
        return db.query(UserDB).filter(UserDB.is_deleted == False).all()
    
    @staticmethod
    def delete_project(db: Session, project_id: str):
        """Удалить проект со всеми связанными данными"""
        project = db.query(ProjectDB).filter(ProjectDB.id == project_id).first()
        if project:
            # Удаляем связанные записи в правильном порядке (сначала дочерние таблицы)
            db.query(VolunteerParticipationDB).filter(VolunteerParticipationDB.project_id == project_id).delete()
            db.query(FavoriteDB).filter(FavoriteDB.project_id == project_id).delete()
            db.query(LikeDB).filter(LikeDB.project_id == project_id).delete()
            db.query(CommentDB).filter(CommentDB.project_id == project_id).delete()
            db.query(MediaDB).filter(MediaDB.filename.like(f"%{project_id}%")).delete()
            # Удаляем сам проект
            db.delete(project)
            db.commit()
    
    @staticmethod
    def get_stats(db: Session) -> dict:
        """Получить статистику"""
        stats = {
            "total_projects": db.query(ProjectDB).count(),
            "published_projects": db.query(ProjectDB).filter(ProjectDB.is_published == True).count(),
            "pending_projects": db.query(ProjectDB).filter(ProjectDB.moderation_status == "pending").count(),
            "total_users": db.query(UserDB).filter(UserDB.is_deleted == False).count(),
            "total_donations": 0,
            "total_amount": 0.0
        }
        return stats
    
    @staticmethod
    def toggle_favorite(db: Session, project_id: str, user_id: str) -> bool:
        """Переключить избранное (вернуть True если добавлен, False если удален)"""
        favorite = db.query(FavoriteDB).filter(
            FavoriteDB.project_id == project_id,
            FavoriteDB.user_id == user_id
        ).first()
        
        if favorite:
            db.delete(favorite)
            db.commit()
            return False
        else:
            favorite = FavoriteDB(project_id=project_id, user_id=user_id)
            db.add(favorite)
            db.commit()
            return True
    
    @staticmethod
    def is_favorite(db: Session, project_id: str, user_id: str) -> bool:
        """Проверить, находится ли проект в избранном"""
        favorite = db.query(FavoriteDB).filter(
            FavoriteDB.project_id == project_id,
            FavoriteDB.user_id == user_id
        ).first()
        return favorite is not None
    
    @staticmethod
    def get_favorite_projects(db: Session, user_id: str) -> List[ProjectDB]:
        """Получить избранные проекты пользователя"""
        return db.query(ProjectDB).join(
            FavoriteDB, FavoriteDB.project_id == ProjectDB.id
        ).filter(
            FavoriteDB.user_id == user_id,
            ProjectDB.is_published == True,
            ProjectDB.moderation_status == "approved"
        ).order_by(ProjectDB.created_at.desc()).all()

    @staticmethod
    def upsert_device_token(db: Session, user_id: str, token: str, platform: Optional[str] = None):
        """Создать или обновить токен устройства для push"""
        existing = db.query(DeviceTokenDB).filter(DeviceTokenDB.token == token).first()
        if existing:
            existing.user_id = user_id
            existing.platform = platform
            db.commit()
            return existing

        entity = DeviceTokenDB(user_id=user_id, token=token, platform=platform)
        db.add(entity)
        db.commit()
        db.refresh(entity)
        return entity

    @staticmethod
    def delete_device_token(db: Session, user_id: str, token: str) -> bool:
        """Удалить токен устройства пользователя"""
        entity = db.query(DeviceTokenDB).filter(
            DeviceTokenDB.user_id == user_id,
            DeviceTokenDB.token == token
        ).first()
        if not entity:
            return False
        db.delete(entity)
        db.commit()
        return True

    @staticmethod
    def get_user_device_tokens(db: Session, user_id: str) -> List[str]:
        """Получить все device tokens пользователя"""
        rows = db.query(DeviceTokenDB.token).filter(DeviceTokenDB.user_id == user_id).all()
        return [row[0] for row in rows]
