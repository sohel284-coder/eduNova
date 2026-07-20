from __future__ import annotations

import logging

from app.api.dependencies import logger_dependency, settings_dependency
from app.core.config import Settings


def test_settings_dependency_returns_settings() -> None:
    settings = settings_dependency()

    assert isinstance(settings, Settings)


def test_logger_dependency_returns_logger() -> None:
    logger = logger_dependency()

    assert isinstance(logger, logging.Logger)
