"""Сервис для работы с Redis кэшем"""
import logging
from typing import Optional
from redis import asyncio as aioredis
from config import REDIS_URL

logger = logging.getLogger(__name__)


class CacheService:
    """Сервис для работы с Redis кэшем"""
    
    _instance = None
    _redis_client: Optional[aioredis.Redis] = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(CacheService, cls).__new__(cls)
        return cls._instance
    
    async def connect(self):
        """Подключение к Redis"""
        try:
            if self._redis_client is None:
                # Проверяем что REDIS_URL не пустой
                if not REDIS_URL or REDIS_URL == "redis://localhost:6379/0":
                    logger.warning("Redis URL not configured, caching disabled")
                    self._redis_client = None
                    return
                
                self._redis_client = await aioredis.from_url(
                    REDIS_URL,
                    encoding="utf-8",
                    decode_responses=True,
                    socket_connect_timeout=5,
                    socket_timeout=5,
                    retry_on_timeout=True,
                    health_check_interval=30
                )
                await self._redis_client.ping()
                logger.info("Redis connected successfully")
        except Exception as e:
            logger.warning(f"Failed to connect to Redis: {e}. Caching disabled.")
            self._redis_client = None
    
    async def disconnect(self):
        """Отключение от Redis"""
        if self._redis_client:
            await self._redis_client.close()
            self._redis_client = None
    
    async def ping(self) -> bool:
        """Проверка подключения"""
        try:
            if self._redis_client:
                await self._redis_client.ping()
                return True
            return False
        except Exception as e:
            logger.error(f"Redis ping failed: {e}")
            return False
    
    async def get(self, key: str) -> Optional[str]:
        """Получить значение по ключу"""
        try:
            if self._redis_client:
                return await self._redis_client.get(key)
        except Exception as e:
            logger.error(f"Redis get failed: {e}")
        return None
    
    async def set(self, key: str, value: str, ttl: int = 300):
        """Установить значение с TTL (в секундах)"""
        try:
            if self._redis_client:
                await self._redis_client.setex(key, ttl, value)
        except Exception as e:
            logger.error(f"Redis set failed: {e}")
    
    async def delete(self, key: str):
        """Удалить ключ"""
        try:
            if self._redis_client:
                await self._redis_client.delete(key)
        except Exception as e:
            logger.error(f"Redis delete failed: {e}")
    
    async def delete_pattern(self, pattern: str):
        """Удалить все ключи по паттерну"""
        try:
            if self._redis_client:
                keys = await self._redis_client.keys(pattern)
                if keys:
                    await self._redis_client.delete(*keys)
        except Exception as e:
            logger.error(f"Redis delete_pattern failed: {e}")


# Глобальный экземпляр
_cache_service = CacheService()


async def get_cache_service() -> CacheService:
    """Получить экземпляр CacheService"""
    await _cache_service.connect()
    return _cache_service
