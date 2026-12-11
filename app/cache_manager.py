"""Менеджер цепочки кэшей, зависящий только от абстракции ICache."""

from typing import Any, Optional

from app.caches.icache import ICache
from app.exceptions import CacheError
from app.logger_config import logger


class CacheManager:
    """Опрашивает кэши по порядку; конкретные кэши передаются через конструктор (DI)."""

    def __init__(self, caches: list[ICache]) -> None:
        """Сохраняет упорядоченный список кэшей.

        Raises:
            ValueError: если список кэшей пуст.
        """
        if not caches:
            logger.error("CacheManager создан без кэшей")
            raise ValueError("CacheManager requires at least one cache")
        self.caches = caches

    def get(self, key: str) -> Optional[Any]:
        """Ищет ключ по цепочке; недоступный кэш пропускается с предупреждением."""
        logger.info("CacheManager.get({!r})", key)
        for index, cache in enumerate(self.caches):
            try:
                value = cache.get(key)
            except CacheError as error:
                logger.warning("Кэш #{} ({}) недоступен: {}", index, type(cache).__name__, error)
                continue
            if value is not None:
                logger.debug("Ключ {!r} найден в кэше #{}", key, index)
                return value
        logger.debug("Ключ {!r} не найден ни в одном кэше", key)
        return None

    def set(self, key: str, value: Any) -> None:
        """Записывает значение во все кэши цепочки."""
        logger.info("CacheManager.set({!r}) в {} кэш(а)", key, len(self.caches))
        for cache in self.caches:
            cache.set(key, value)

    def remove(self, key: str) -> None:
        """Удаляет ключ из всех кэшей цепочки."""
        logger.info("CacheManager.remove({!r})", key)
        for cache in self.caches:
            cache.remove(key)
