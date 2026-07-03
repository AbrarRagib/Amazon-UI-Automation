"""Project-wide logger with console + rotating file output."""
import logging
from logging.handlers import RotatingFileHandler

from config.config import Config

_FORMAT = "%(asctime)s [%(levelname)-5s] %(name)s: %(message)s"


def get_logger(name: str = "amazon-ui") -> logging.Logger:
    logger = logging.getLogger(name)
    if logger.handlers:          # already configured
        return logger

    logger.setLevel(logging.INFO)

    console = logging.StreamHandler()
    console.setFormatter(logging.Formatter(_FORMAT, datefmt="%H:%M:%S"))
    logger.addHandler(console)

    Config.REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    file_handler = RotatingFileHandler(
        Config.REPORTS_DIR / "test_run.log",
        maxBytes=2_000_000,
        backupCount=3,
        encoding="utf-8",
    )
    file_handler.setFormatter(logging.Formatter(_FORMAT))
    logger.addHandler(file_handler)

    logger.propagate = False
    return logger
