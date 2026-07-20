from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.modules.auth.models import Role, RoleName


class RoleRepository:
    """Database operations for roles and permission grants."""

    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def get_by_name(self, name: RoleName) -> Role | None:
        statement = select(Role).options(selectinload(Role.permissions)).where(Role.name == name)
        return await self.db.scalar(statement)
