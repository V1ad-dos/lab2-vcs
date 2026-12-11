"""Имитация распределённого кэша с шардированием по хешу ключа."""

from typing import Any, Optional

from app.caches.icache import ICache
from app.logger_config import logger


class DistributedCache(ICache):
    """Ключ попадает на один из узлов по хешу."""

    def __init__(self, node_count: int) -> None:
        """Создаёт node_count пустых узлов.

        Raises:
            ValueError: если node_count меньше 1.
        """
        if node_count < 1:
            logger.error("Недопустимое число узлов: {}", node_count)
            raise ValueError("node_count must be >= 1")
        self.nodes: list[dict[str, Any]] = [{} for _ in range(node_count)]

    def get(self, key: str) -> Optional[Any]:
        """Возвращает значение с узла, отвечающего за ключ."""
        return self._node_for(key).get(key)

    def set(self, key: str, value: Any) -> None:
        """Сохраняет значение на узле, отвечающем за ключ."""
        self._node_for(key)[key] = value

    def remove(self, key: str) -> None:
        """Удаляет ключ с его узла."""
        self._node_for(key).pop(key, None)

    def _node_for(self, key: str) -> dict[str, Any]:
        """Выбирает узел по хешу ключа."""
        index = hash(key) % len(self.nodes)
        logger.debug("Ключ {!r} -> узел {}", key, index)
        return self.nodes[index]
