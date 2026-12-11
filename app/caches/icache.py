"""Абстрактный интерфейс кэша (принцип инверсии зависимостей)."""

from abc import ABC, abstractmethod
from typing import Any, Optional


class ICache(ABC):
    """Абстракция, от которой зависит CacheManager."""

    @abstractmethod
    def get(self, key: str) -> Optional[Any]:
        """Вернуть значение или None, если ключа нет."""

    @abstractmethod
    def set(self, key: str, value: Any) -> None:
        """Сохранить значение по ключу."""

    @abstractmethod
    def remove(self, key: str) -> None:
        """Удалить ключ (без ошибки, если его нет)."""
