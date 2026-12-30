"""Loguru configuration for a single test process."""

from __future__ import annotations

import os
import sys
from datetime import datetime
from pathlib import Path

from loguru import logger

from common.paths import LOGS_DIR

_configured_log_path: Path | None = None
_LOG_FORMAT = (
    "{time:YYYY-MM-DD HH:mm:ss.SSS} | {level:<8} | "
    "{name}:{function}:{line} - {message}"
)


def configure_logging(level: str = "INFO", log_dir: Path = LOGS_DIR) -> Path:
    """Configure console and file logging once and return the active log file."""
    global _configured_log_path
    if _configured_log_path is not None:
        return _configured_log_path

    log_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_path = log_dir / f"run_{stamp}_{os.getpid()}.log"
    suffix = 1
    while log_path.exists():
        log_path = log_dir / f"run_{stamp}_{os.getpid()}_{suffix}.log"
        suffix += 1

    logger.remove()
    logger.add(sys.stderr, level=level, format=_LOG_FORMAT)
    logger.add(
        log_path,
        level=level,
        format=_LOG_FORMAT,
        encoding="utf-8",
        rotation="10 MB",
        retention="14 days",
        enqueue=False,
        backtrace=False,
        diagnose=False,
    )
    _configured_log_path = log_path
    logger.info("日志初始化完成：{}", log_path)
    return log_path


def get_log_path() -> Path | None:
    """Return the file configured for this process, if logging has started."""
    return _configured_log_path
