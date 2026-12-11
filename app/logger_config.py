"""Централизованная настройка loguru: консоль (INFO) и файл (DEBUG)."""

import sys
from pathlib import Path

from loguru import logger

LOG_DIR = Path("logs")
CONSOLE_FORMAT = (
    "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | "
    "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>"
)


def setup_logging(console_level: str = "INFO", log_dir: Path = LOG_DIR) -> None:
    """Настраивает обработчики логгера.

    Args:
        console_level: минимальный уровень сообщений в консоли.
        log_dir: каталог для файлов журнала (ротация 10 МБ, хранение 7 дней).
    """
    logger.remove()
    logger.add(sys.stdout, level=console_level, format=CONSOLE_FORMAT)
    logger.add(
        str(log_dir / "app_{time:YYYY-MM-DD}.log"),
        level="DEBUG",
        rotation="10 MB",
        retention="7 days",
        compression="zip",
        encoding="utf-8",
    )
    logger.info("Logger initialized (console={}, file=DEBUG)", console_level)


__all__ = ["logger", "setup_logging"]
