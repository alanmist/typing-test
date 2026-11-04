"""logging setup"""

import logging.config


def setup_logging():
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
                "filename": "typing_test.log",
                "maxBytes": 2097152,
                "backupCount": 2,
            },
        },
        "root": {"level": "INFO", "handlers": ["file"]},
    }
    logging.config.dictConfig(LOGGER_CONFIG)
