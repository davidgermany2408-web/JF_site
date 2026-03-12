"""Сервис для отправки email с поддержкой HTML шаблонов"""
import smtplib
import logging
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional, Dict, Any
import os
from pathlib import Path
from jinja2 import Environment, FileSystemLoader, select_autoescape

from config import (
    EMAIL_ENABLED, SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASSWORD,
    FROM_EMAIL, FROM_NAME, FRONTEND_URL
)

logger = logging.getLogger(__name__)


class EmailService:
    """Сервис для отправки email с использованием Jinja2 шаблонов"""
    
    def __init__(self):
        self.enabled = EMAIL_ENABLED
        self.smtp_host = SMTP_HOST
        self.smtp_port = SMTP_PORT
        self.smtp_user = SMTP_USER
        self.smtp_password = SMTP_PASSWORD
        self.from_email = FROM_EMAIL
        self.from_name = FROM_NAME
        self.frontend_url = FRONTEND_URL
        
        # Настройка Jinja2 для шаблонов
        templates_dir = Path(__file__).parent / "templates" / "emails"
        self.jinja_env = Environment(
            loader=FileSystemLoader(str(templates_dir)),
            autoescape=select_autoescape(['html', 'xml'])
        )
        
        # Проверка конфигурации
        if self.enabled:
            if not self.smtp_user or not self.smtp_password:
                logger.warning("EMAIL_ENABLED=true, but SMTP_USER or SMTP_PASSWORD not set!")
            else:
                logger.info(f"Email service initialized: {self.smtp_host}:{self.smtp_port}")
    
    def _send_email(
        self,
        to_email: str,
        subject: str,
        text_content: str,
        html_content: Optional[str] = None
    ) -> bool:
        """Внутренний метод для отправки email"""
        if not self.enabled:
            logger.warning(f"Email sending is disabled. Would send to {to_email}: {subject}")
            return False
        
        if not self.smtp_user or not self.smtp_password:
            logger.warning(f"SMTP credentials not configured. Would send to {to_email}: {subject}")
            return False
        
        try:
            msg = MIMEMultipart('alternative')
            msg['Subject'] = subject
            msg['From'] = f"{self.from_name} <{self.from_email}>"
            msg['To'] = to_email
            
            # Текстовая версия
            part1 = MIMEText(text_content, 'plain', 'utf-8')
            msg.attach(part1)
            
            # HTML версия (если есть)
            if html_content:
                part2 = MIMEText(html_content, 'html', 'utf-8')
                msg.attach(part2)
            
            # Отправка через SMTP
            # Используем SMTP_SSL для порта 465 или SMTP с STARTTLS для порта 587
            if self.smtp_port == 465:
                # Порт 465 требует SSL с самого начала
                import ssl
                context = ssl.create_default_context()
                with smtplib.SMTP_SSL(self.smtp_host, self.smtp_port, timeout=30, context=context) as server:
                    server.login(self.smtp_user, self.smtp_password)
                    server.send_message(msg)
            else:
                # Порт 587 использует STARTTLS
                with smtplib.SMTP(self.smtp_host, self.smtp_port, timeout=30) as server:
                    server.starttls()
                    server.login(self.smtp_user, self.smtp_password)
                    server.send_message(msg)
            
            logger.info(f"Email sent successfully to {to_email}: {subject}")
            return True
            
        except smtplib.SMTPAuthenticationError as e:
            logger.error(f"SMTP authentication failed for {to_email}: {e}", exc_info=True)
            return False
        except smtplib.SMTPException as e:
            logger.error(f"SMTP error sending email to {to_email}: {e}", exc_info=True)
            return False
        except Exception as e:
            logger.error(f"Failed to send email to {to_email}: {e}", exc_info=True)
            return False
    
    def _render_template(self, template_name: str, context: Dict[str, Any]) -> tuple:
        """Рендерит HTML и текстовый шаблон"""
        try:
            # HTML шаблон
            html_template = self.jinja_env.get_template(f"{template_name}.html")
            html_content = html_template.render(**context)
            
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
        project_goal: float,
        currency_code: str = "USD"
    ) -> bool:
        """Отправить уведомление об одобрении проекта"""
        project_url = f"{self.frontend_url}/projects/{project_id}"
        
        context = {
            "user_name": user_name,
            "project_title": project_title,
            "project_url": project_url,
            "project_goal": project_goal,
            "currency_code": currency_code
        }
        
        try:
            text_content, html_content = self._render_template("project_approved", context)
            return self._send_email(
                to_email=to_email,
                subject=f"Ваш проект '{project_title}' одобрен!",
                text_content=text_content,
                html_content=html_content
            )
        except Exception as e:
            logger.error(f"Failed to send project approved email to {to_email}: {e}")
            return False
    
    def test_connection(self) -> Dict[str, Any]:
        """Тестирование подключения к SMTP серверу"""
        result = {
            "enabled": self.enabled,
            "configured": bool(self.smtp_user and self.smtp_password),
            "connection": False,
            "error": None
        }
        
        if not self.enabled:
            result["error"] = "Email service is disabled (EMAIL_ENABLED=false)"
            return result
        
        if not result["configured"]:
            result["error"] = "SMTP credentials not configured"
            return result
        
        try:
            # Используем SMTP_SSL для порта 465 или SMTP с STARTTLS для порта 587
            if self.smtp_port == 465:
                import ssl
                context = ssl.create_default_context()
                with smtplib.SMTP_SSL(self.smtp_host, self.smtp_port, timeout=30, context=context) as server:
                    server.login(self.smtp_user, self.smtp_password)
                    result["connection"] = True
                    result["message"] = "SMTP connection successful"
            else:
                with smtplib.SMTP(self.smtp_host, self.smtp_port, timeout=30) as server:
                    server.starttls()
                    server.login(self.smtp_user, self.smtp_password)
                    result["connection"] = True
                    result["message"] = "SMTP connection successful"
        except smtplib.SMTPAuthenticationError as e:
            result["error"] = f"SMTP authentication failed: {e}"
        except smtplib.SMTPException as e:
            result["error"] = f"SMTP error: {e}"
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
