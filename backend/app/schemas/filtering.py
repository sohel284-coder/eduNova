from __future__ import annotations

from collections.abc import Collection, Mapping, Sequence
from enum import StrEnum

from fastapi import Request
from pydantic import BaseModel, Field

from app.core.error_codes import ErrorCode
from app.exceptions.base import AppException

RESERVED_FILTER_QUERY_PARAMS = {"page", "size", "sort"}


class FilterOperator(StrEnum):
    EQ = "eq"
    NE = "ne"
    LT = "lt"
    LTE = "lte"
    GT = "gt"
    GTE = "gte"
    IN = "in"
    CONTAINS = "contains"
    STARTS_WITH = "starts_with"
    ENDS_WITH = "ends_with"
    IS_NULL = "is_null"


class FilterCriterion(BaseModel):
    field: str = Field(min_length=1)
    operator: FilterOperator = FilterOperator.EQ
    value: str | list[str] | bool | None = None


class FilteringParams(BaseModel):
    criteria: list[FilterCriterion] = Field(default_factory=list)

    def validate_allowed_fields(self, allowed_fields: Collection[str]) -> FilteringParams:
        invalid_fields = [
            criterion.field
            for criterion in self.criteria
            if criterion.field not in allowed_fields
        ]
        if invalid_fields:
            raise AppException(
                "Unsupported filter field.",
                status_code=400,
                code=ErrorCode.INVALID_FILTER,
                details={"fields": invalid_fields, "allowed_fields": sorted(allowed_fields)},
            )
        return self


def parse_filter_key(key: str) -> tuple[str, FilterOperator]:
    if "__" not in key:
        return key, FilterOperator.EQ

    field, raw_operator = key.rsplit("__", maxsplit=1)
    if not field:
        raise AppException(
            "Filter field cannot be empty.",
            status_code=400,
            code=ErrorCode.INVALID_FILTER,
        )
    try:
        return field, FilterOperator(raw_operator)
    except ValueError as exc:
        raise AppException(
            "Unsupported filter operator.",
            status_code=400,
            code=ErrorCode.INVALID_FILTER,
            details={"operator": raw_operator},
        ) from exc


def _normalize_filter_value(
    operator: FilterOperator,
    values: Sequence[str],
) -> str | list[str] | bool | None:
    if operator is FilterOperator.IN:
        normalized: list[str] = []
        for value in values:
            normalized.extend(item.strip() for item in value.split(",") if item.strip())
        return normalized

    if operator is FilterOperator.IS_NULL:
        raw_value = values[-1].strip().lower() if values else "true"
        return raw_value not in {"false", "0", "no"}

    return values[-1] if values else None


def parse_filter_params(
    params: Mapping[str, Sequence[str]],
    *,
    reserved_params: Collection[str] = RESERVED_FILTER_QUERY_PARAMS,
) -> FilteringParams:
    criteria: list[FilterCriterion] = []
    for key, values in params.items():
        if key in reserved_params:
            continue
        field, operator = parse_filter_key(key)
        criteria.append(
            FilterCriterion(
                field=field,
                operator=operator,
                value=_normalize_filter_value(operator, values),
            )
        )
    return FilteringParams(criteria=criteria)


def filtering_dependency(request: Request) -> FilteringParams:
    params: dict[str, list[str]] = {}
    for key, value in request.query_params.multi_items():
        params.setdefault(key, []).append(value)
    return parse_filter_params(params)
