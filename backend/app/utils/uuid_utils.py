from __future__ import annotations

from uuid import UUID, uuid4

from app.core.error_codes import ErrorCode
from app.exceptions.base import AppException


def new_uuid() -> UUID:
    return uuid4()


def new_uuid_str() -> str:
    return str(new_uuid())


def parse_uuid(value: str | UUID, *, field_name: str = "id") -> UUID:
    if isinstance(value, UUID):
        return value
    try:
        return UUID(value)
    except ValueError as exc:
        raise AppException(
            f"Invalid UUID for {field_name}.",
            status_code=400,
            code=ErrorCode.INVALID_UUID,
            details={"field": field_name},
        ) from exc


def is_uuid(value: str | UUID) -> bool:
    try:
        parse_uuid(value)
        return True
    except AppException:
        return False
