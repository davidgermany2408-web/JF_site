"""
Скрипт для создания бэкапов базы данных PostgreSQL
"""
import os
import subprocess
import datetime
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# Настройки
BACKUP_DIR = Path("backups")
BACKUP_DIR.mkdir(exist_ok=True)

# Количество дней для хранения бэкапов
RETENTION_DAYS = int(os.getenv("BACKUP_RETENTION_DAYS", "30"))


def get_database_url():
    """Получить URL БД из переменных окружения"""
    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        raise ValueError("DATABASE_URL не установлен")
    return database_url


def parse_database_url(url):
    """Парсинг DATABASE_URL для получения параметров подключения"""
    # Формат: postgresql://user:password@host:port/database
    if url.startswith("postgresql://"):
        url = url.replace("postgresql://", "")
    
    # Разделяем на части
    if "@" in url:
        auth_part, db_part = url.split("@", 1)
        if ":" in auth_part:
            user, password = auth_part.split(":", 1)
        else:
            user = auth_part
            password = ""
        
        if "/" in db_part:
            host_port, database = db_part.split("/", 1)
            if ":" in host_port:
                host, port = host_port.split(":", 1)
            else:
                host = host_port
                port = "5432"
        else:
            host = db_part
            port = "5432"
            database = ""
    else:
        raise ValueError("Неверный формат DATABASE_URL")
    
    return {
        "host": host,
        "port": port,
        "user": user,
        "password": password,
        "database": database
    }


def create_backup():
    """Создать бэкап базы данных"""
    try:
        database_url = get_database_url()
        
        # Пропускаем SQLite (не нужен pg_dump)
        if database_url.startswith("sqlite"):
            print("⚠️ SQLite не требует pg_dump, используйте копирование файла")
            return None
        
        db_params = parse_database_url(database_url)
        
        # Имя файла бэкапа
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_filename = f"jamikifund_backup_{timestamp}.sql"
        backup_path = BACKUP_DIR / backup_filename
        
        # Команда pg_dump
        # Устанавливаем переменные окружения для пароля
        env = os.environ.copy()
        env["PGPASSWORD"] = db_params["password"]
        
        cmd = [
            "pg_dump",
            "-h", db_params["host"],
            "-p", db_params["port"],
            "-U", db_params["user"],
            "-d", db_params["database"],
            "-F", "c",  # Custom format (сжатый)
            "-f", str(backup_path)
        ]
        
        print(f"📦 Создание бэкапа: {backup_filename}")
        result = subprocess.run(cmd, env=env, capture_output=True, text=True)
        
        if result.returncode == 0:
            file_size = backup_path.stat().st_size / (1024 * 1024)  # MB
            print(f"✅ Бэкап создан: {backup_filename} ({file_size:.2f} MB)")
            return backup_path
        else:
            print(f"❌ Ошибка создания бэкапа: {result.stderr}")
            return None
            
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        return None


def cleanup_old_backups():
    """Удалить старые бэкапы"""
    try:
        cutoff_date = datetime.datetime.now() - datetime.timedelta(days=RETENTION_DAYS)
        
        deleted_count = 0
        for backup_file in BACKUP_DIR.glob("jamikifund_backup_*.sql"):
            file_time = datetime.datetime.fromtimestamp(backup_file.stat().st_mtime)
            if file_time < cutoff_date:
                backup_file.unlink()
                deleted_count += 1
                print(f"🗑️ Удален старый бэкап: {backup_file.name}")
        
        if deleted_count > 0:
            print(f"✅ Удалено старых бэкапов: {deleted_count}")
        else:
            print("ℹ️ Старые бэкапы не найдены")
            
    except Exception as e:
        print(f"⚠️ Ошибка при очистке старых бэкапов: {e}")


def list_backups():
    """Список всех бэкапов"""
    backups = sorted(BACKUP_DIR.glob("jamikifund_backup_*.sql"), reverse=True)
    
    if not backups:
        print("ℹ️ Бэкапы не найдены")
        return
    
    print(f"\n📋 Найдено бэкапов: {len(backups)}\n")
    for backup in backups:
        file_size = backup.stat().st_size / (1024 * 1024)  # MB
        file_time = datetime.datetime.fromtimestamp(backup.stat().st_mtime)
        print(f"  {backup.name} - {file_size:.2f} MB - {file_time.strftime('%Y-%m-%d %H:%M:%S')}")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        command = sys.argv[1]
        
        if command == "create":
            create_backup()
            cleanup_old_backups()
        elif command == "list":
            list_backups()
        elif command == "cleanup":
            cleanup_old_backups()
        else:
            print("Использование: python backup_db.py [create|list|cleanup]")
    else:
        # По умолчанию создаем бэкап
        create_backup()
        cleanup_old_backups()

Скрипт для создания бэкапов базы данных PostgreSQL
"""
import os
import subprocess
import datetime
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# Настройки
BACKUP_DIR = Path("backups")
BACKUP_DIR.mkdir(exist_ok=True)

# Количество дней для хранения бэкапов
RETENTION_DAYS = int(os.getenv("BACKUP_RETENTION_DAYS", "30"))


def get_database_url():
    """Получить URL БД из переменных окружения"""
    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        raise ValueError("DATABASE_URL не установлен")
    return database_url


def parse_database_url(url):
    """Парсинг DATABASE_URL для получения параметров подключения"""
    # Формат: postgresql://user:password@host:port/database
    if url.startswith("postgresql://"):
        url = url.replace("postgresql://", "")
    
    # Разделяем на части
    if "@" in url:
        auth_part, db_part = url.split("@", 1)
        if ":" in auth_part:
            user, password = auth_part.split(":", 1)
        else:
            user = auth_part
            password = ""
        
        if "/" in db_part:
            host_port, database = db_part.split("/", 1)
            if ":" in host_port:
                host, port = host_port.split(":", 1)
            else:
                host = host_port
                port = "5432"
        else:
            host = db_part
            port = "5432"
            database = ""
    else:
        raise ValueError("Неверный формат DATABASE_URL")
    
    return {
        "host": host,
        "port": port,
        "user": user,
        "password": password,
        "database": database
    }


def create_backup():
    """Создать бэкап базы данных"""
    try:
        database_url = get_database_url()
        
        # Пропускаем SQLite (не нужен pg_dump)
        if database_url.startswith("sqlite"):
            print("⚠️ SQLite не требует pg_dump, используйте копирование файла")
            return None
        
        db_params = parse_database_url(database_url)
        
        # Имя файла бэкапа
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_filename = f"jamikifund_backup_{timestamp}.sql"
        backup_path = BACKUP_DIR / backup_filename
        
        # Команда pg_dump
        # Устанавливаем переменные окружения для пароля
        env = os.environ.copy()
        env["PGPASSWORD"] = db_params["password"]
        
        cmd = [
            "pg_dump",
            "-h", db_params["host"],
            "-p", db_params["port"],
            "-U", db_params["user"],
            "-d", db_params["database"],
            "-F", "c",  # Custom format (сжатый)
            "-f", str(backup_path)
        ]
        
        print(f"📦 Создание бэкапа: {backup_filename}")
        result = subprocess.run(cmd, env=env, capture_output=True, text=True)
        
        if result.returncode == 0:
            file_size = backup_path.stat().st_size / (1024 * 1024)  # MB
            print(f"✅ Бэкап создан: {backup_filename} ({file_size:.2f} MB)")
            return backup_path
        else:
            print(f"❌ Ошибка создания бэкапа: {result.stderr}")
            return None
            
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        return None


def cleanup_old_backups():
    """Удалить старые бэкапы"""
    try:
        cutoff_date = datetime.datetime.now() - datetime.timedelta(days=RETENTION_DAYS)
        
        deleted_count = 0
        for backup_file in BACKUP_DIR.glob("jamikifund_backup_*.sql"):
            file_time = datetime.datetime.fromtimestamp(backup_file.stat().st_mtime)
            if file_time < cutoff_date:
                backup_file.unlink()
                deleted_count += 1
                print(f"🗑️ Удален старый бэкап: {backup_file.name}")
        
        if deleted_count > 0:
            print(f"✅ Удалено старых бэкапов: {deleted_count}")
        else:
            print("ℹ️ Старые бэкапы не найдены")
            
    except Exception as e:
        print(f"⚠️ Ошибка при очистке старых бэкапов: {e}")


def list_backups():
    """Список всех бэкапов"""
    backups = sorted(BACKUP_DIR.glob("jamikifund_backup_*.sql"), reverse=True)
    
    if not backups:
        print("ℹ️ Бэкапы не найдены")
        return
    
    print(f"\n📋 Найдено бэкапов: {len(backups)}\n")
    for backup in backups:
        file_size = backup.stat().st_size / (1024 * 1024)  # MB
        file_time = datetime.datetime.fromtimestamp(backup.stat().st_mtime)
        print(f"  {backup.name} - {file_size:.2f} MB - {file_time.strftime('%Y-%m-%d %H:%M:%S')}")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        command = sys.argv[1]
        
        if command == "create":
            create_backup()
            cleanup_old_backups()
        elif command == "list":
            list_backups()
        elif command == "cleanup":
            cleanup_old_backups()
        else:
            print("Использование: python backup_db.py [create|list|cleanup]")
    else:
        # По умолчанию создаем бэкап
        create_backup()
        cleanup_old_backups()

