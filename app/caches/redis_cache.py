"""Имитация Redis на основе MemoryCache (без дублирования логики хранения)."""

from typing import Any, Optional

from app.caches.memory_cache import MemoryCache
from app.logger_config import logger


class RedisCache(MemoryCache):
    """Имитация Redis: хранение как у MemoryCache плюс журнал команд."""

    def __init__(self, host: str) -> None:
        """Запоминает адрес «сервера» Redis."""
        super().__init__()
        self.host = host

    def get(self, key: str) -> Optional[Any]:
        """Выполняет команду GET."""
        logger.debug("[Redis {}] GET {}", self.host, key)
        return super().get(key)

    def set(self, key: str, value: Any) -> None:
        """Выполняет команду SET."""
        logger.debug("[Redis {}] SET {}", self.host, key)
        super().set(key, value)

    def remove(self, key: str) -> None:
        """Выполняет команду DEL."""
        logger.debug("[Redis {}] DEL {}", self.host, key)
        super().remove(key)
