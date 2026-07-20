from __future__ import annotations

from typing import Generic, TypeVar

from pydantic import Field

from app.shared.responses.models.base import BaseResponse

T = TypeVar("T")


class SuccessResponse(BaseResponse, Generic[T]):
    """
    Standard success response.
    """

    success: bool = True

    data: T = Field(
        ...,
        description="Response payload.",
    )