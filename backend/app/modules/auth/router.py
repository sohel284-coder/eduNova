from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, status

from app.modules.auth.dependencies import get_authentication_service, get_current_active_user
from app.modules.auth.schemas import LoginRequest, LoginResponse, RefreshRequest, RefreshResponse, UserResponse
from app.modules.auth.service import AuthenticationService
from app.schemas.responses import APIResponse, success_response

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/login", response_model=APIResponse[LoginResponse], status_code=status.HTTP_200_OK)
async def login(request: LoginRequest, auth_service: Annotated[AuthenticationService, Depends(get_authentication_service)]) -> APIResponse[LoginResponse]:
    return success_response(await auth_service.login(request), message="Login successful")


@router.post("/refresh", response_model=APIResponse[RefreshResponse], status_code=status.HTTP_200_OK)
async def refresh(request: RefreshRequest, auth_service: Annotated[AuthenticationService, Depends(get_authentication_service)]) -> APIResponse[RefreshResponse]:
    return success_response(await auth_service.refresh(request), message="Token refreshed successfully")


@router.post("/logout", response_model=APIResponse[None], status_code=status.HTTP_200_OK)
async def logout(request: RefreshRequest, auth_service: Annotated[AuthenticationService, Depends(get_authentication_service)], _: Annotated[UserResponse, Depends(get_current_active_user)]) -> APIResponse[None]:
    await auth_service.logout(request.refresh_token)
    return success_response(None, message="Logout successful")
