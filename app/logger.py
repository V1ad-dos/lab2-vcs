"""Декоратор LoggingCache: журналирует операции кэша, не меняя CacheManager."""

from typing import Any, Optional

from app.caches.icache import ICache
from app.logger_config import logger


class LoggingCache(ICache):
    """Обёртка над ICache: логирует get/set/remove и делегирует вложенному кэшу.

    Значения в журнал не пишутся (могут содержать персональные данные),
    логируются только ключи и факт попадания/промаха.
    """

    def __init__(self, cache: ICache, name: Optional[str] = None) -> None:
        """Сохраняет вложенный кэш и имя для журнала."""
        self._cache = cache
        self._name = name or type(cache).__name__

    def get(self, key: str) -> Optional[Any]:
        """Читает значение из вложенного кэша и логирует hit/miss."""
        value = self._cache.get(key)
        logger.info("{}.get({!r}) -> {}", self._name, key, "hit" if value is not None else "miss")
        return value

    def set(self, key: str, value: Any) -> None:
        """Записывает значение во вложенный кэш."""
        logger.info("{}.set({!r})", self._name, key)
        logger.debug("{}: тип значения {}", self._name, type(value).__name__)
        self._cache.set(key, value)

    def remove(self, key: str) -> None:
        """Удаляет ключ из вложенного кэша."""
        logger.info("{}.remove({!r})", self._name, key)
        self._cache.remove(key)
