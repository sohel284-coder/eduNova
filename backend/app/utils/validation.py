from __future__ import annotations

from collections.abc import Collection, Mapping
from typing import Any

from app.core.error_codes import ErrorCode
from app.exceptions.base import AppException


def ensure_not_blank(value: str, *, field_name: str) -> str:
    normalized = value.strip()
    if not normalized:
        raise AppException(
            f"{field_name} cannot be blank.",
            status_code=422,
            code=ErrorCode.VALIDATION_ERROR,
            details={"field": field_name},
        )
    return normalized


def normalize_email(value: str) -> str:
    return ensure_not_blank(value, field_name="email").lower()


def ensure_allowed_fields(
    values: Mapping[str, Any],
    *,
    allowed_fields: Collection[str],
) -> None:
    invalid_fields = sorted(set(values) - set(allowed_fields))
    if invalid_fields:
        raise AppException(
            "Unsupported field.",
            status_code=422,
            code=ErrorCode.VALIDATION_ERROR,
            details={"fields": invalid_fields, "allowed_fields": sorted(allowed_fields)},
        )
