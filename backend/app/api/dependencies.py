from __future__ import annotations

import logging
from collections.abc import AsyncIterator
from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings, get_settings
from app.core.logging import get_logger
from app.core.request_context import RequestContext, get_request_context, get_request_id
from app.db.session import SessionLocal
from app.schemas.filtering import FilteringParams, filtering_dependency
from app.schemas.pagination import PaginationParams, pagination_dependency
from app.schemas.sorting import SortingParams, sorting_dependency


def settings_dependency() -> Settings:
    return get_settings()


def logger_dependency() -> logging.Logger:
    return get_logger("app")


async def database_session_dependency() -> AsyncIterator[AsyncSession]:
    async with SessionLocal() as session:
        yield session


def request_context_dependency() -> RequestContext:
    context = get_request_context()
    if context is not None:
        return context
    request_id = get_request_id() or "unknown"
    return RequestContext(request_id=request_id, trace_id=request_id)


SettingsDep = Annotated[Settings, Depends(settings_dependency)]
LoggerDep = Annotated[logging.Logger, Depends(logger_dependency)]
DBSessionDep = Annotated[AsyncSession, Depends(database_session_dependency)]
RequestContextDep = Annotated[RequestContext, Depends(request_context_dependency)]
PaginationDep = Annotated[PaginationParams, Depends(pagination_dependency)]
SortingDep = Annotated[SortingParams, Depends(sorting_dependency)]
FilteringDep = Annotated[FilteringParams, Depends(filtering_dependency)]
