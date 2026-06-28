"""
logger.py
=========
Centralized logging configuration for the RetailMart data pipeline.

Provides a single `get_logger()` factory so every module logs to the
same file (logs/pipeline.log) and the console, with consistent
formatting and timestamps. INFO, WARNING, and ERROR levels are all
captured.
"""

import logging
import sys
from pathlib import Path

from src.config import LOG_FILE, LOGS_DIR

_LOG_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
_DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

_configured = False


def _configure_root_logging() -> None:
    """Configure the root logger exactly once for the whole pipeline."""
    global _configured
    if _configured:
        return

    LOGS_DIR.mkdir(parents=True, exist_ok=True)

    formatter = logging.Formatter(fmt=_LOG_FORMAT, datefmt=_DATE_FORMAT)

    file_handler = logging.FileHandler(Path(LOG_FILE), mode="a", encoding="utf-8")
    file_handler.setFormatter(formatter)
    file_handler.setLevel(logging.INFO)

    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    console_handler.setLevel(logging.INFO)

    root_logger = logging.getLogger()
    root_logger.setLevel(logging.INFO)
    root_logger.addHandler(file_handler)
    root_logger.addHandler(console_handler)

    _configured = True


def get_logger(name: str) -> logging.Logger:
    """
    Return a configured logger for the given module name.

    Args:
        name: Typically `__name__` of the calling module.

    Returns:
        A logging.Logger instance writing to both console and
        logs/pipeline.log.
    """
    _configure_root_logging()
    return logging.getLogger(name)
