from __future__ import annotations

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status

from app.api.dependencies import PaginationDep
from app.modules.auth.dependencies import (
    get_user_management_service,
    require_permission,
)
from app.modules.auth.models import RoleName
from app.modules.auth.schemas import UserResponse
from app.modules.auth.schemas.user import (
    OwnProfileUpdate,
    PasswordResetRequest,
    UserCreate,
    UserStatusUpdate,
    UserUpdate,
)
from app.modules.auth.user_service import UserManagementService
from app.schemas.pagination import Page
from app.schemas.responses import APIResponse, success_response

router = APIRouter(tags=["Users"])
UserCreateDep = Annotated[UserResponse, Depends(require_permission("user.create"))]
UserReadDep = Annotated[UserResponse, Depends(require_permission("user.read"))]
UserUpdateDep = Annotated[UserResponse, Depends(require_permission("user.update"))]
UserStatusDep = Annotated[UserResponse, Depends(require_permission("user.status.update"))]
PasswordResetDep = Annotated[UserResponse, Depends(require_permission("user.password.reset"))]
UserServiceDep = Annotated[UserManagementService, Depends(get_user_management_service)]


@router.get("/me", response_model=APIResponse[UserResponse])
async def get_me(
    user: Annotated[UserResponse, Depends(require_permission("profile.read"))],
) -> APIResponse[UserResponse]:
    return success_response(user, message="User profile fetched successfully")


@router.patch("/me", response_model=APIResponse[UserResponse])
async def update_me(
    payload: OwnProfileUpdate,
    user: Annotated[UserResponse, Depends(require_permission("profile.update"))],
    service: UserServiceDep,
) -> APIResponse[UserResponse]:
    result = await service.update_own_profile(user.id, payload)
    return success_response(result, message="User profile updated successfully")


@router.post(
    "/users",
    response_model=APIResponse[UserResponse],
    status_code=status.HTTP_201_CREATED,
)
async def create_user(
    payload: UserCreate,
    _: UserCreateDep,
    service: UserServiceDep,
) -> APIResponse[UserResponse]:
    return success_response(await service.create_user(payload), message="User created successfully")


@router.get("/users", response_model=APIResponse[Page[UserResponse]])
async def list_users(
    _: UserReadDep,
    service: UserServiceDep,
    pagination: PaginationDep,
    search: str | None = Query(default=None, max_length=255),
    role: RoleName | None = None,
    is_active: bool | None = None,
) -> APIResponse[Page[UserResponse]]:
    result = await service.list_users(
        pagination,
        search=search,
        role=role,
        is_active=is_active,
    )
    return success_response(result, message="Users fetched successfully")


@router.get("/users/{user_id}", response_model=APIResponse[UserResponse])
async def get_user(
    user_id: UUID,
    _: UserReadDep,
    service: UserServiceDep,
) -> APIResponse[UserResponse]:
    return success_response(await service.get_user(user_id), message="User fetched successfully")


@router.patch("/users/{user_id}", response_model=APIResponse[UserResponse])
async def update_user(
    user_id: UUID,
    payload: UserUpdate,
    _: UserUpdateDep,
    service: UserServiceDep,
) -> APIResponse[UserResponse]:
    result = await service.update_user(user_id, payload)
    return success_response(result, message="User updated successfully")


@router.patch("/users/{user_id}/status", response_model=APIResponse[UserResponse])
async def update_user_status(
    user_id: UUID,
    payload: UserStatusUpdate,
    _: UserStatusDep,
    service: UserServiceDep,
) -> APIResponse[UserResponse]:
    result = await service.update_status(user_id, payload)
    return success_response(result, message="User status updated successfully")


@router.post("/users/{user_id}/reset-password", response_model=APIResponse[None])
async def reset_password(
    user_id: UUID,
    payload: PasswordResetRequest,
    _: PasswordResetDep,
    service: UserServiceDep,
) -> APIResponse[None]:
    await service.reset_password(user_id, payload)
    return success_response(None, message="Password reset successfully")
