"""
Настройка логирования для production
"""
import logging
import logging.handlers
from pathlib import Path
import os


def setup_logging(config=None):
    """
    Настройка структурированного логирования с ротацией файлов
    """
    # Создаем директорию для логов
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)
    
    # Получаем настройки из конфига или переменных окружения
    if config:
        log_level = getattr(config, 'LOG_LEVEL', 'INFO')
        log_file = getattr(config, 'LOG_FILE', 'logs/app.log')
        max_bytes = getattr(config, 'LOG_MAX_BYTES', 10485760)  # 10MB
        backup_count = getattr(config, 'LOG_BACKUP_COUNT', 5)
    else:
        log_level = os.getenv("LOG_LEVEL", "INFO")
        log_file = os.getenv("LOG_FILE", "logs/app.log")
        max_bytes = int(os.getenv("LOG_MAX_BYTES", "10485760"))
        backup_count = int(os.getenv("LOG_BACKUP_COUNT", "5"))
    
    # Формат логов
    log_format = '%(asctime)s - %(name)s - %(levelname)s - [%(filename)s:%(lineno)d] - %(message)s'
    date_format = '%Y-%m-%d %H:%M:%S'
    
    # Настройка handlers
    handlers = []
    
    # Консольный handler (всегда)
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(logging.Formatter(log_format, date_format))
    handlers.append(console_handler)
    
    # Файловый handler с ротацией
    try:
        file_handler = logging.handlers.RotatingFileHandler(
            log_file,
            maxBytes=max_bytes,
            backupCount=backup_count,
            encoding='utf-8'
        )
        file_handler.setLevel(getattr(logging, log_level.upper(), logging.INFO))
        file_handler.setFormatter(logging.Formatter(log_format, date_format))
        handlers.append(file_handler)
    except Exception as e:
        print(f"⚠️ Failed to setup file logging: {e}")
    
    # Настройка root logger
    logging.basicConfig(
        level=getattr(logging, log_level.upper(), logging.INFO),
        format=log_format,
        datefmt=date_format,
        handlers=handlers,
        force=True  # Перезаписываем существующую конфигурацию
    )
    
    # Настройка логгеров для сторонних библиотек
    logging.getLogger("uvicorn").setLevel(logging.WARNING)
    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
    logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)
    
    logger = logging.getLogger(__name__)
    logger.info(f"✅ Logging configured: level={log_level}, file={log_file}")
    
    return logger

Настройка логирования для production
"""
import logging
import logging.handlers
from pathlib import Path
import os


def setup_logging(config=None):
    """
    Настройка структурированного логирования с ротацией файлов
    """
    # Создаем директорию для логов
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)
    
    # Получаем настройки из конфига или переменных окружения
    if config:
        log_level = getattr(config, 'LOG_LEVEL', 'INFO')
        log_file = getattr(config, 'LOG_FILE', 'logs/app.log')
        max_bytes = getattr(config, 'LOG_MAX_BYTES', 10485760)  # 10MB
        backup_count = getattr(config, 'LOG_BACKUP_COUNT', 5)
    else:
        log_level = os.getenv("LOG_LEVEL", "INFO")
        log_file = os.getenv("LOG_FILE", "logs/app.log")
        max_bytes = int(os.getenv("LOG_MAX_BYTES", "10485760"))
        backup_count = int(os.getenv("LOG_BACKUP_COUNT", "5"))
    
    # Формат логов
    log_format = '%(asctime)s - %(name)s - %(levelname)s - [%(filename)s:%(lineno)d] - %(message)s'
    date_format = '%Y-%m-%d %H:%M:%S'
    
    # Настройка handlers
    handlers = []
    
    # Консольный handler (всегда)
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(logging.Formatter(log_format, date_format))
    handlers.append(console_handler)
    
    # Файловый handler с ротацией
    try:
        file_handler = logging.handlers.RotatingFileHandler(
            log_file,
            maxBytes=max_bytes,
            backupCount=backup_count,
            encoding='utf-8'
        )
        file_handler.setLevel(getattr(logging, log_level.upper(), logging.INFO))
        file_handler.setFormatter(logging.Formatter(log_format, date_format))
        handlers.append(file_handler)
    except Exception as e:
        print(f"⚠️ Failed to setup file logging: {e}")
    
    # Настройка root logger
    logging.basicConfig(
        level=getattr(logging, log_level.upper(), logging.INFO),
        format=log_format,
        datefmt=date_format,
        handlers=handlers,
        force=True  # Перезаписываем существующую конфигурацию
    )
    
    # Настройка логгеров для сторонних библиотек
    logging.getLogger("uvicorn").setLevel(logging.WARNING)
    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
    logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)
    
    logger = logging.getLogger(__name__)
    logger.info(f"✅ Logging configured: level={log_level}, file={log_file}")
    
    return logger

