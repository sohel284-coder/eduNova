from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class BaseResponse(BaseModel):
    """
    Base API response model.

    Every API response in EduNova should inherit from this class.
    """

    model_config = ConfigDict(
        populate_by_name=True,
        extra="forbid",
    )

    success: bool = Field(
        ...,
        description="Indicates whether the request was successful.",
    )

    message: str = Field(
        ...,
        description="Human-readable response message.",
    )

    meta: dict[str, Any] = Field(
        default_factory=dict,
        description="Optional metadata.",
    )