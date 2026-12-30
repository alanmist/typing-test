"""logging setup"""

import logging.config
from typing_test import filepath


def setup_logging() -> None:
    log_path = filepath.LOG_PATH
    LOGGER_CONFIG = {
        "version": 1,
        "disable_existing_loggers": False,
        "formatters": {
            "standard": {
                "format": "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
            }
        },
        "handlers": {
            "file": {
                "class": "logging.handlers.RotatingFileHandler",
                "level": "INFO",
                "formatter": "standard",
                "filename": str(log_path),
                "maxBytes": 2097152,
                "backupCount": 2,
            },
        },
        "root": {"level": "INFO", "handlers": ["file"]},
    }
    logging.config.dictConfig(LOGGER_CONFIG)
