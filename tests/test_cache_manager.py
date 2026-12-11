"""Тесты CacheManager, расширяемости, LoggingCache и обработки ошибок."""

import pytest
from loguru import logger

from app.cache_manager import CacheManager
from app.caches.disk_cache import DiskCache
from app.caches.distributed_cache import DistributedCache
from app.caches.memory_cache import MemoryCache
from app.caches.redis_cache import RedisCache
from app.exceptions import CacheError
from app.logger import LoggingCache


def make_chain(tmp_path):
    """Создаёт цепочку memory -> disk -> redis и менеджер над ней."""
    memory = MemoryCache()
    disk = DiskCache(str(tmp_path / "cache.json"))
    redis = RedisCache("localhost:6379")
    return memory, disk, redis, CacheManager([memory, disk, redis])


def write_broken_file(tmp_path):
    """Создаёт файл с повреждённым JSON и возвращает путь к нему."""
    broken = tmp_path / "broken.json"
    broken.write_text("{not json", encoding="utf-8")
    return str(broken)


def test_get_searches_cache_chain(tmp_path):
    """Значение, лежащее только на диске, находится через цепочку."""
    _, disk, _, manager = make_chain(tmp_path)
    disk.set("user:1", "из диска")
    assert manager.get("user:1") == "из диска"


def test_set_writes_to_all_caches(tmp_path):
    """set записывает значение во все кэши цепочки."""
    memory, disk, redis, manager = make_chain(tmp_path)
    manager.set("key", "value")
    assert memory.get("key") == disk.get("key") == redis.get("key") == "value"


def test_remove_from_all_caches(tmp_path):
    """remove удаляет ключ из всех кэшей."""
    memory, disk, redis, manager = make_chain(tmp_path)
    manager.set("key", "value")
    manager.remove("key")
    assert manager.get("key") is None
    assert all(cache.get("key") is None for cache in (memory, disk, redis))


def test_distributed_cache_extends_without_changing_manager():
    """DistributedCache подключается без изменения CacheManager."""
    distributed = DistributedCache(node_count=3)
    manager = CacheManager([MemoryCache(), distributed])
    distributed.set("order:101", "1500.50")
    assert manager.get("order:101") == "1500.50"


def test_logging_cache_delegates():
    """LoggingCache делегирует операции и пишет их в журнал."""
    messages = []
    handler_id = logger.add(messages.append, level="INFO", format="{message}")
    try:
        manager = CacheManager([LoggingCache(MemoryCache(), "MemoryCache")])
        manager.set("a", "b")
        assert manager.get("a") == "b"
        manager.remove("a")
        assert manager.get("a") is None
    finally:
        logger.remove(handler_id)
    for operation in ("MemoryCache.set", "MemoryCache.get", "MemoryCache.remove"):
        assert any(operation in message for message in messages)


def test_corrupted_disk_cache_raises_cache_error(tmp_path):
    """Повреждённый JSON приводит к CacheError, а не к «тихой» ошибке."""
    with pytest.raises(CacheError):
        DiskCache(write_broken_file(tmp_path)).get("key")


def test_manager_skips_unavailable_cache(tmp_path):
    """CacheManager пропускает сломанный кэш и берёт значение из следующего."""
    memory = MemoryCache()
    memory.set("key", "value")
    manager = CacheManager([DiskCache(write_broken_file(tmp_path)), memory])
    assert manager.get("key") == "value"


def test_invalid_arguments_raise_value_error():
    """Некорректные параметры конструкторов отклоняются ValueError."""
    with pytest.raises(ValueError):
        DistributedCache(node_count=0)
    with pytest.raises(ValueError):
        CacheManager([])
