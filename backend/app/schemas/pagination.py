from __future__ import annotations

from math import ceil
from typing import Generic, TypeVar

from fastapi import Query
from pydantic import BaseModel, Field

ItemT = TypeVar("ItemT")

DEFAULT_PAGE = 1
DEFAULT_PAGE_SIZE = 20
MAX_PAGE_SIZE = 100


class PaginationParams(BaseModel):
    """Validated page-based pagination query parameters."""

    page: int = Field(default=DEFAULT_PAGE, ge=1)
    size: int = Field(default=DEFAULT_PAGE_SIZE, ge=1, le=MAX_PAGE_SIZE)

    @property
    def offset(self) -> int:
        return (self.page - 1) * self.size

    @property
    def limit(self) -> int:
        return self.size


class PageMeta(BaseModel):
    """Pagination metadata returned in response envelopes."""

    page: int
    size: int
    total: int
    total_pages: int
    has_next: bool
    has_previous: bool

    @classmethod
    def from_params(cls, *, params: PaginationParams, total: int) -> PageMeta:
        total_pages = ceil(total / params.size) if total > 0 else 0
        return cls(
            page=params.page,
            size=params.size,
            total=total,
            total_pages=total_pages,
            has_next=params.page < total_pages,
            has_previous=params.page > 1,
        )


class Page(BaseModel, Generic[ItemT]):  # noqa: UP046
    """Generic paginated payload."""

    items: list[ItemT]
    pagination: PageMeta


def pagination_dependency(
    page: int = Query(DEFAULT_PAGE, ge=1, description="1-based page number."),
    size: int = Query(
        DEFAULT_PAGE_SIZE,
        ge=1,
        le=MAX_PAGE_SIZE,
        description="Number of records per page.",
    ),
) -> PaginationParams:
    return PaginationParams(page=page, size=size)
