"""Кэш, сохраняющий данные в JSON-файл на диске."""

import json
from pathlib import Path
from typing import Any, Optional

from app.caches.icache import ICache
from app.exceptions import CacheError
from app.logger_config import logger


class DiskCache(ICache):
    """Хранит данные в JSON-файле."""

    def __init__(self, file_path: str) -> None:
        """Запоминает путь к файлу хранилища."""
        self.file_path = Path(file_path)

    def get(self, key: str) -> Optional[Any]:
        """Возвращает значение по ключу или None."""
        return self._load().get(key)

    def set(self, key: str, value: Any) -> None:
        """Сохраняет значение и перезаписывает файл."""
        items = self._load()
        items[key] = value
        self._save(items)

    def remove(self, key: str) -> None:
        """Удаляет ключ и перезаписывает файл."""
        items = self._load()
        items.pop(key, None)
        self._save(items)

    def _load(self) -> dict[str, Any]:
        """Читает словарь из файла; отсутствующий файл означает пустой кэш.

        Raises:
            CacheError: файл повреждён или недоступен для чтения.
        """
        if not self.file_path.exists():
            logger.debug("Файл {} отсутствует, кэш пуст", self.file_path)
            return {}
        try:
            with self.file_path.open("r", encoding="utf-8") as file:
                data = json.load(file)
        except json.JSONDecodeError as error:
            logger.error("Повреждён файл кэша {}: {}", self.file_path, error)
            raise CacheError(f"Corrupted cache file {self.file_path}") from error
        except OSError as error:
            logger.opt(exception=error).error("Ошибка чтения файла {}", self.file_path)
            raise CacheError(f"Cannot read {self.file_path}") from error
        if not isinstance(data, dict):
            logger.warning("В {} не словарь ({}), кэш сброшен", self.file_path, type(data).__name__)
            return {}
        return data

    def _save(self, items: dict[str, Any]) -> None:
        """Записывает словарь в файл.

        Raises:
            CacheError: если файл невозможно записать.
        """
        try:
            self.file_path.parent.mkdir(parents=True, exist_ok=True)
            with self.file_path.open("w", encoding="utf-8") as file:
                json.dump(items, file, ensure_ascii=False)
        except OSError as error:
            logger.opt(exception=error).error("Ошибка записи файла {}", self.file_path)
            raise CacheError(f"Cannot write {self.file_path}") from error
