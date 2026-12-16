import logging
import pytest
from pathlib import Path

from main import logger as logger_module


@pytest.fixture
def clean_logger(tmp_path, monkeypatch):
    """Prépare un logger propre pour chaque test."""

    log_directory = tmp_path / "logs"
    monkeypatch.setattr(logger_module, "LOG_DIRECTORY", log_directory)

    logger = logging.getLogger("bujo")

    for handler in logger.handlers[:]:
        handler.close()
        logger.removeHandler(handler)

    logger.setLevel(logging.NOTSET)
    logger.propagate = True

    yield logger

    for handler in logger.handlers[:]:
        handler.close()
        logger.removeHandler(handler)


def test_setup_logging_creates_log_directory(clean_logger, tmp_path):
    logger_module.setup_logging()

    assert (tmp_path / "logs").exists()
    assert (tmp_path / "logs").is_dir()


def test_setup_logging_sets_debug_level(clean_logger):
    logger_module.setup_logging()

    assert clean_logger.level == logging.DEBUG


def test_setup_logging_disables_propagation(clean_logger):
    logger_module.setup_logging()

    assert clean_logger.propagate is False


def test_setup_logging_creates_two_handlers(clean_logger):
    logger_module.setup_logging()

    assert len(clean_logger.handlers) == 2


def test_setup_logging_creates_debug_file(clean_logger, tmp_path):
    logger_module.setup_logging()

    debug_file = tmp_path / "logs" / "debug.log"

    assert debug_file.exists()


def test_setup_logging_creates_error_file(clean_logger, tmp_path):
    logger_module.setup_logging()

    error_file = tmp_path / "logs" / "error.log"

    assert error_file.exists()


def test_debug_handler_has_debug_level(clean_logger):
    logger_module.setup_logging()

    debug_handler = next(
        handler
        for handler in clean_logger.handlers
        if handler.baseFilename.endswith("debug.log")
    )

    assert debug_handler.level == logging.DEBUG


def test_error_handler_has_error_level(clean_logger):
    logger_module.setup_logging()

    error_handler = next(
        handler
        for handler in clean_logger.handlers
        if handler.baseFilename.endswith("error.log")
    )

    assert error_handler.level == logging.ERROR


def test_setup_logging_does_not_duplicate_handlers(clean_logger):
    logger_module.setup_logging()
    logger_module.setup_logging()

    assert len(clean_logger.handlers) == 2


def test_debug_message_is_written_to_debug_file(clean_logger, tmp_path):
    logger_module.setup_logging()

    clean_logger.debug("Message de test")

    for handler in clean_logger.handlers:
        handler.flush()

    content = (tmp_path / "logs" / "debug.log").read_text(
        encoding="utf-8"
    )

    assert "Message de test" in content


def test_error_message_is_written_to_error_file(clean_logger, tmp_path):
    logger_module.setup_logging()

    clean_logger.error("Erreur de test")

    for handler in clean_logger.handlers:
        handler.flush()

    content = (tmp_path / "logs" / "error.log").read_text(
        encoding="utf-8"
    )

    assert "Erreur de test" in content


def test_debug_message_is_not_written_to_error_file(clean_logger, tmp_path):
    logger_module.setup_logging()

    clean_logger.debug("Message debug uniquement")

    for handler in clean_logger.handlers:
        handler.flush()

    content = (tmp_path / "logs" / "error.log").read_text(
        encoding="utf-8"
    )

    assert "Message debug uniquement" not in content


def test_get_logger_returns_logger(clean_logger):
    result = logger_module.get_logger("daily_log")

    assert isinstance(result, logging.Logger)


def test_get_logger_uses_correct_name(clean_logger):
    result = logger_module.get_logger("daily_log")

    assert result.name == "bujo.daily_log"


def test_get_logger_calls_setup_logging(clean_logger):
    result = logger_module.get_logger("entries")

    assert len(clean_logger.handlers) == 2
    assert result.name == "bujo.entries"


def test_get_logger_returns_same_logger(clean_logger):
    logger1 = logger_module.get_logger("entries")
    logger2 = logger_module.get_logger("entries")

    assert logger1 is logger2
