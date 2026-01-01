"""
Сервис для работы с базой данных
Преобразует между Pydantic моделями и SQLAlchemy моделями
"""
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, or_
from typing import List, Optional
from datetime import datetime, timedelta
from models_db import UserDB, ProjectDB, CommentDB, DonationDB, LikeDB, SessionDB


class DatabaseService:
    """Сервис для работы с БД"""
    
    def __init__(self, db: Session):
        self.db = db
    
    # ==================== USERS ====================
    
    def get_user(self, user_id: str) -> Optional[UserDB]:
        """Получить пользователя по ID"""
        return self.db.query(UserDB).filter(
            UserDB.id == user_id,
            UserDB.is_deleted == False
        ).first()
    
    def get_user_by_email(self, email: str) -> Optional[UserDB]:
        """Получить пользователя по email"""
        return self.db.query(UserDB).filter(
            UserDB.email == email,
            UserDB.is_deleted == False
        ).first()
    
    def create_user(self, email: str, name: str, password_hash: str = None) -> UserDB:
        """Создать нового пользователя"""
        user = UserDB(
            id=str(uuid.uuid4()),
            email=email,
            name=name,
            password_hash=password_hash,
            created_at=datetime.utcnow()
        )
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user
    
    def delete_user(self, user_id: str, soft_delete: bool = True):
        """Удалить пользователя (soft delete)"""
        user = self.get_user(user_id)
        if user:
            if soft_delete:
                user.is_deleted = True
                user.deleted_at = datetime.utcnow()
            else:
                self.db.delete(user)
            self.db.commit()
    
    def get_all_users(self, include_deleted: bool = False) -> List[UserDB]:
        """Получить всех пользователей"""
        query = self.db.query(UserDB)
        if not include_deleted:
            query = query.filter(UserDB.is_deleted == False)
        return query.order_by(UserDB.created_at.desc()).all()
    
    # ==================== PROJECTS ====================
    
    def get_project(self, project_id: str) -> Optional[ProjectDB]:
        """Получить проект по ID"""
        return self.db.query(ProjectDB).filter(ProjectDB.id == project_id).first()
    
    def get_published_projects(self, limit: int = 100, offset: int = 0) -> List[ProjectDB]:
        """Получить опубликованные проекты"""
        return self.db.query(ProjectDB).filter(
            ProjectDB.is_published == True
        ).order_by(ProjectDB.created_at.desc()).limit(limit).offset(offset).all()
    
    def get_pending_projects(self) -> List[ProjectDB]:
        """Получить проекты на модерации"""
        return self.db.query(ProjectDB).filter(
            ProjectDB.moderation_status == "pending"
        ).order_by(ProjectDB.created_at.desc()).all()
    
    def get_all_projects(self) -> List[ProjectDB]:
        """Получить все проекты (для админ-панели)"""
        return self.db.query(ProjectDB).order_by(ProjectDB.created_at.desc()).all()
    
    def create_project(self, project_data: dict) -> ProjectDB:
        """Создать новый проект"""
        project = ProjectDB(
            id=str(uuid.uuid4()),
            title=project_data["title"],
            description=project_data["description"],
            goal=project_data["goal"],
            current=0.0,
            category=project_data.get("category", "general"),
            video_url=project_data.get("video_url"),
            image_urls=project_data.get("image_urls", []),
            creator_id=project_data.get("creator_id"),
            creator_name=project_data.get("creator_name"),
            creator_avatar=project_data.get("creator_avatar"),
            is_published=False,
            moderation_status="pending",
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        self.db.add(project)
        self.db.commit()
        self.db.refresh(project)
        return project
    
    def approve_project(self, project_id: str) -> Optional[ProjectDB]:
        """Одобрить проект"""
        project = self.get_project(project_id)
        if project:
            project.is_published = True
            project.moderation_status = "approved"
            project.updated_at = datetime.utcnow()
            self.db.commit()
            self.db.refresh(project)
        return project
    
    def reject_project(self, project_id: str, reason: Optional[str] = None) -> Optional[ProjectDB]:
        """Отклонить проект"""
        project = self.get_project(project_id)
        if project:
            project.is_published = False
            project.moderation_status = "rejected"
            if reason:
                project.moderation_notes = reason
            project.updated_at = datetime.utcnow()
            self.db.commit()
            self.db.refresh(project)
        return project
    
    def delete_project(self, project_id: str):
        """Удалить проект"""
        project = self.get_project(project_id)
        if project:
            self.db.delete(project)
            self.db.commit()
    
    def update_project_stats(self, project_id: str):
        """Обновить статистику проекта (лайки, комментарии, донаты)"""
        project = self.get_project(project_id)
        if project:
            project.likes_count = self.db.query(func.count(LikeDB.user_id)).filter(
                LikeDB.project_id == project_id
            ).scalar() or 0
            
            project.comments_count = self.db.query(func.count(CommentDB.id)).filter(
                CommentDB.project_id == project_id,
                CommentDB.is_deleted == False
            ).scalar() or 0
            
            project.supporters_count = self.db.query(func.count(func.distinct(DonationDB.user_id))).filter(
                DonationDB.project_id == project_id,
                DonationDB.status == "succeeded"
            ).scalar() or 0
            
            self.db.commit()
    
    # ==================== COMMENTS ====================
    
    def get_comments(self, project_id: str) -> List[CommentDB]:
        """Получить комментарии проекта"""
        return self.db.query(CommentDB).filter(
            CommentDB.project_id == project_id,
            CommentDB.is_deleted == False
        ).order_by(CommentDB.created_at.desc()).all()
    
    def create_comment(self, project_id: str, user_id: str, user_name: str, content: str) -> CommentDB:
        """Создать комментарий"""
        comment = CommentDB(
            id=str(uuid.uuid4()),
            project_id=project_id,
            user_id=user_id,
            user_name=user_name,
            content=content,
            created_at=datetime.utcnow()
        )
        self.db.add(comment)
        self.db.commit()
        self.db.refresh(comment)
        
        # Обновляем счетчик комментариев
        self.update_project_stats(project_id)
        
        return comment
    
    def delete_comment(self, comment_id: str, project_id: str):
        """Удалить комментарий"""
        comment = self.db.query(CommentDB).filter(CommentDB.id == comment_id).first()
        if comment:
            comment.is_deleted = True
            comment.deleted_at = datetime.utcnow()
            self.db.commit()
            self.update_project_stats(project_id)
    
    def get_recent_comments(self, limit: int = 20) -> List[CommentDB]:
        """Получить последние комментарии"""
        return self.db.query(CommentDB).filter(
            CommentDB.is_deleted == False
        ).order_by(CommentDB.created_at.desc()).limit(limit).all()
    
    def get_all_comments(self) -> List[CommentDB]:
        """Получить все комментарии (для админ-панели)"""
        return self.db.query(CommentDB).filter(
            CommentDB.is_deleted == False
        ).order_by(CommentDB.created_at.desc()).all()
    
    # ==================== DONATIONS ====================
    
    def get_donations(self, project_id: str) -> List[DonationDB]:
        """Получить донаты проекта"""
        return self.db.query(DonationDB).filter(
            DonationDB.project_id == project_id
        ).order_by(DonationDB.created_at.desc()).all()
    
    def create_donation(self, project_id: str, user_id: str, amount: float) -> DonationDB:
        """Создать донат"""
        donation = DonationDB(
            id=str(uuid.uuid4()),
            project_id=project_id,
            user_id=user_id,
            amount=amount,
            status="succeeded",
            created_at=datetime.utcnow(),
            processed_at=datetime.utcnow()
        )
        self.db.add(donation)
        
        # Обновляем сумму проекта
        project = self.get_project(project_id)
        if project:
            project.current += amount
            project.updated_at = datetime.utcnow()
        
        self.db.commit()
        self.db.refresh(donation)
        
        # Обновляем статистику
        self.update_project_stats(project_id)
        
        return donation
    
    def get_total_donations_amount(self) -> float:
        """Получить общую сумму всех донатов"""
        result = self.db.query(func.sum(DonationDB.amount)).filter(
            DonationDB.status == "succeeded"
        ).scalar()
        return float(result) if result else 0.0
    
    def get_recent_donations_amount(self, days: int = 7) -> float:
        """Получить сумму донатов за последние N дней"""
        since = datetime.utcnow() - timedelta(days=days)
        result = self.db.query(func.sum(DonationDB.amount)).filter(
            DonationDB.status == "succeeded",
            DonationDB.created_at >= since
        ).scalar()
        return float(result) if result else 0.0
    
    def get_all_donations(self) -> List[DonationDB]:
        """Получить все донаты (для админ-панели)"""
        return self.db.query(DonationDB).filter(
            DonationDB.status == "succeeded"
        ).order_by(DonationDB.created_at.desc()).all()
    
    def get_donations_by_project(self) -> dict:
        """Получить донаты, сгруппированные по проектам"""
        all_donations = self.get_all_donations()
        result = {}
        for donation in all_donations:
            if donation.project_id not in result:
                result[donation.project_id] = []
            result[donation.project_id].append(donation)
        return result
    
    # ==================== LIKES ====================
    
    def like_project(self, project_id: str, user_id: str) -> bool:
        """Лайкнуть проект"""
        existing = self.db.query(LikeDB).filter(
            LikeDB.project_id == project_id,
            LikeDB.user_id == user_id
        ).first()
        
        if existing:
            return False  # Уже лайкнуто
        
        like = LikeDB(
            project_id=project_id,
            user_id=user_id,
            created_at=datetime.utcnow()
        )
        self.db.add(like)
        self.db.commit()
        
        self.update_project_stats(project_id)
        return True
    
    def unlike_project(self, project_id: str, user_id: str) -> bool:
        """Убрать лайк"""
        like = self.db.query(LikeDB).filter(
            LikeDB.project_id == project_id,
            LikeDB.user_id == user_id
        ).first()
        
        if like:
            self.db.delete(like)
            self.db.commit()
            self.update_project_stats(project_id)
            return True
        return False
    
    def is_liked(self, project_id: str, user_id: str) -> bool:
        """Проверить, лайкнул ли пользователь проект"""
        return self.db.query(LikeDB).filter(
            LikeDB.project_id == project_id,
            LikeDB.user_id == user_id
        ).first() is not None
    
    # ==================== SESSIONS ====================
    
    def create_session(self, token: str, user_id: str, device_id: str = None, device_info: dict = None) -> SessionDB:
        """Создать сессию"""
        expires_at = datetime.utcnow() + timedelta(days=30)
        session = SessionDB(
            token=token,
            user_id=user_id,
            device_id=device_id,
            device_info=device_info,
            expires_at=expires_at,
            created_at=datetime.utcnow(),
            last_activity=datetime.utcnow()
        )
        self.db.add(session)
        self.db.commit()
        self.db.refresh(session)
        return session
    
    def get_session(self, token: str) -> Optional[SessionDB]:
        """Получить сессию по токену"""
        return self.db.query(SessionDB).filter(
            SessionDB.token == token,
            SessionDB.expires_at > datetime.utcnow()
        ).first()
    
    def delete_session(self, token: str):
        """Удалить сессию"""
        session = self.db.query(SessionDB).filter(SessionDB.token == token).first()
        if session:
            self.db.delete(session)
            self.db.commit()
    
    def cleanup_expired_sessions(self):
        """Очистить истекшие сессии"""
        self.db.query(SessionDB).filter(
            SessionDB.expires_at < datetime.utcnow()
        ).delete()
        self.db.commit()


Преобразует между Pydantic моделями и SQLAlchemy моделями
"""
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, or_
from typing import List, Optional
from datetime import datetime, timedelta
from models_db import UserDB, ProjectDB, CommentDB, DonationDB, LikeDB, SessionDB


class DatabaseService:
    """Сервис для работы с БД"""
    
    def __init__(self, db: Session):
        self.db = db
    
    # ==================== USERS ====================
    
    def get_user(self, user_id: str) -> Optional[UserDB]:
        """Получить пользователя по ID"""
        return self.db.query(UserDB).filter(
            UserDB.id == user_id,
            UserDB.is_deleted == False
        ).first()
    
    def get_user_by_email(self, email: str) -> Optional[UserDB]:
        """Получить пользователя по email"""
        return self.db.query(UserDB).filter(
            UserDB.email == email,
            UserDB.is_deleted == False
        ).first()
    
    def create_user(self, email: str, name: str, password_hash: str = None) -> UserDB:
        """Создать нового пользователя"""
        user = UserDB(
            id=str(uuid.uuid4()),
            email=email,
            name=name,
            password_hash=password_hash,
            created_at=datetime.utcnow()
        )
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user
    
    def delete_user(self, user_id: str, soft_delete: bool = True):
        """Удалить пользователя (soft delete)"""
        user = self.get_user(user_id)
        if user:
            if soft_delete:
                user.is_deleted = True
                user.deleted_at = datetime.utcnow()
            else:
                self.db.delete(user)
            self.db.commit()
    
    def get_all_users(self, include_deleted: bool = False) -> List[UserDB]:
        """Получить всех пользователей"""
        query = self.db.query(UserDB)
        if not include_deleted:
            query = query.filter(UserDB.is_deleted == False)
        return query.order_by(UserDB.created_at.desc()).all()
    
    # ==================== PROJECTS ====================
    
    def get_project(self, project_id: str) -> Optional[ProjectDB]:
        """Получить проект по ID"""
        return self.db.query(ProjectDB).filter(ProjectDB.id == project_id).first()
    
    def get_published_projects(self, limit: int = 100, offset: int = 0) -> List[ProjectDB]:
        """Получить опубликованные проекты"""
        return self.db.query(ProjectDB).filter(
            ProjectDB.is_published == True
        ).order_by(ProjectDB.created_at.desc()).limit(limit).offset(offset).all()
    
    def get_pending_projects(self) -> List[ProjectDB]:
        """Получить проекты на модерации"""
        return self.db.query(ProjectDB).filter(
            ProjectDB.moderation_status == "pending"
        ).order_by(ProjectDB.created_at.desc()).all()
    
    def get_all_projects(self) -> List[ProjectDB]:
        """Получить все проекты (для админ-панели)"""
        return self.db.query(ProjectDB).order_by(ProjectDB.created_at.desc()).all()
    
    def create_project(self, project_data: dict) -> ProjectDB:
        """Создать новый проект"""
        project = ProjectDB(
            id=str(uuid.uuid4()),
            title=project_data["title"],
            description=project_data["description"],
            goal=project_data["goal"],
            current=0.0,
            category=project_data.get("category", "general"),
            video_url=project_data.get("video_url"),
            image_urls=project_data.get("image_urls", []),
            creator_id=project_data.get("creator_id"),
            creator_name=project_data.get("creator_name"),
            creator_avatar=project_data.get("creator_avatar"),
            is_published=False,
            moderation_status="pending",
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        self.db.add(project)
        self.db.commit()
        self.db.refresh(project)
        return project
    
    def approve_project(self, project_id: str) -> Optional[ProjectDB]:
        """Одобрить проект"""
        project = self.get_project(project_id)
        if project:
            project.is_published = True
            project.moderation_status = "approved"
            project.updated_at = datetime.utcnow()
            self.db.commit()
            self.db.refresh(project)
        return project
    
    def reject_project(self, project_id: str, reason: Optional[str] = None) -> Optional[ProjectDB]:
        """Отклонить проект"""
        project = self.get_project(project_id)
        if project:
            project.is_published = False
            project.moderation_status = "rejected"
            if reason:
                project.moderation_notes = reason
            project.updated_at = datetime.utcnow()
            self.db.commit()
            self.db.refresh(project)
        return project
    
    def delete_project(self, project_id: str):
        """Удалить проект"""
        project = self.get_project(project_id)
        if project:
            self.db.delete(project)
            self.db.commit()
    
    def update_project_stats(self, project_id: str):
        """Обновить статистику проекта (лайки, комментарии, донаты)"""
        project = self.get_project(project_id)
        if project:
            project.likes_count = self.db.query(func.count(LikeDB.user_id)).filter(
                LikeDB.project_id == project_id
            ).scalar() or 0
            
            project.comments_count = self.db.query(func.count(CommentDB.id)).filter(
                CommentDB.project_id == project_id,
                CommentDB.is_deleted == False
            ).scalar() or 0
            
            project.supporters_count = self.db.query(func.count(func.distinct(DonationDB.user_id))).filter(
                DonationDB.project_id == project_id,
                DonationDB.status == "succeeded"
            ).scalar() or 0
            
            self.db.commit()
    
    # ==================== COMMENTS ====================
    
    def get_comments(self, project_id: str) -> List[CommentDB]:
        """Получить комментарии проекта"""
        return self.db.query(CommentDB).filter(
            CommentDB.project_id == project_id,
            CommentDB.is_deleted == False
        ).order_by(CommentDB.created_at.desc()).all()
    
    def create_comment(self, project_id: str, user_id: str, user_name: str, content: str) -> CommentDB:
        """Создать комментарий"""
        comment = CommentDB(
            id=str(uuid.uuid4()),
            project_id=project_id,
            user_id=user_id,
            user_name=user_name,
            content=content,
            created_at=datetime.utcnow()
        )
        self.db.add(comment)
        self.db.commit()
        self.db.refresh(comment)
        
        # Обновляем счетчик комментариев
        self.update_project_stats(project_id)
        
        return comment
    
    def delete_comment(self, comment_id: str, project_id: str):
        """Удалить комментарий"""
        comment = self.db.query(CommentDB).filter(CommentDB.id == comment_id).first()
        if comment:
            comment.is_deleted = True
            comment.deleted_at = datetime.utcnow()
            self.db.commit()
            self.update_project_stats(project_id)
    
    def get_recent_comments(self, limit: int = 20) -> List[CommentDB]:
        """Получить последние комментарии"""
        return self.db.query(CommentDB).filter(
            CommentDB.is_deleted == False
        ).order_by(CommentDB.created_at.desc()).limit(limit).all()
    
    def get_all_comments(self) -> List[CommentDB]:
        """Получить все комментарии (для админ-панели)"""
        return self.db.query(CommentDB).filter(
            CommentDB.is_deleted == False
        ).order_by(CommentDB.created_at.desc()).all()
    
    # ==================== DONATIONS ====================
    
    def get_donations(self, project_id: str) -> List[DonationDB]:
        """Получить донаты проекта"""
        return self.db.query(DonationDB).filter(
            DonationDB.project_id == project_id
        ).order_by(DonationDB.created_at.desc()).all()
    
    def create_donation(self, project_id: str, user_id: str, amount: float) -> DonationDB:
        """Создать донат"""
        donation = DonationDB(
            id=str(uuid.uuid4()),
            project_id=project_id,
            user_id=user_id,
            amount=amount,
            status="succeeded",
            created_at=datetime.utcnow(),
            processed_at=datetime.utcnow()
        )
        self.db.add(donation)
        
        # Обновляем сумму проекта
        project = self.get_project(project_id)
        if project:
            project.current += amount
            project.updated_at = datetime.utcnow()
        
        self.db.commit()
        self.db.refresh(donation)
        
        # Обновляем статистику
        self.update_project_stats(project_id)
        
        return donation
    
    def get_total_donations_amount(self) -> float:
        """Получить общую сумму всех донатов"""
        result = self.db.query(func.sum(DonationDB.amount)).filter(
            DonationDB.status == "succeeded"
        ).scalar()
        return float(result) if result else 0.0
    
    def get_recent_donations_amount(self, days: int = 7) -> float:
        """Получить сумму донатов за последние N дней"""
        since = datetime.utcnow() - timedelta(days=days)
        result = self.db.query(func.sum(DonationDB.amount)).filter(
            DonationDB.status == "succeeded",
            DonationDB.created_at >= since
        ).scalar()
        return float(result) if result else 0.0
    
    def get_all_donations(self) -> List[DonationDB]:
        """Получить все донаты (для админ-панели)"""
        return self.db.query(DonationDB).filter(
            DonationDB.status == "succeeded"
        ).order_by(DonationDB.created_at.desc()).all()
    
    def get_donations_by_project(self) -> dict:
        """Получить донаты, сгруппированные по проектам"""
        all_donations = self.get_all_donations()
        result = {}
        for donation in all_donations:
            if donation.project_id not in result:
                result[donation.project_id] = []
            result[donation.project_id].append(donation)
        return result
    
    # ==================== LIKES ====================
    
    def like_project(self, project_id: str, user_id: str) -> bool:
        """Лайкнуть проект"""
        existing = self.db.query(LikeDB).filter(
            LikeDB.project_id == project_id,
            LikeDB.user_id == user_id
        ).first()
        
        if existing:
            return False  # Уже лайкнуто
        
        like = LikeDB(
            project_id=project_id,
            user_id=user_id,
            created_at=datetime.utcnow()
        )
        self.db.add(like)
        self.db.commit()
        
        self.update_project_stats(project_id)
        return True
    
    def unlike_project(self, project_id: str, user_id: str) -> bool:
        """Убрать лайк"""
        like = self.db.query(LikeDB).filter(
            LikeDB.project_id == project_id,
            LikeDB.user_id == user_id
        ).first()
        
        if like:
            self.db.delete(like)
            self.db.commit()
            self.update_project_stats(project_id)
            return True
        return False
    
    def is_liked(self, project_id: str, user_id: str) -> bool:
        """Проверить, лайкнул ли пользователь проект"""
        return self.db.query(LikeDB).filter(
            LikeDB.project_id == project_id,
            LikeDB.user_id == user_id
        ).first() is not None
    
    # ==================== SESSIONS ====================
    
    def create_session(self, token: str, user_id: str, device_id: str = None, device_info: dict = None) -> SessionDB:
        """Создать сессию"""
        expires_at = datetime.utcnow() + timedelta(days=30)
        session = SessionDB(
            token=token,
            user_id=user_id,
            device_id=device_id,
            device_info=device_info,
            expires_at=expires_at,
            created_at=datetime.utcnow(),
            last_activity=datetime.utcnow()
        )
        self.db.add(session)
        self.db.commit()
        self.db.refresh(session)
        return session
    
    def get_session(self, token: str) -> Optional[SessionDB]:
        """Получить сессию по токену"""
        return self.db.query(SessionDB).filter(
            SessionDB.token == token,
            SessionDB.expires_at > datetime.utcnow()
        ).first()
    
    def delete_session(self, token: str):
        """Удалить сессию"""
        session = self.db.query(SessionDB).filter(SessionDB.token == token).first()
        if session:
            self.db.delete(session)
            self.db.commit()
    
    def cleanup_expired_sessions(self):
        """Очистить истекшие сессии"""
        self.db.query(SessionDB).filter(
            SessionDB.expires_at < datetime.utcnow()
        ).delete()
        self.db.commit()

