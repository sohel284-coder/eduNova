from __future__ import annotations

from enum import StrEnum
from functools import lru_cache
from pathlib import Path
from typing import Any

from pydantic import Field, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent.parent  # → backend/

class Environment(StrEnum):
    development = "development"
    testing = "testing"
    staging = "staging"
    production = "production"


class Settings(BaseSettings):
    app_name: str = "EduNova Backend"
    app_version: str = "0.1.0"
    environment: Environment = Environment.development
    debug: bool = False
    api_v1_prefix: str = "/api/v1"

    database_url: str
    database_echo: bool = False
    database_pool_size: int = 5
    database_max_overflow: int = 10

    redis_url: str
    redis_socket_timeout_seconds: float = 5.0

    celery_broker_url: str
    celery_result_backend: str

    cors_origins: list[str] = Field(default_factory=lambda: ["http://localhost:3000"])
    cors_allow_credentials: bool = True
    cors_allow_methods: list[str] = Field(default_factory=lambda: ["*"])
    cors_allow_headers: list[str] = Field(default_factory=lambda: ["*"])
    trusted_hosts: list[str] = Field(
        default_factory=lambda: ["localhost", "127.0.0.1", "testserver"]
    )
    gzip_minimum_size: int = 1_000

    readiness_check_database: bool = False
    readiness_check_redis: bool = False

    log_level: str = "INFO"
    log_file_enabled: bool = True
    log_file_path: str = "logs/app.log"

    local_storage_root: str = "storage_data"

    jwt_secret_key: str
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 15
    refresh_token_expire_days: int = 30

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    @field_validator(
        "cors_origins",
        "cors_allow_methods",
        "cors_allow_headers",
        mode="before",
    )
    @classmethod
    def parse_csv_or_json_list(cls, value: Any) -> Any:
        if isinstance(value, str) and not value.strip().startswith("["):
            return [item.strip() for item in value.split(",") if item.strip()]
        return value

    @model_validator(mode="after")
    def validate_production_settings(self) -> Settings:
        if self.environment is Environment.production:
            if self.debug:
                raise ValueError("DEBUG must be false in production.")
            if "*" in self.cors_origins:
                raise ValueError("CORS_ORIGINS must not contain '*' in production.")
            if "*" in self.trusted_hosts:
                raise ValueError("TRUSTED_HOSTS must not contain '*' in production.")
        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()
