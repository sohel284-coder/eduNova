from __future__ import annotations

from uuid import UUID, uuid4

import pytest

from app.core.error_codes import ErrorCode
from app.exceptions.base import AppException
from app.exceptions.handlers import error_payload
from app.schemas.filtering import FilterOperator, parse_filter_params
from app.schemas.pagination import PageMeta, PaginationParams
from app.schemas.responses import success_response
from app.schemas.sorting import SortDirection, parse_sort_expression
from app.utils.date_utils import parse_iso_datetime, utc_now
from app.utils.uuid_utils import is_uuid, parse_uuid
from app.utils.validation import ensure_allowed_fields, ensure_not_blank, normalize_email


def test_success_response_uses_standard_envelope() -> None:
    response = success_response({"id": "123"}, message="Created.")

    assert response.model_dump() == {
        "success": True,
        "message": "Created.",
        "data": {"id": "123"},
        "meta": {"request_id": None, "trace_id": None},
    }


def test_error_payload_uses_standard_error_envelope() -> None:
    payload = error_payload(
        code=ErrorCode.VALIDATION_ERROR,
        message="Validation failed.",
        details={"field": "name"},
    )

    assert payload["success"] is False
    assert payload["message"] == "Validation failed."
    assert payload["errors"] == [
        {
            "code": ErrorCode.VALIDATION_ERROR,
            "message": "Validation failed.",
            "field": None,
            "details": {"field": "name"},
        }
    ]


def test_pagination_meta_calculates_navigation_state() -> None:
    params = PaginationParams(page=2, size=10)

    assert params.offset == 10
    assert params.limit == 10
    assert PageMeta.from_params(params=params, total=25).model_dump() == {
        "page": 2,
        "size": 10,
        "total": 25,
        "total_pages": 3,
        "has_next": True,
        "has_previous": True,
    }


def test_sort_parser_supports_multiple_fields_and_validation() -> None:
    sorting = parse_sort_expression("-created_at,name").validate_allowed_fields(
        {"created_at", "name"}
    )

    assert sorting.criteria[0].field == "created_at"
    assert sorting.criteria[0].direction is SortDirection.DESC
    assert sorting.criteria[1].field == "name"
    assert sorting.criteria[1].direction is SortDirection.ASC


def test_sort_parser_rejects_unsupported_fields() -> None:
    with pytest.raises(AppException) as exc_info:
        parse_sort_expression("unknown").validate_allowed_fields({"name"})

    assert exc_info.value.code == ErrorCode.INVALID_SORT


def test_filter_parser_supports_operators_and_reserved_params() -> None:
    filtering = parse_filter_params(
        {
            "page": ["1"],
            "name__contains": ["math"],
            "status__in": ["active,pending"],
            "deleted_at__is_null": ["true"],
        }
    ).validate_allowed_fields({"name", "status", "deleted_at"})

    assert filtering.criteria[0].field == "name"
    assert filtering.criteria[0].operator is FilterOperator.CONTAINS
    assert filtering.criteria[1].value == ["active", "pending"]
    assert filtering.criteria[2].value is True


def test_uuid_helpers_parse_and_validate_values() -> None:
    value = uuid4()

    assert parse_uuid(str(value)) == value
    assert is_uuid(str(value))
    assert not is_uuid("not-a-uuid")

    with pytest.raises(AppException):
        parse_uuid("not-a-uuid")


def test_date_helpers_normalize_iso_datetimes_to_utc() -> None:
    parsed = parse_iso_datetime("2026-07-12T01:02:03Z")

    assert parsed.tzinfo is not None
    assert parsed.isoformat() == "2026-07-12T01:02:03+00:00"
    assert utc_now().tzinfo is not None


def test_validation_helpers_normalize_and_reject_invalid_values() -> None:
    assert normalize_email(" USER@Example.COM ") == "user@example.com"
    assert ensure_not_blank(" value ", field_name="name") == "value"
    ensure_allowed_fields({"name": "Ada"}, allowed_fields={"name"})

    with pytest.raises(AppException):
        ensure_not_blank(" ", field_name="name")

    with pytest.raises(AppException):
        ensure_allowed_fields({"unknown": True}, allowed_fields={"name"})


def test_uuid_helpers_accept_uuid_objects() -> None:
    assert isinstance(parse_uuid(uuid4()), UUID)
