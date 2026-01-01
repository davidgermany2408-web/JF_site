"""
Сервис для работы с Redis кэшем
"""
import json
import logging
from typing import Optional, Any
from redis import asyncio as aioredis
from config import REDIS_URL

logger = logging.getLogger(__name__)


class CacheService:
    """Сервис для работы с Redis кэшем"""
    
    def __init__(self):
        self.redis_client: Optional[aioredis.Redis] = None
    
    async def connect(self):
        """Подключение к Redis"""
        try:
            self.redis_client = await aioredis.from_url(
                REDIS_URL,
                encoding="utf-8",
                decode_responses=True
            )
            # Проверяем подключение
            await self.redis_client.ping()
            logger.info("Redis connected successfully")
        except Exception as e:
            logger.error(f"Failed to connect to Redis: {e}")
            self.redis_client = None
    
    async def disconnect(self):
        """Отключение от Redis"""
        if self.redis_client:
            await self.redis_client.close()
            self.redis_client = None
            logger.info("Redis disconnected")
    
    async def ping(self) -> bool:
        """Проверка подключения к Redis"""
        try:
            if self.redis_client:
                await self.redis_client.ping()
                return True
            return False
        except Exception:
            return False
    
    async def get(self, key: str) -> Optional[Any]:
        """Получить значение из кэша"""
        if not self.redis_client:
            return None
        try:
            value = await self.redis_client.get(key)
            if value:
                return json.loads(value)
            return None
        except Exception as e:
            logger.error(f"Error getting from cache: {e}")
            return None
    
    async def set(self, key: str, value: Any, ttl: int = 3600):
        """Установить значение в кэш с TTL (по умолчанию 1 час)"""
        if not self.redis_client:
            return False
        try:
            serialized = json.dumps(value, default=str)
            await self.redis_client.setex(key, ttl, serialized)
            return True
        except Exception as e:
            logger.error(f"Error setting cache: {e}")
            return False
    
    async def delete(self, key: str) -> bool:
        """Удалить значение из кэша"""
        if not self.redis_client:
            return False
        try:
            await self.redis_client.delete(key)
            return True
        except Exception as e:
            logger.error(f"Error deleting from cache: {e}")
            return False
    
    async def delete_pattern(self, pattern: str) -> int:
        """Удалить все ключи по паттерну"""
        if not self.redis_client:
            return 0
        try:
            keys = []
            async for key in self.redis_client.scan_iter(match=pattern):
                keys.append(key)
            if keys:
                return await self.redis_client.delete(*keys)
            return 0
        except Exception as e:
            logger.error(f"Error deleting pattern from cache: {e}")
            return 0
    
    async def exists(self, key: str) -> bool:
        """Проверить существование ключа"""
        if not self.redis_client:
            return False
        try:
            return await self.redis_client.exists(key) > 0
        except Exception:
            return False
    
    async def clear_all(self):
        """Очистить весь кэш (использовать с осторожностью!)"""
        if not self.redis_client:
            return False
        try:
            await self.redis_client.flushdb()
            return True
        except Exception as e:
            logger.error(f"Error clearing cache: {e}")
            return False


# Глобальный экземпляр сервиса кэширования
_cache_service: Optional[CacheService] = None


async def get_cache_service() -> CacheService:
    """Получить экземпляр сервиса кэширования (singleton)"""
    global _cache_service
    if _cache_service is None:
        _cache_service = CacheService()
        await _cache_service.connect()
    return _cache_service


async def close_cache_service():
    """Закрыть соединение с Redis"""
    global _cache_service
    if _cache_service:
        await _cache_service.disconnect()
        _cache_service = None
