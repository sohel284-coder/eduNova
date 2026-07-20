from typing import Generic, TypeVar

from pydantic import BaseModel

from app.shared.responses.models.success import SuccessResponse

T = TypeVar("T")

class PaginationMeta(BaseModel):
    page: int
    page_size: int
    total: int
    total_pages: int

class PaginatedResponse(SuccessResponse[list[T]], Generic[T]):
    meta: PaginationMeta