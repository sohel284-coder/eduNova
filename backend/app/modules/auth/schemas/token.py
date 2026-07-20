from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from .user import UserResponse


class TokenResponse(BaseModel):
    """JWT token information."""

    model_config = ConfigDict(from_attributes=True)

    access_token: str = Field(..., description="JWT access token.")
    refresh_token: str = Field(..., description="JWT refresh token.")
    token_type: Literal["Bearer"] = Field(default="Bearer", description="Authentication scheme.")
    expires_in: int = Field(..., description="Access token lifetime in seconds.")


class RefreshRequest(BaseModel):
    """Request payload for refreshing access tokens."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    refresh_token: str = Field(..., min_length=1, description="JWT refresh token.")


class LoginResponse(BaseModel):
    """Authentication response containing tokens and public user data."""

    model_config = ConfigDict(from_attributes=True)

    token: TokenResponse
    user: UserResponse


class RefreshResponse(BaseModel):
    """Response payload for a refreshed access token."""

    model_config = ConfigDict(from_attributes=True)

    access_token: str = Field(..., description="JWT access token.")
    expires_in: int = Field(..., description="Access token lifetime in seconds.")