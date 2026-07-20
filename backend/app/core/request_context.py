from __future__ import annotations

from contextvars import ContextVar

from pydantic import BaseModel, Field

REQUEST_ID_HEADER = "x-request-id"
CORRELATION_ID_HEADER = "x-correlation-id"


class RequestContext(BaseModel):
    """Cross-cutting request context used for tracing and logging."""

    request_id: str = Field(min_length=1)
    trace_id: str = Field(min_length=1)
    correlation_id: str | None = None


request_id_context: ContextVar[str | None] = ContextVar("request_id", default=None)
request_context: ContextVar[RequestContext | None] = ContextVar("request_context", default=None)


def get_request_id() -> str | None:
    return request_id_context.get()


def get_request_context() -> RequestContext | None:
    return request_context.get()
