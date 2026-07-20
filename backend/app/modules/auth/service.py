from __future__ import annotations

import logging
from datetime import UTC, datetime, timedelta
from uuid import UUID

from app.core.config import get_settings
from app.exceptions.base import AppException
from app.modules.auth.models import RefreshToken, User
from app.modules.auth.repositories import RefreshTokenRepository, UserRepository
from app.modules.auth.schemas import (
    LoginRequest,
    LoginResponse,
    RefreshRequest,
    RefreshResponse,
    TokenResponse,
    UserResponse,
)
from app.modules.auth.security import (
    TokenType,
    create_access_token,
    create_refresh_token,
    hash_refresh_token,
    verify_password,
)

logger = logging.getLogger(__name__)
settings = get_settings()
ACCESS_TOKEN_TTL_SECONDS = settings.access_token_expire_minutes * 60
REFRESH_TOKEN_TTL_DAYS = settings.refresh_token_expire_days


class InvalidCredentialsError(AppException):
    def __init__(self, message: str = "Invalid credentials") -> None:
        super().__init__(message, status_code=401, code="INVALID_CREDENTIALS")


class InactiveUserError(AppException):
    def __init__(self, message: str = "User account is inactive") -> None:
        super().__init__(message, status_code=403, code="INACTIVE_USER")


class InvalidTokenError(AppException):
    def __init__(self, message: str = "Invalid token") -> None:
        super().__init__(message, status_code=401, code="INVALID_TOKEN")


class ExpiredTokenError(AppException):
    def __init__(self, message: str = "Token has expired") -> None:
        super().__init__(message, status_code=401, code="EXPIRED_TOKEN")


class RefreshTokenRevokedError(AppException):
    def __init__(self, message: str = "Refresh token has been revoked") -> None:
        super().__init__(message, status_code=401, code="REFRESH_TOKEN_REVOKED")


class UserNotFoundError(AppException):
    def __init__(self, message: str = "User not found") -> None:
        super().__init__(message, status_code=404, code="USER_NOT_FOUND")


class AuthenticationService:
    """Authentication workflows; repositories remain limited to persistence."""

    def __init__(
        self,
        user_repository: UserRepository,
        refresh_token_repository: RefreshTokenRepository,
    ) -> None:
        self.user_repository = user_repository
        self.refresh_token_repository = refresh_token_repository

    async def login(self, request: LoginRequest) -> LoginResponse:
        user = await self.user_repository.get_by_email(str(request.email).lower())
        if user is None or not verify_password(request.password, user.password_hash):
            raise InvalidCredentialsError()
        if not user.is_active:
            raise InactiveUserError()

        refresh_token = create_refresh_token(user.id)
        await self._create_refresh_token_record(user.id, hash_refresh_token(refresh_token))
        await self.user_repository.update_last_login(user)
        await self.user_repository.db.commit()
        return LoginResponse(
            token=TokenResponse(
                access_token=create_access_token(user.id),
                refresh_token=refresh_token,
                token_type="Bearer",
                expires_in=ACCESS_TOKEN_TTL_SECONDS,
            ),
            user=self._to_user_response(user),
        )

    async def refresh(self, request: RefreshRequest) -> RefreshResponse:
        payload = self._decode_refresh_token(request.refresh_token)
        stored_token = await self.refresh_token_repository.get_by_token_hash(
            hash_refresh_token(request.refresh_token)
        )
        if stored_token is None:
            raise InvalidTokenError()
        if stored_token.revoked_at is not None:
            raise RefreshTokenRevokedError()
        if stored_token.expires_at < datetime.now(UTC):
            raise ExpiredTokenError()
        try:
            user_id = UUID(str(payload["sub"]))
        except ValueError as exc:
            raise InvalidTokenError() from exc
        user = await self.user_repository.get_by_id(user_id)
        if user is None:
            raise InvalidTokenError()
        if not user.is_active:
            raise InactiveUserError()
        return RefreshResponse(
            access_token=create_access_token(user_id),
            expires_in=ACCESS_TOKEN_TTL_SECONDS,
        )

    async def logout(self, refresh_token: str) -> None:
        self._decode_refresh_token(refresh_token)
        stored_token = await self.refresh_token_repository.get_by_token_hash(
            hash_refresh_token(refresh_token)
        )
        if stored_token is None:
            raise InvalidTokenError()
        await self.refresh_token_repository.revoke(stored_token)
        await self.refresh_token_repository.db.commit()

    async def get_current_user(self, user_id: UUID) -> UserResponse:
        user = await self.user_repository.get_by_id(user_id)
        if user is None:
            raise UserNotFoundError()
        return self._to_user_response(user)

    async def _create_refresh_token_record(self, user_id: UUID, token_hash: str) -> RefreshToken:
        return await self.refresh_token_repository.create(
            RefreshToken(
                user_id=user_id,
                token_hash=token_hash,
                expires_at=datetime.now(UTC) + timedelta(days=REFRESH_TOKEN_TTL_DAYS),
                revoked_at=None,
            )
        )

    def _decode_refresh_token(self, token: str) -> dict[str, object]:
        from app.modules.auth.security import decode_token
        try:
            payload = decode_token(token)
        except ValueError as exc:
            raise InvalidTokenError() from exc
        if payload.get("type") != TokenType.REFRESH.value or payload.get("exp") is None:
            raise InvalidTokenError()
        if datetime.now(UTC).timestamp() >= int(payload["exp"]):
            raise ExpiredTokenError()
        return payload

    @staticmethod
    def _to_user_response(user: User) -> UserResponse:
        return UserResponse(
            id=user.id,
            email=user.email,
            first_name=user.first_name,
            last_name=user.last_name,
            phone=user.phone,
            roles=[role.name for role in user.roles],
            permissions=sorted(
                {permission.name for role in user.roles for permission in role.permissions}
            ),
            is_active=user.is_active,
            is_verified=user.is_verified,
        )
