from __future__ import annotations

from typing import cast
from uuid import uuid4

from starlette.datastructures import MutableHeaders
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from app.core.request_context import (
    CORRELATION_ID_HEADER,
    REQUEST_ID_HEADER,
    RequestContext,
    request_context,
    request_id_context,
)


class RequestIDMiddleware:
    header_name = REQUEST_ID_HEADER

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        request_id = self._header_from_scope(scope, REQUEST_ID_HEADER) or str(uuid4())
        correlation_id = self._header_from_scope(scope, CORRELATION_ID_HEADER)
        current_context = RequestContext(
            request_id=request_id,
            trace_id=request_id,
            correlation_id=correlation_id,
        )

        request_id_token = request_id_context.set(request_id)
        request_context_token = request_context.set(current_context)

        async def send_with_request_id(message: Message) -> None:
            if message["type"] == "http.response.start":
                headers = MutableHeaders(scope=message)
                headers["X-Request-ID"] = request_id
            await send(message)

        try:
            await self.app(scope, receive, send_with_request_id)
        finally:
            request_context.reset(request_context_token)
            request_id_context.reset(request_id_token)

    def _header_from_scope(self, scope: Scope, header_name: str) -> str | None:
        headers = cast(list[tuple[bytes, bytes]], scope["headers"])
        expected_name = header_name.encode()
        for name, value in headers:
            if name == expected_name:
                return value.decode()
        return None
