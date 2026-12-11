"""Tests for structured logging configuration."""

from app.core.logging_config import configure_logging, get_logger


def test_structured_logger_can_be_configured():
    configure_logging("INFO")
    logger = get_logger("test")

    assert logger is not None
    assert logger.name == "test"
