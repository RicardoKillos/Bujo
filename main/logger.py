"""Configuration du système de journalisation du Bullet Journal."""

import logging
from pathlib import Path


LOG_DIRECTORY = Path(__file__).resolve().parent.parent / "logs"


def setup_logging():
    """Configure les fichiers de journalisation."""

    LOG_DIRECTORY.mkdir(parents=True, exist_ok=True)

    logger = logging.getLogger("bujo")
    logger.setLevel(logging.DEBUG)
    logger.propagate = False

    
    if logger.handlers:
        return

    formatter = logging.Formatter(
        "%(asctime)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

  
    debug_handler = logging.FileHandler(
        LOG_DIRECTORY / "debug.log",
        encoding="utf-8",
    )
    debug_handler.setLevel(logging.DEBUG)
    debug_handler.setFormatter(formatter)

   
    error_handler = logging.FileHandler(
        LOG_DIRECTORY / "error.log",
        encoding="utf-8",
    )
    error_handler.setLevel(logging.ERROR)
    error_handler.setFormatter(formatter)

    logger.addHandler(debug_handler)
    logger.addHandler(error_handler)


def get_logger(name):
    """Retourne un logger pour un module donné."""

    setup_logging()
    return logging.getLogger(f"bujo.{name}")
