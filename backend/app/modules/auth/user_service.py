from __future__ import annotations

from uuid import UUID

from app.exceptions.base import AppException
from app.modules.auth.models import RoleName, User
from app.modules.auth.repositories import RefreshTokenRepository, RoleRepository, UserRepository
from app.modules.auth.schemas.user import (
    OwnProfileUpdate,
    PasswordResetRequest,
    UserCreate,
    UserResponse,
    UserStatusUpdate,
    UserUpdate,
)
from app.modules.auth.security import hash_password
from app.modules.auth.service import UserNotFoundError
from app.schemas.pagination import Page, PageMeta, PaginationParams


class DuplicateUserEmailError(AppException):
    def __init__(self) -> None:
        super().__init__("A user with this email already exists", status_code=409, code="DUPLICATE_USER_EMAIL")


class InvalidRoleError(AppException):
    def __init__(self) -> None:
        super().__init__("The requested role is not configured", status_code=400, code="INVALID_ROLE")


class ProtectedUserError(AppException):
    def __init__(self) -> None:
        super().__init__("Super admin accounts are managed through bootstrap only", status_code=403, code="PROTECTED_USER")


class UserManagementService:
    """User-management rules; authorization is enforced by permission dependencies."""

    def __init__(
        self,
        repository: UserRepository,
        role_repository: RoleRepository,
        refresh_token_repository: RefreshTokenRepository,
    ) -> None:
        self.repository = repository
        self.role_repository = role_repository
        self.refresh_token_repository = refresh_token_repository

    async def create_user(self, payload: UserCreate) -> UserResponse:
        self._ensure_managed_role(payload.role)
        email = str(payload.email).lower()
        if await self.repository.get_by_email(email):
            raise DuplicateUserEmailError()
        role = await self.role_repository.get_by_name(payload.role)
        if role is None:
            raise InvalidRoleError()
        user = User(
            email=email,
            password_hash=hash_password(payload.password),
            first_name=payload.first_name,
            last_name=payload.last_name,
            phone=payload.phone,
            roles=[role],
            is_active=True,
            is_verified=True,
        )
        await self.repository.create(user)
        await self.repository.db.commit()
        return self._to_response(user)

    async def get_user(self, user_id: UUID) -> UserResponse:
        return self._to_response(await self._get_user(user_id))

    async def list_users(
        self,
        pagination: PaginationParams,
        *,
        search: str | None,
        role: RoleName | None,
        is_active: bool | None,
    ) -> Page[UserResponse]:
        users, total = await self.repository.list_users(
            offset=pagination.offset,
            limit=pagination.limit,
            search=search,
            role=role,
            is_active=is_active,
        )
        return Page(
            items=[self._to_response(user) for user in users],
            pagination=PageMeta.from_params(params=pagination, total=total),
        )

    async def update_user(self, user_id: UUID, payload: UserUpdate) -> UserResponse:
        user = await self._get_user(user_id)
        self._ensure_not_super_admin(user)
        changes = payload.model_dump(exclude_unset=True)
        if "role" in changes:
            role_name = changes.pop("role")
            self._ensure_managed_role(role_name)
            role = await self.role_repository.get_by_name(role_name)
            if role is None:
                raise InvalidRoleError()
            user.roles = [role]
        if "email" in changes:
            email = str(changes["email"]).lower()
            existing = await self.repository.get_by_email(email)
            if existing is not None and existing.id != user.id:
                raise DuplicateUserEmailError()
            changes["email"] = email
        for field, value in changes.items():
            setattr(user, field, value)
        await self.repository.update(user)
        await self.repository.db.commit()
        return self._to_response(user)

    async def update_status(self, user_id: UUID, payload: UserStatusUpdate) -> UserResponse:
        user = await self._get_user(user_id)
        self._ensure_not_super_admin(user)
        user.is_active = payload.is_active
        await self.repository.update(user)
        if not user.is_active:
            await self.refresh_token_repository.revoke_all_for_user(user.id)
        await self.repository.db.commit()
        return self._to_response(user)

    async def reset_password(self, user_id: UUID, payload: PasswordResetRequest) -> None:
        user = await self._get_user(user_id)
        self._ensure_not_super_admin(user)
        user.password_hash = hash_password(payload.new_password)
        await self.repository.update(user)
        await self.refresh_token_repository.revoke_all_for_user(user.id)
        await self.repository.db.commit()

    async def update_own_profile(self, user_id: UUID, payload: OwnProfileUpdate) -> UserResponse:
        user = await self._get_user(user_id)
        for field, value in payload.model_dump(exclude_unset=True).items():
            setattr(user, field, value)
        await self.repository.update(user)
        await self.repository.db.commit()
        return self._to_response(user)

    async def _get_user(self, user_id: UUID) -> User:
        user = await self.repository.get_by_id(user_id)
        if user is None:
            raise UserNotFoundError()
        return user

    @staticmethod
    def _ensure_managed_role(role: RoleName) -> None:
        if role is RoleName.SUPER_ADMIN:
            raise ProtectedUserError()

    @staticmethod
    def _ensure_not_super_admin(user: User) -> None:
        if any(role.name is RoleName.SUPER_ADMIN for role in user.roles):
            raise ProtectedUserError()

    @staticmethod
    def _to_response(user: User) -> UserResponse:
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
