from __future__ import annotations

from typing import Any

from app.core.error_codes import ErrorCode


class AppException(Exception):
    def __init__(
        self,
        message: str,
        *,
        status_code: int = 500,
        code: str | ErrorCode = ErrorCode.APPLICATION_ERROR,
        details: Any | None = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.code = str(code)
        self.details = details
