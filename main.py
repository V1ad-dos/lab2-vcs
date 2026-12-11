"""Демонстрация CacheManager с разными реализациями ICache (ЛР №1–№5)."""

import sys
import time
from pathlib import Path

from app.cache_manager import CacheManager
from app.caches.disk_cache import DiskCache
from app.caches.distributed_cache import DistributedCache
from app.caches.icache import ICache
from app.caches.memory_cache import MemoryCache
from app.caches.redis_cache import RedisCache
from app.caches.ttl_cache import TTLCache
from app.exceptions import CacheError
from app.logger import LoggingCache
from app.logger_config import logger, setup_logging


def build_caches() -> dict[str, ICache]:
    """Создаёт кэши, обёрнутые в LoggingCache.

    Returns:
        Словарь «короткое имя -> кэш с журналированием».
    """
    return {
        "memory": LoggingCache(MemoryCache(), "MemoryCache"),
        "disk": LoggingCache(DiskCache("data/cache.json"), "DiskCache"),
        "redis": LoggingCache(RedisCache("localhost:6379"), "RedisCache"),
        "ttl": LoggingCache(TTLCache(default_ttl=5.0), "TTLCache"),
    }


def demo_chain(caches: dict[str, ICache]) -> None:
    """Демонстрирует запись, поиск по цепочке кэшей и удаление."""
    logger.info("Демонстрация цепочки кэшей")
    manager = CacheManager(list(caches.values()))
    manager.set("user:1", "Иван Петров")
    print("Из менеджера:", manager.get("user:1"))
    caches["memory"].remove("user:1")
    print("После очистки памяти:", manager.get("user:1"))
    manager.remove("user:1")
    print("После удаления:", manager.get("user:1"))


def demo_distributed(caches: dict[str, ICache]) -> None:
    """Подключает DistributedCache без изменения CacheManager."""
    logger.info("Демонстрация DistributedCache")
    distributed = LoggingCache(DistributedCache(node_count=3), "DistributedCache")
    chain: list[ICache] = [*caches.values(), distributed]
    manager = CacheManager(chain)
    distributed.set("order:101", "1500.50")
    print("Из менеджера:", manager.get("order:101"))


def demo_ttl() -> None:
    """Показывает, что значение TTLCache живёт ограниченное время."""
    logger.info("Демонстрация TTLCache")
    ttl_cache = TTLCache(default_ttl=0.5)
    ttl_cache.set("session:1", "активна")
    print("Сразу после set:", ttl_cache.get("session:1"))
    time.sleep(0.6)
    print("Через 0.6 с:", ttl_cache.get("session:1"))


def demo_error_handling(work_dir: Path = Path("logs")) -> None:
    """Повреждённый файл кэша: менеджер логирует ошибку и берёт значение из резерва."""
    logger.info("Демонстрация обработки ошибок")
    work_dir.mkdir(exist_ok=True)
    broken_file = work_dir / "broken_cache.json"
    broken_file.write_text("{not json", encoding="utf-8")
    fallback = MemoryCache()
    fallback.set("user:2", "из резервного кэша")
    manager = CacheManager([DiskCache(str(broken_file)), fallback])
    print("Чтение при повреждённом файле:", manager.get("user:2"))


def main() -> int:
    """Точка входа: настраивает логирование и запускает демонстрации.

    Returns:
        Код завершения (0 — успех, 1 — критическая ошибка кэша).
    """
    setup_logging()
    logger.info("Запуск демонстрации кэшей")
    try:
        caches = build_caches()
        demo_chain(caches)
        demo_distributed(caches)
        demo_ttl()
        demo_error_handling()
    except CacheError as error:
        logger.opt(exception=error).error("Критическая ошибка кэша: {}", error)
        return 1
    logger.info("Демонстрация завершена успешно")
    return 0


if __name__ == "__main__":
    sys.exit(main())
