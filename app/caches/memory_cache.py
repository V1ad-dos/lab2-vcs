"""Кэш в оперативной памяти процесса."""

from typing import Any, Optional

from app.caches.icache import ICache
from app.logger_config import logger


class MemoryCache(ICache):
    """Простейший кэш на основе словаря."""

    def __init__(self) -> None:
        """Создаёт пустое хранилище."""
        self.items: dict[str, Any] = {}

    def get(self, key: str) -> Optional[Any]:
        """Возвращает значение по ключу или None."""
        return self.items.get(key)

    def set(self, key: str, value: Any) -> None:
        """Сохраняет значение по ключу."""
        logger.debug("{}: set {!r}", type(self).__name__, key)
        self.items[key] = value

    def remove(self, key: str) -> None:
        """Удаляет ключ, если он есть."""
        self.items.pop(key, None)
