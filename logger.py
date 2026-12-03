
import logging
import sys

from config import APP_NAME, LOG_LEVEL


def get_logger(name: str) -> logging.Logger:
    """Create a consistently configured application logger."""
    logger = logging.getLogger(f"{APP_NAME}.{name}")

    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(
            logging.Formatter(
                "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
            )
        )
        logger.addHandler(handler)

    logger.setLevel(getattr(logging, LOG_LEVEL.upper(), logging.INFO))
    logger.propagate = False

    return logger
