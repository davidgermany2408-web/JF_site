"""
Сервис для работы с Redis кэшем
"""
import json
import redis
from typing import Optional, Any, List
import os
from dotenv import load_dotenv
from datetime import timedelta

load_dotenv()

# Настройки Redis
# Railway автоматически предоставляет REDIS_URL через переменные окружения
REDIS_URL = os.getenv("REDIS_URL")

# Если REDIS_URL не установлен, используем отдельные параметры
if not REDIS_URL:
    REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
    REDIS_PORT = int(os.getenv("REDIS_PORT", "6379"))
    REDIS_PASSWORD = os.getenv("REDIS_PASSWORD", None)
    REDIS_DB = int(os.getenv("REDIS_DB", "0"))
else:
    REDIS_HOST = None
    REDIS_PORT = None
    REDIS_PASSWORD = None
    REDIS_DB = None

# Глобальный клиент Redis
_redis_client: Optional[redis.Redis] = None


def get_redis_client() -> Optional[redis.Redis]:
    """
    Получить клиент Redis (singleton)
    """
    global _redis_client
    
    if _redis_client is None:
        try:
            if REDIS_URL:
                # Railway предоставляет REDIS_URL в формате: redis://default:password@host:port
                _redis_client = redis.from_url(
                    REDIS_URL,
                    decode_responses=True,
                    socket_connect_timeout=5,
                    socket_timeout=5,
                )
            elif REDIS_HOST:
                _redis_client = redis.Redis(
                    host=REDIS_HOST,
                    port=REDIS_PORT,
                    password=REDIS_PASSWORD,
                    db=REDIS_DB,
                    decode_responses=True,
                    socket_connect_timeout=5,
                    socket_timeout=5,
                )
            else:
                # Redis не настроен
                return None
            
            # Проверка подключения
            _redis_client.ping()
            print("✅ Redis подключен")
        except (redis.ConnectionError, redis.TimeoutError, Exception) as e:
            print(f"⚠️ Redis недоступен: {e}")
            print("   Кэширование отключено, используется прямое обращение к БД")
            _redis_client = None
    
    return _redis_client


class CacheService:
    """Сервис для работы с кэшем"""
    
    def __init__(self):
        self.client = get_redis_client()
        self.enabled = self.client is not None
    
    # ==================== Базовые операции ====================
    
    def get(self, key: str) -> Optional[Any]:
        """Получить значение из кэша"""
        if not self.enabled:
            return None
        
        try:
            value = self.client.get(key)
            if value is None:
                return None
            # Пытаемся распарсить JSON
            try:
                return json.loads(value)
            except (json.JSONDecodeError, TypeError):
                return value
        except Exception as e:
            print(f"⚠️ Ошибка чтения из кэша: {e}")
            return None
    
    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> bool:
        """Сохранить значение в кэш"""
        if not self.enabled:
            return False
        
        try:
            # Сериализуем в JSON если это dict/list
            if isinstance(value, (dict, list)):
                value = json.dumps(value)
            
            if ttl:
                self.client.setex(key, ttl, value)
            else:
                self.client.set(key, value)
            return True
        except Exception as e:
            print(f"⚠️ Ошибка записи в кэш: {e}")
            return False
    
    def delete(self, key: str) -> bool:
        """Удалить ключ из кэша"""
        if not self.enabled:
            return False
        
        try:
            self.client.delete(key)
            return True
        except Exception as e:
            print(f"⚠️ Ошибка удаления из кэша: {e}")
            return False
    
    def delete_pattern(self, pattern: str) -> int:
        """Удалить все ключи по паттерну"""
        if not self.enabled:
            return 0
        
        try:
            keys = self.client.keys(pattern)
            if keys:
                return self.client.delete(*keys)
            return 0
        except Exception as e:
            print(f"⚠️ Ошибка удаления по паттерну: {e}")
            return 0
    
    def exists(self, key: str) -> bool:
        """Проверить существование ключа"""
        if not self.enabled:
            return False
        
        try:
            return self.client.exists(key) > 0
        except Exception as e:
            print(f"⚠️ Ошибка проверки ключа: {e}")
            return False
    
    # ==================== Специфичные методы для приложения ====================
    
    def get_projects(self, limit: int = 100, offset: int = 0) -> Optional[List[dict]]:
        """Получить список проектов из кэша"""
        key = f"projects:list:{limit}:{offset}"
        return self.get(key)
    
    def set_projects(self, projects: List[dict], limit: int = 100, offset: int = 0, ttl: int = 300):
        """Сохранить список проектов в кэш (TTL 5 минут)"""
        key = f"projects:list:{limit}:{offset}"
        return self.set(key, projects, ttl=ttl)
    
    def invalidate_projects(self):
        """Инвалидировать кэш проектов"""
        return self.delete_pattern("projects:*")
    
    def get_project(self, project_id: str) -> Optional[dict]:
        """Получить проект из кэша"""
        key = f"project:{project_id}"
        return self.get(key)
    
    def set_project(self, project: dict, ttl: int = 600):
        """Сохранить проект в кэш (TTL 10 минут)"""
        key = f"project:{project['id']}"
        return self.set(key, project, ttl=ttl)
    
    def invalidate_project(self, project_id: str):
        """Инвалидировать кэш проекта"""
        self.delete(f"project:{project_id}")
        self.invalidate_projects()  # Также инвалидируем списки
    
    def get_user(self, user_id: str) -> Optional[dict]:
        """Получить пользователя из кэша"""
        key = f"user:{user_id}"
        return self.get(key)
    
    def set_user(self, user: dict, ttl: int = 1800):
        """Сохранить пользователя в кэш (TTL 30 минут)"""
        key = f"user:{user['id']}"
        return self.set(key, user, ttl=ttl)
    
    def invalidate_user(self, user_id: str):
        """Инвалидировать кэш пользователя"""
        self.delete(f"user:{user_id}")
    
    def get_comments(self, project_id: str) -> Optional[List[dict]]:
        """Получить комментарии проекта из кэша"""
        key = f"comments:project:{project_id}"
        return self.get(key)
    
    def set_comments(self, project_id: str, comments: List[dict], ttl: int = 300):
        """Сохранить комментарии в кэш (TTL 5 минут)"""
        key = f"comments:project:{project_id}"
        return self.set(key, comments, ttl=ttl)
    
    def invalidate_comments(self, project_id: str):
        """Инвалидировать кэш комментариев проекта"""
        self.delete(f"comments:project:{project_id}")
    
    def get_stats(self) -> Optional[dict]:
        """Получить статистику из кэша"""
        key = "stats:global"
        return self.get(key)
    
    def set_stats(self, stats: dict, ttl: int = 600):
        """Сохранить статистику в кэш (TTL 10 минут)"""
        key = "stats:global"
        return self.set(key, stats, ttl=ttl)
    
    def invalidate_stats(self):
        """Инвалидировать кэш статистики"""
        self.delete("stats:global")
    
    # ==================== Сессии ====================
    
    def get_session(self, token: str) -> Optional[dict]:
        """Получить сессию из кэша"""
        key = f"session:{token}"
        return self.get(key)
    
    def set_session(self, token: str, user_id: str, ttl: int = 2592000):
        """Сохранить сессию в кэш (TTL 30 дней)"""
        key = f"session:{token}"
        value = {"user_id": user_id, "token": token}
        return self.set(key, value, ttl=ttl)
    
    def delete_session(self, token: str):
        """Удалить сессию из кэша"""
        key = f"session:{token}"
        return self.delete(key)
    
    # ==================== Счетчики (лайки, просмотры) ====================
    
    def increment_likes(self, project_id: str) -> int:
        """Увеличить счетчик лайков"""
        if not self.enabled:
            return 0
        key = f"project:{project_id}:likes"
        try:
            return self.client.incr(key)
        except Exception:
            return 0
    
    def get_likes_count(self, project_id: str) -> int:
        """Получить количество лайков из кэша"""
        if not self.enabled:
            return 0
        key = f"project:{project_id}:likes"
        try:
            value = self.client.get(key)
            return int(value) if value else 0
        except Exception:
            return 0
    
    def increment_views(self, project_id: str) -> int:
        """Увеличить счетчик просмотров"""
        if not self.enabled:
            return 0
        key = f"project:{project_id}:views"
        try:
            return self.client.incr(key)
        except Exception:
            return 0


# Глобальный экземпляр сервиса
cache_service = CacheService()


"""
import json
import redis
from typing import Optional, Any, List
import os
from dotenv import load_dotenv
from datetime import timedelta

load_dotenv()

# Настройки Redis
# Railway автоматически предоставляет REDIS_URL через переменные окружения
REDIS_URL = os.getenv("REDIS_URL")

# Если REDIS_URL не установлен, используем отдельные параметры
if not REDIS_URL:
    REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
    REDIS_PORT = int(os.getenv("REDIS_PORT", "6379"))
    REDIS_PASSWORD = os.getenv("REDIS_PASSWORD", None)
    REDIS_DB = int(os.getenv("REDIS_DB", "0"))
else:
    REDIS_HOST = None
    REDIS_PORT = None
    REDIS_PASSWORD = None
    REDIS_DB = None

# Глобальный клиент Redis
_redis_client: Optional[redis.Redis] = None


def get_redis_client() -> Optional[redis.Redis]:
    """
    Получить клиент Redis (singleton)
    """
    global _redis_client
    
    if _redis_client is None:
        try:
            if REDIS_URL:
                # Railway предоставляет REDIS_URL в формате: redis://default:password@host:port
                _redis_client = redis.from_url(
                    REDIS_URL,
                    decode_responses=True,
                    socket_connect_timeout=5,
                    socket_timeout=5,
                )
            elif REDIS_HOST:
                _redis_client = redis.Redis(
                    host=REDIS_HOST,
                    port=REDIS_PORT,
                    password=REDIS_PASSWORD,
                    db=REDIS_DB,
                    decode_responses=True,
                    socket_connect_timeout=5,
                    socket_timeout=5,
                )
            else:
                # Redis не настроен
                return None
            
            # Проверка подключения
            _redis_client.ping()
            print("✅ Redis подключен")
        except (redis.ConnectionError, redis.TimeoutError, Exception) as e:
            print(f"⚠️ Redis недоступен: {e}")
            print("   Кэширование отключено, используется прямое обращение к БД")
            _redis_client = None
    
    return _redis_client


class CacheService:
    """Сервис для работы с кэшем"""
    
    def __init__(self):
        self.client = get_redis_client()
        self.enabled = self.client is not None
    
    # ==================== Базовые операции ====================
    
    def get(self, key: str) -> Optional[Any]:
        """Получить значение из кэша"""
        if not self.enabled:
            return None
        
        try:
            value = self.client.get(key)
            if value is None:
                return None
            # Пытаемся распарсить JSON
            try:
                return json.loads(value)
            except (json.JSONDecodeError, TypeError):
                return value
        except Exception as e:
            print(f"⚠️ Ошибка чтения из кэша: {e}")
            return None
    
    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> bool:
        """Сохранить значение в кэш"""
        if not self.enabled:
            return False
        
        try:
            # Сериализуем в JSON если это dict/list
            if isinstance(value, (dict, list)):
                value = json.dumps(value)
            
            if ttl:
                self.client.setex(key, ttl, value)
            else:
                self.client.set(key, value)
            return True
        except Exception as e:
            print(f"⚠️ Ошибка записи в кэш: {e}")
            return False
    
    def delete(self, key: str) -> bool:
        """Удалить ключ из кэша"""
        if not self.enabled:
            return False
        
        try:
            self.client.delete(key)
            return True
        except Exception as e:
            print(f"⚠️ Ошибка удаления из кэша: {e}")
            return False
    
    def delete_pattern(self, pattern: str) -> int:
        """Удалить все ключи по паттерну"""
        if not self.enabled:
            return 0
        
        try:
            keys = self.client.keys(pattern)
            if keys:
                return self.client.delete(*keys)
            return 0
        except Exception as e:
            print(f"⚠️ Ошибка удаления по паттерну: {e}")
            return 0
    
    def exists(self, key: str) -> bool:
        """Проверить существование ключа"""
        if not self.enabled:
            return False
        
        try:
            return self.client.exists(key) > 0
        except Exception as e:
            print(f"⚠️ Ошибка проверки ключа: {e}")
            return False
    
    # ==================== Специфичные методы для приложения ====================
    
    def get_projects(self, limit: int = 100, offset: int = 0) -> Optional[List[dict]]:
        """Получить список проектов из кэша"""
        key = f"projects:list:{limit}:{offset}"
        return self.get(key)
    
    def set_projects(self, projects: List[dict], limit: int = 100, offset: int = 0, ttl: int = 300):
        """Сохранить список проектов в кэш (TTL 5 минут)"""
        key = f"projects:list:{limit}:{offset}"
        return self.set(key, projects, ttl=ttl)
    
    def invalidate_projects(self):
        """Инвалидировать кэш проектов"""
        return self.delete_pattern("projects:*")
    
    def get_project(self, project_id: str) -> Optional[dict]:
        """Получить проект из кэша"""
        key = f"project:{project_id}"
        return self.get(key)
    
    def set_project(self, project: dict, ttl: int = 600):
        """Сохранить проект в кэш (TTL 10 минут)"""
        key = f"project:{project['id']}"
        return self.set(key, project, ttl=ttl)
    
    def invalidate_project(self, project_id: str):
        """Инвалидировать кэш проекта"""
        self.delete(f"project:{project_id}")
        self.invalidate_projects()  # Также инвалидируем списки
    
    def get_user(self, user_id: str) -> Optional[dict]:
        """Получить пользователя из кэша"""
        key = f"user:{user_id}"
        return self.get(key)
    
    def set_user(self, user: dict, ttl: int = 1800):
        """Сохранить пользователя в кэш (TTL 30 минут)"""
        key = f"user:{user['id']}"
        return self.set(key, user, ttl=ttl)
    
    def invalidate_user(self, user_id: str):
        """Инвалидировать кэш пользователя"""
        self.delete(f"user:{user_id}")
    
    def get_comments(self, project_id: str) -> Optional[List[dict]]:
        """Получить комментарии проекта из кэша"""
        key = f"comments:project:{project_id}"
        return self.get(key)
    
    def set_comments(self, project_id: str, comments: List[dict], ttl: int = 300):
        """Сохранить комментарии в кэш (TTL 5 минут)"""
        key = f"comments:project:{project_id}"
        return self.set(key, comments, ttl=ttl)
    
    def invalidate_comments(self, project_id: str):
        """Инвалидировать кэш комментариев проекта"""
        self.delete(f"comments:project:{project_id}")
    
    def get_stats(self) -> Optional[dict]:
        """Получить статистику из кэша"""
        key = "stats:global"
        return self.get(key)
    
    def set_stats(self, stats: dict, ttl: int = 600):
        """Сохранить статистику в кэш (TTL 10 минут)"""
        key = "stats:global"
        return self.set(key, stats, ttl=ttl)
    
    def invalidate_stats(self):
        """Инвалидировать кэш статистики"""
        self.delete("stats:global")
    
    # ==================== Сессии ====================
    
    def get_session(self, token: str) -> Optional[dict]:
        """Получить сессию из кэша"""
        key = f"session:{token}"
        return self.get(key)
    
    def set_session(self, token: str, user_id: str, ttl: int = 2592000):
        """Сохранить сессию в кэш (TTL 30 дней)"""
        key = f"session:{token}"
        value = {"user_id": user_id, "token": token}
        return self.set(key, value, ttl=ttl)
    
    def delete_session(self, token: str):
        """Удалить сессию из кэша"""
        key = f"session:{token}"
        return self.delete(key)
    
    # ==================== Счетчики (лайки, просмотры) ====================
    
    def increment_likes(self, project_id: str) -> int:
        """Увеличить счетчик лайков"""
        if not self.enabled:
            return 0
        key = f"project:{project_id}:likes"
        try:
            return self.client.incr(key)
        except Exception:
            return 0
    
    def get_likes_count(self, project_id: str) -> int:
        """Получить количество лайков из кэша"""
        if not self.enabled:
            return 0
        key = f"project:{project_id}:likes"
        try:
            value = self.client.get(key)
            return int(value) if value else 0
        except Exception:
            return 0
    
    def increment_views(self, project_id: str) -> int:
        """Увеличить счетчик просмотров"""
        if not self.enabled:
            return 0
        key = f"project:{project_id}:views"
        try:
            return self.client.incr(key)
        except Exception:
            return 0


# Глобальный экземпляр сервиса
cache_service = CacheService()

