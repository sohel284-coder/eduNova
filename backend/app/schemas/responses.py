from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Generic, Literal, TypeVar

from pydantic import BaseModel, ConfigDict, Field

DataT = TypeVar("DataT")


class ResponseMeta(BaseModel):
    """Optional metadata included with successful API responses."""

    model_config = ConfigDict(extra="allow")

    request_id: str | None = None
    trace_id: str | None = None


class APIResponse(BaseModel, Generic[DataT]):  # noqa: UP046
    """Standard successful API response envelope.

    The shape follows the OpenAPI design document:
    `{success, message, data, meta}`.
    """

    success: Literal[True] = True
    message: str = "Request successful"
    data: DataT | None = None
    meta: ResponseMeta = Field(default_factory=ResponseMeta)


class ErrorItem(BaseModel):
    """Single API error item."""

    code: str
    message: str
    field: str | None = None
    details: Any | None = None


class ErrorResponse(BaseModel):
    """Standard error API response envelope.

    The shape follows the OpenAPI design document:
    `{success, message, errors, trace_id}`.
    """

    success: Literal[False] = False
    message: str
    errors: list[ErrorItem] = Field(default_factory=list)
    trace_id: str | None = None


def success_response(  # noqa: UP047
    data: DataT | None = None,
    *,
    message: str = "Request successful",
    meta: ResponseMeta | Mapping[str, Any] | None = None,
) -> APIResponse[DataT]:
    response_meta = (
        meta
        if isinstance(meta, ResponseMeta)
        else ResponseMeta.model_validate(meta or {})
    )
    return APIResponse[DataT](message=message, data=data, meta=response_meta)


def error_response(
    *,
    message: str,
    code: str,
    trace_id: str | None = None,
    details: Any | None = None,
    field: str | None = None,
) -> ErrorResponse:
    return ErrorResponse(
        message=message,
        trace_id=trace_id,
        errors=[
            ErrorItem(
                code=code,
                message=message,
                field=field,
                details=details,
            )
        ],
    )
