from __future__ import annotations

import pytest
from pydantic import ValidationError

from app.core.config import Environment, Settings


def test_settings_support_expected_environments() -> None:
    for environment in Environment:
        settings = Settings(
            _env_file=None,
            environment=environment,
            database_url="postgresql+psycopg://user:pass@localhost:5432/db",
            redis_url="redis://localhost:6379/0",
            celery_broker_url="redis://localhost:6379/1",
            celery_result_backend="redis://localhost:6379/2",
            jwt_secret_key="test-secret",
        )

        assert settings.environment is environment


def test_missing_required_settings_raise_validation_error() -> None:
    with pytest.raises(ValidationError):
        Settings(_env_file=None)


def test_production_rejects_debug_mode() -> None:
    with pytest.raises(ValidationError):
        Settings(
            _env_file=None,
            environment=Environment.production,
            debug=True,
            database_url="postgresql+psycopg://user:pass@localhost:5432/db",
            redis_url="redis://localhost:6379/0",
            celery_broker_url="redis://localhost:6379/1",
            celery_result_backend="redis://localhost:6379/2",
            jwt_secret_key="test-secret",
        )


def test_production_rejects_wildcard_trusted_hosts() -> None:
    with pytest.raises(ValidationError):
        Settings(
            _env_file=None,
            environment=Environment.production,
            trusted_hosts=["*"],
            database_url="postgresql+psycopg://user:pass@localhost:5432/db",
            redis_url="redis://localhost:6379/0",
            celery_broker_url="redis://localhost:6379/1",
            celery_result_backend="redis://localhost:6379/2",
            jwt_secret_key="test-secret",
        )
