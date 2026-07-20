from __future__ import annotations

from collections.abc import Collection
from enum import StrEnum

from fastapi import Query
from pydantic import BaseModel, Field

from app.core.error_codes import ErrorCode
from app.exceptions.base import AppException


class SortDirection(StrEnum):
    ASC = "asc"
    DESC = "desc"


class SortCriterion(BaseModel):
    field: str = Field(min_length=1)
    direction: SortDirection = SortDirection.ASC


class SortingParams(BaseModel):
    """Parsed sorting criteria.

    Query syntax:
    - `sort=name` sorts ascending
    - `sort=-created_at,name` sorts created_at descending, then name ascending
    """

    criteria: list[SortCriterion] = Field(default_factory=list)

    def validate_allowed_fields(self, allowed_fields: Collection[str]) -> SortingParams:
        invalid_fields = [
            criterion.field
            for criterion in self.criteria
            if criterion.field not in allowed_fields
        ]
        if invalid_fields:
            raise AppException(
                "Unsupported sort field.",
                status_code=400,
                code=ErrorCode.INVALID_SORT,
                details={"fields": invalid_fields, "allowed_fields": sorted(allowed_fields)},
            )
        return self


def parse_sort_expression(sort: str | None) -> SortingParams:
    if sort is None or not sort.strip():
        return SortingParams()

    criteria: list[SortCriterion] = []
    for raw_part in sort.split(","):
        part = raw_part.strip()
        if not part:
            continue

        direction = SortDirection.DESC if part.startswith("-") else SortDirection.ASC
        field = part[1:] if part.startswith("-") else part
        if not field:
            raise AppException(
                "Sort field cannot be empty.",
                status_code=400,
                code=ErrorCode.INVALID_SORT,
            )
        criteria.append(SortCriterion(field=field, direction=direction))

    return SortingParams(criteria=criteria)


def sorting_dependency(
    sort: str | None = Query(
        None,
        description="Comma-separated sort fields. Prefix a field with '-' for descending.",
    ),
) -> SortingParams:
    return parse_sort_expression(sort)
