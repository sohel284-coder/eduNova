from __future__ import annotations

from collections.abc import Callable
from typing import Annotated
from uuid import UUID

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.api.dependencies import DBSessionDep
from app.exceptions.base import AppException
from app.modules.auth.repositories import (
    RefreshTokenRepository,
    RoleRepository,
    UserRepository,
)
from app.modules.auth.schemas import UserResponse
from app.modules.auth.security import TokenType, decode_token
from app.modules.auth.service import (
    AuthenticationService,
    InactiveUserError,
    InvalidTokenError,
)
from app.modules.auth.user_service import UserManagementService

# HTTP Bearer Security
security = HTTPBearer()


def get_authentication_service(db: DBSessionDep) -> AuthenticationService:
    return AuthenticationService(
        UserRepository(db),
        RefreshTokenRepository(db),
    )


def get_user_management_service(db: DBSessionDep) -> UserManagementService:
    return UserManagementService(
        UserRepository(db),
        RoleRepository(db),
        RefreshTokenRepository(db),
    )


async def get_current_user(
    credentials: Annotated[
        HTTPAuthorizationCredentials,
        Depends(security),
    ],
    auth_service: Annotated[
        AuthenticationService,
        Depends(get_authentication_service),
    ],
) -> UserResponse:
    try:
        # Extract JWT from Authorization header
        token = credentials.credentials

        # Decode JWT
        payload = decode_token(token)

        # Ensure this is an access token
        if payload.get("type") != TokenType.ACCESS.value:
            raise InvalidTokenError()

        # Get user id from JWT
        subject = payload.get("sub")
        if not isinstance(subject, str):
            raise InvalidTokenError()

        # Load authenticated user
        return await auth_service.get_current_user(UUID(subject))

    except ValueError as exc:
        raise InvalidTokenError() from exc


async def get_current_active_user(
    user: Annotated[
        UserResponse,
        Depends(get_current_user),
    ],
) -> UserResponse:
    if not user.is_active:
        raise InactiveUserError()

    return user


def require_permission(permission: str) -> Callable[..., UserResponse]:
    """Require a capability granted through the caller's assigned roles."""

    async def dependency(
        user: Annotated[
            UserResponse,
            Depends(get_current_active_user),
        ],
    ) -> UserResponse:
        if permission not in user.permissions:
            raise AppException(
                message="You do not have permission to perform this action",
                status_code=403,
                code="FORBIDDEN",
            )

        return user

    return dependency