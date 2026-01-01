"""
Утилиты для обработки данных
"""
import re
from html import escape
from bleach import clean, allowlist
from typing import Optional


def sanitize_html(text: str, max_length: Optional[int] = None) -> str:
    """
    Очистка HTML контента от потенциально опасных тегов и атрибутов
    
    Args:
        text: Текст для очистки
        max_length: Максимальная длина текста (обрезает если превышена)
    
    Returns:
        Очищенный HTML текст
    """
    if not text:
        return ""
    
    # Ограничение длины
    if max_length and len(text) > max_length:
        text = text[:max_length]
    
    # Разрешенные теги и атрибуты
    allowed_tags = [
        'p', 'br', 'strong', 'em', 'u', 's', 'h1', 'h2', 'h3',
        'ul', 'ol', 'li', 'a', 'blockquote', 'code', 'pre'
    ]
    
    allowed_attributes = {
        'a': ['href', 'title'],
        'code': ['class'],
        'pre': ['class']
    }
    
    # Очистка HTML
    cleaned = clean(
        text,
        tags=allowed_tags,
        attributes=allowed_attributes,
        strip=True
    )
    
    return cleaned


def sanitize_text(text: str, max_length: Optional[int] = None) -> str:
    """
    Очистка обычного текста (без HTML)
    
    Args:
        text: Текст для очистки
        max_length: Максимальная длина текста
    
    Returns:
        Очищенный текст
    """
    if not text:
        return ""
    
    # Экранирование HTML символов
    text = escape(text)
    
    # Удаление потенциально опасных символов
    text = re.sub(r'[^\w\s\-.,!?;:()\[\]{}@#$%&*+=/\\|`~<>]', '', text)
    
    # Ограничение длины
    if max_length and len(text) > max_length:
        text = text[:max_length]
    
    return text.strip()


def validate_file_type(filename: str, allowed_types: list) -> bool:
    """
    Проверка типа файла по расширению
    
    Args:
        filename: Имя файла
        allowed_types: Список разрешенных расширений (без точки)
    
    Returns:
        True если тип разрешен
    """
    if not filename:
        return False
    
    ext = filename.rsplit('.', 1)[-1].lower() if '.' in filename else ''
    return ext in [t.lower() for t in allowed_types]


def sanitize_filename(filename: str) -> str:
    """
    Очистка имени файла от потенциально опасных символов
    
    Args:
        filename: Исходное имя файла
    
    Returns:
        Очищенное имя файла
    """
    if not filename:
        return "file"
    
    # Удаляем путь (оставляем только имя файла)
    filename = filename.split('/')[-1].split('\\')[-1]
    
    # Удаляем опасные символы
    filename = re.sub(r'[^a-zA-Z0-9._-]', '_', filename)
    
    # Ограничение длины
    if len(filename) > 255:
        name, ext = filename.rsplit('.', 1) if '.' in filename else (filename, '')
        filename = name[:250] + ('.' + ext if ext else '')
    
    return filename or "file"

Утилиты для обработки данных
"""
import re
from html import escape
from bleach import clean, allowlist
from typing import Optional


def sanitize_html(text: str, max_length: Optional[int] = None) -> str:
    """
    Очистка HTML контента от потенциально опасных тегов и атрибутов
    
    Args:
        text: Текст для очистки
        max_length: Максимальная длина текста (обрезает если превышена)
    
    Returns:
        Очищенный HTML текст
    """
    if not text:
        return ""
    
    # Ограничение длины
    if max_length and len(text) > max_length:
        text = text[:max_length]
    
    # Разрешенные теги и атрибуты
    allowed_tags = [
        'p', 'br', 'strong', 'em', 'u', 's', 'h1', 'h2', 'h3',
        'ul', 'ol', 'li', 'a', 'blockquote', 'code', 'pre'
    ]
    
    allowed_attributes = {
        'a': ['href', 'title'],
        'code': ['class'],
        'pre': ['class']
    }
    
    # Очистка HTML
    cleaned = clean(
        text,
        tags=allowed_tags,
        attributes=allowed_attributes,
        strip=True
    )
    
    return cleaned


def sanitize_text(text: str, max_length: Optional[int] = None) -> str:
    """
    Очистка обычного текста (без HTML)
    
    Args:
        text: Текст для очистки
        max_length: Максимальная длина текста
    
    Returns:
        Очищенный текст
    """
    if not text:
        return ""
    
    # Экранирование HTML символов
    text = escape(text)
    
    # Удаление потенциально опасных символов
    text = re.sub(r'[^\w\s\-.,!?;:()\[\]{}@#$%&*+=/\\|`~<>]', '', text)
    
    # Ограничение длины
    if max_length and len(text) > max_length:
        text = text[:max_length]
    
    return text.strip()


def validate_file_type(filename: str, allowed_types: list) -> bool:
    """
    Проверка типа файла по расширению
    
    Args:
        filename: Имя файла
        allowed_types: Список разрешенных расширений (без точки)
    
    Returns:
        True если тип разрешен
    """
    if not filename:
        return False
    
    ext = filename.rsplit('.', 1)[-1].lower() if '.' in filename else ''
    return ext in [t.lower() for t in allowed_types]


def sanitize_filename(filename: str) -> str:
    """
    Очистка имени файла от потенциально опасных символов
    
    Args:
        filename: Исходное имя файла
    
    Returns:
        Очищенное имя файла
    """
    if not filename:
        return "file"
    
    # Удаляем путь (оставляем только имя файла)
    filename = filename.split('/')[-1].split('\\')[-1]
    
    # Удаляем опасные символы
    filename = re.sub(r'[^a-zA-Z0-9._-]', '_', filename)
    
    # Ограничение длины
    if len(filename) > 255:
        name, ext = filename.rsplit('.', 1) if '.' in filename else (filename, '')
        filename = name[:250] + ('.' + ext if ext else '')
    
    return filename or "file"

