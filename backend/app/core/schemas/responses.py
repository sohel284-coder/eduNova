from pydantic import Field

from app.core.schemas.base import BaseSchema


class MessageResponse(BaseSchema):
    """
    Generic message response.
    """

    message: str = Field(...)


class SuccessResponse(MessageResponse):
    """
    Generic success response.
    """

    success: bool = True


class ErrorResponse(BaseSchema):
    """
    Standard error response.
    """

    detail: str