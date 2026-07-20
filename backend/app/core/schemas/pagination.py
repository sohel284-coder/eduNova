from typing import Generic, TypeVar

from pydantic import Field

from app.core.schemas.base import BaseSchema

T = TypeVar("T")


class Page(BaseSchema, Generic[T]):
    """
    Generic paginated response.
    """

    items: list[T]

    page: int = Field(..., ge=1)

    page_size: int = Field(..., ge=1)

    total: int = Field(..., ge=0)

    pages: int = Field(..., ge=0)