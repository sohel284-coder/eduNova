from __future__ import annotations

from enum import StrEnum


class ErrorCode(StrEnum):
    """Stable machine-readable error codes returned by the API."""

    APPLICATION_ERROR = "application_error"
    BAD_REQUEST = "bad_request"
    CONFLICT = "conflict"
    FORBIDDEN = "forbidden"
    HTTP_ERROR = "http_error"
    INTERNAL_SERVER_ERROR = "internal_server_error"
    INVALID_FILTER = "invalid_filter"
    INVALID_PAGINATION = "invalid_pagination"
    INVALID_SORT = "invalid_sort"
    INVALID_UUID = "invalid_uuid"
    NOT_FOUND = "not_found"
    READY_CHECK_FAILED = "ready_check_failed"
    UNAUTHORIZED = "unauthorized"
    VALIDATION_ERROR = "validation_error"
