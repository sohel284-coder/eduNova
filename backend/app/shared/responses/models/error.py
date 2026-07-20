from __future__ import annotations

from pydantic import Field, BaseModel

from app.shared.responses.models.base import BaseResponse


class ErrorDetail(BaseModel):
    field: str | None = None
    message: str
    error_code: str | None = None


class ErrorResponse(BaseResponse):
    success: bool = False

    errors: list[ErrorDetail] = Field(default_factory=list)

    trace_id: str | None = None