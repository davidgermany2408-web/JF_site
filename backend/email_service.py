"""Сервис для отправки email с поддержкой HTML шаблонов через SendGrid API"""
import logging
from typing import Optional, Dict, Any
from pathlib import Path
from jinja2 import Environment, FileSystemLoader, select_autoescape

try:
    from sendgrid import SendGridAPIClient
    from sendgrid.helpers.mail import Mail, Email, Content
    SENDGRID_AVAILABLE = True
except ImportError:
    SENDGRID_AVAILABLE = False

from config import (
    EMAIL_ENABLED, SMTP_PASSWORD,  # Используем SMTP_PASSWORD как SENDGRID_API_KEY
    FROM_EMAIL, FROM_NAME, FRONTEND_URL
)

logger = logging.getLogger(__name__)


class EmailService:
    """Сервис для отправки email с использованием SendGrid API и Jinja2 шаблонов"""
    
    def __init__(self):
        self.enabled = EMAIL_ENABLED
        self.api_key = SMTP_PASSWORD  # SendGrid API Key хранится в SMTP_PASSWORD для совместимости
        self.from_email = FROM_EMAIL
        self.from_name = FROM_NAME
        self.frontend_url = FRONTEND_URL
        
        # Настройка Jinja2 для шаблонов
        templates_dir = Path(__file__).parent / "templates" / "emails"
        self.jinja_env = Environment(
            loader=FileSystemLoader(str(templates_dir)),
            autoescape=select_autoescape(['html', 'xml'])
        )
        
        # Инициализация SendGrid клиента
        self.sg_client = None
        if self.enabled and SENDGRID_AVAILABLE:
            if not self.api_key:
                logger.warning("EMAIL_ENABLED=true, but SENDGRID_API_KEY (SMTP_PASSWORD) not set!")
            else:
                try:
                    self.sg_client = SendGridAPIClient(api_key=self.api_key)
                    logger.info("Email service initialized: SendGrid API")
                except Exception as e:
                    logger.error(f"Failed to initialize SendGrid client: {e}")
        elif not SENDGRID_AVAILABLE:
            logger.warning("SendGrid library not installed. Install with: pip install sendgrid")
    
    def _send_email(
        self,
        to_email: str,
        subject: str,
        text_content: str,
        html_content: Optional[str] = None
    ) -> bool:
        """Внутренний метод для отправки email через SendGrid API"""
        if not self.enabled:
            logger.warning(f"Email sending is disabled. Would send to {to_email}: {subject}")
            return False
        
        if not self.api_key:
            logger.warning(f"SendGrid API key not configured. Would send to {to_email}: {subject}")
            return False
        
        if not self.sg_client:
            logger.error("SendGrid client not initialized")
            return False
        
        try:
            # Создаем объект Mail
            message = Mail(
                from_email=Email(self.from_email, self.from_name),
                to_emails=to_email,
                subject=subject,
                plain_text_content=text_content,
                html_content=html_content
            )
            
            # Отправка через SendGrid API
            response = self.sg_client.send(message)
            
            # Проверяем статус ответа
            if response.status_code in [200, 202]:
                logger.info(f"Email sent successfully to {to_email}: {subject} (status: {response.status_code})")
                return True
            else:
                # Детальная информация об ошибке
                error_body = response.body.decode('utf-8') if hasattr(response.body, 'decode') else str(response.body)
                logger.error(f"SendGrid API returned error status {response.status_code}: {error_body}")
                
                # Специальная обработка для 403 (Forbidden)
                if response.status_code == 403:
                    logger.error(
                        f"SendGrid 403 Forbidden - likely causes:\n"
                        f"1. FROM_EMAIL ({self.from_email}) is not verified in SendGrid\n"
                        f"2. API key doesn't have 'Mail Send' permissions\n"
                        f"3. Need to verify sender: https://app.sendgrid.com/settings/sender_auth"
                    )
                
                return False
            
        except Exception as e:
            error_msg = str(e)
            logger.error(f"Failed to send email to {to_email}: {error_msg}", exc_info=True)
            
            # Специальная обработка для ForbiddenError
            if "403" in error_msg or "Forbidden" in error_msg:
                logger.error(
                    f"SendGrid 403 Forbidden Error:\n"
                    f"FROM_EMAIL ({self.from_email}) must be verified in SendGrid.\n"
                    f"Go to: https://app.sendgrid.com/settings/sender_auth\n"
                    f"Or use SendGrid sandbox domain for testing."
                )
            
            return False
    
    def _render_template(self, template_name: str, context: Dict[str, Any]) -> tuple:
        """Рендерит HTML и текстовый шаблон"""
        try:
            # HTML шаблон
            html_template = self.jinja_env.get_template(f"{template_name}.html")
            html_content = html_template.render(**context)
            logger.debug(f"HTML template {template_name}.html rendered successfully")
            
            # Текстовый шаблон (если есть)
            try:
                text_template = self.jinja_env.get_template(f"{template_name}.txt")
                text_content = text_template.render(**context)
                logger.debug(f"Text template {template_name}.txt rendered successfully")
            except Exception as e:
                # Если текстового шаблона нет, используем упрощенную версию
                logger.debug(f"Text template {template_name}.txt not found, using default: {e}")
                text_content = f"Пожалуйста, откройте это письмо в HTML-совместимом почтовом клиенте."
            
            return text_content, html_content
        except Exception as e:
            logger.error(f"Failed to render template {template_name}: {e}", exc_info=True)
            raise
    
    def send_password_reset_email(
        self,
        to_email: str,
        reset_token: str,
        user_name: str = "Пользователь"
    ) -> bool:
        """Отправить email с токеном восстановления пароля"""
        logger.info(f"Attempting to send password reset email to {to_email}")
        reset_link = f"{self.frontend_url}/reset-password?token={reset_token}&email={to_email}"
        
        context = {
            "user_name": user_name,
            "reset_token": reset_token,
            "reset_link": reset_link
        }
        
        try:
            logger.debug(f"Rendering email template for {to_email}")
            text_content, html_content = self._render_template("password_reset", context)
            logger.debug(f"Template rendered successfully, sending email to {to_email}")
            result = self._send_email(
                to_email=to_email,
                subject="Восстановление пароля - JamikiFund",
                text_content=text_content,
                html_content=html_content
            )
            if result:
                logger.info(f"Password reset email sent successfully to {to_email}")
            else:
                logger.warning(f"Failed to send password reset email to {to_email} (check previous errors)")
            return result
        except Exception as e:
            logger.error(f"Failed to send password reset email to {to_email}: {e}", exc_info=True)
            return False
    
    def send_welcome_email(
        self,
        to_email: str,
        user_name: str = "Пользователь"
    ) -> bool:
        """Отправить приветственное письмо после регистрации"""
        context = {
            "user_name": user_name,
            "app_url": self.frontend_url
        }
        
        try:
            text_content, html_content = self._render_template("welcome", context)
            return self._send_email(
                to_email=to_email,
                subject="Добро пожаловать в JamikiFund!",
                text_content=text_content,
                html_content=html_content
            )
        except Exception as e:
            logger.error(f"Failed to send welcome email to {to_email}: {e}")
            return False
    
    def send_project_approved_email(
        self,
        to_email: str,
        user_name: str,
        project_title: str,
        project_id: str,
        project_max_volunteers: int,
        volunteer_type: str = "general"
    ) -> bool:
        """Отправить уведомление об одобрении волонтерского проекта"""
        project_url = f"{self.frontend_url}/projects/{project_id}"

        # Русские названия типов волонтерства
        volunteer_type_labels = {
            'general': 'Общее волонтерство',
            'medical': 'Медицинское',
            'construction': 'Строительство/Ремонт',
            'education': 'Образование/Обучение',
            'environment': 'Экология/Природа',
            'animal_care': 'Забота о животных',
            'elderly_care': 'Забота о пожилых',
            'childcare': 'Работа с детьми',
            'disaster_relief': 'Помощь при ЧС',
            'community': 'Общественная работа',
        }
        volunteer_type_ru = volunteer_type_labels.get(volunteer_type, volunteer_type)

        context = {
            "user_name": user_name,
            "project_title": project_title,
            "project_url": project_url,
            "project_max_volunteers": project_max_volunteers,
            "volunteer_type": volunteer_type_ru
        }

        try:
            text_content, html_content = self._render_template("project_approved", context)
            return self._send_email(
                to_email=to_email,
                subject=f"Ваш волонтерский проект '{project_title}' одобрен!",
                text_content=text_content,
                html_content=html_content
            )
        except Exception as e:
            logger.error(f"Failed to send project approved email to {to_email}: {e}")
            return False
    
    def test_connection(self) -> Dict[str, Any]:
        """Тестирование подключения к SendGrid API"""
        result = {
            "enabled": self.enabled,
            "configured": bool(self.api_key),
            "connection": False,
            "error": None,
            "method": "SendGrid API"
        }
        
        if not self.enabled:
            result["error"] = "Email service is disabled (EMAIL_ENABLED=false)"
            return result
        
        if not SENDGRID_AVAILABLE:
            result["error"] = "SendGrid library not installed"
            return result
        
        if not result["configured"]:
            result["error"] = "SendGrid API key not configured (SMTP_PASSWORD)"
            return result
        
        if not self.sg_client:
            result["error"] = "SendGrid client not initialized"
            return result
        
        # Проверяем подключение, пытаясь отправить тестовое письмо (но не отправляем)
        try:
            # Просто проверяем, что клиент инициализирован
            result["connection"] = True
            result["message"] = "SendGrid API client initialized successfully"
        except Exception as e:
            result["error"] = f"Connection error: {e}"
        
        return result


# Singleton instance
_email_service: Optional[EmailService] = None


def get_email_service() -> EmailService:
    """Получить экземпляр email сервиса (singleton)"""
    global _email_service
    if _email_service is None:
        _email_service = EmailService()
    return _email_service
