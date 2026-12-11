"""Кэш со временем жизни значений (TTL)."""

import time
from typing import Any, Optional

from app.caches.icache import ICache
from app.logger_config import logger


class TTLCache(ICache):
    """Хранит значения с TTL; просроченные ключи возвращают None."""

    def __init__(self, default_ttl: float = 60.0) -> None:
        """Задаёт время жизни значений в секундах.

        Raises:
            ValueError: если default_ttl не положительное.
        """
        if default_ttl <= 0:
            logger.error("Недопустимый TTL: {}", default_ttl)
            raise ValueError("default_ttl must be positive")
        self.default_ttl = default_ttl
        self._items: dict[str, tuple[Any, float]] = {}

    def get(self, key: str) -> Optional[Any]:
        """Возвращает значение, если срок его жизни не истёк."""
        entry = self._items.get(key)
        if entry is None:
            return None
        value, expires_at = entry
        if time.monotonic() >= expires_at:
            logger.debug("TTLCache: ключ {!r} просрочен и удалён", key)
            self._items.pop(key, None)
            return None
        return value

    def set(self, key: str, value: Any) -> None:
        """Сохраняет значение со сроком жизни default_ttl."""
        self._items[key] = (value, time.monotonic() + self.default_ttl)

    def remove(self, key: str) -> None:
        """Удаляет ключ, если он есть."""
        self._items.pop(key, None)
