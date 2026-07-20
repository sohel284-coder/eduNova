from __future__ import annotations

from datetime import datetime
from typing import Literal

from fastapi import APIRouter, status
from pydantic import BaseModel

from app.api.dependencies import SettingsDep
from app.core.error_codes import ErrorCode
from app.core.redis import check_redis_connection
from app.db.session import check_database_connection
from app.exceptions.base import AppException
from app.schemas.responses import APIResponse, ErrorResponse, success_response
from app.utils.date_utils import utc_now


class HealthStatus(BaseModel):
    status: Literal["healthy"]
    timestamp: datetime


class LiveStatus(BaseModel):
    status: Literal["alive"]
    timestamp: datetime


class ComponentStatus(BaseModel):
    name: str
    status: Literal["ok", "failed", "skipped"]
    detail: str | None = None


class ReadinessStatus(BaseModel):
    status: Literal["ready"]
    components: list[ComponentStatus]
    timestamp: datetime


class VersionInfo(BaseModel):
    name: str
    version: str
    api_version: str
    environment: str


class ApiMetadata(BaseModel):
    name: str
    version: str
    api_version: str
    environment: str
    docs_url: str
    openapi_url: str
    timestamp: datetime


router = APIRouter(tags=["system"])


@router.get("/health", response_model=APIResponse[HealthStatus])
def health() -> APIResponse[HealthStatus]:
    return success_response(
        HealthStatus(status="healthy", timestamp=utc_now()),
        message="Service is healthy.",
    )


@router.get("/live", response_model=APIResponse[LiveStatus])
def live() -> APIResponse[LiveStatus]:
    return success_response(
        LiveStatus(status="alive", timestamp=utc_now()),
        message="Service is alive.",
    )


@router.get(
    "/ready",
    response_model=APIResponse[ReadinessStatus],
    responses={status.HTTP_503_SERVICE_UNAVAILABLE: {"model": ErrorResponse}},
)
async def ready(settings: SettingsDep) -> APIResponse[ReadinessStatus]:
    components: list[ComponentStatus] = [
        ComponentStatus(name="application", status="ok"),
    ]

    failures: list[dict[str, str]] = []

    if settings.readiness_check_database:
        try:
            await check_database_connection()
            components.append(ComponentStatus(name="database", status="ok"))
        except Exception as exc:
            failures.append({"name": "database", "detail": type(exc).__name__})
            components.append(
                ComponentStatus(name="database", status="failed", detail=type(exc).__name__)
            )
    else:
        components.append(ComponentStatus(name="database", status="skipped"))

    if settings.readiness_check_redis:
        try:
            await check_redis_connection(settings)
            components.append(ComponentStatus(name="redis", status="ok"))
        except Exception as exc:
            failures.append({"name": "redis", "detail": type(exc).__name__})
            components.append(
                ComponentStatus(name="redis", status="failed", detail=type(exc).__name__)
            )
    else:
        components.append(ComponentStatus(name="redis", status="skipped"))

    if failures:
        raise AppException(
            "Service is not ready.",
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            code=ErrorCode.READY_CHECK_FAILED,
            details={"components": failures},
        )

    return success_response(
        ReadinessStatus(status="ready", components=components, timestamp=utc_now()),
        message="Service is ready.",
    )


@router.get("/version", response_model=APIResponse[VersionInfo])
def version(settings: SettingsDep) -> APIResponse[VersionInfo]:
    return success_response(
        VersionInfo(
            name=settings.app_name,
            version=settings.app_version,
            api_version=settings.api_v1_prefix.rsplit("/", maxsplit=1)[-1],
            environment=settings.environment.value,
        ),
        message="Version information.",
    )


@router.get("/metadata", response_model=APIResponse[ApiMetadata])
def metadata(settings: SettingsDep) -> APIResponse[ApiMetadata]:
    return success_response(
        ApiMetadata(
            name=settings.app_name,
            version=settings.app_version,
            api_version=settings.api_v1_prefix.rsplit("/", maxsplit=1)[-1],
            environment=settings.environment.value,
            docs_url="/docs",
            openapi_url="/openapi.json",
            timestamp=utc_now(),
        ),
        message="API metadata.",
    )
