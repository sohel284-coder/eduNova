from __future__ import annotations

from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import Select, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.modules.auth.models import Role, RoleName, User


class UserRepository:
    """Database operations for users and their authorization relationships."""

    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def get_by_id(self, user_id: UUID) -> User | None:
        statement = self._with_roles(select(User)).where(User.id == user_id)
        return await self.db.scalar(statement)

    async def get_by_email(self, email: str) -> User | None:
        statement = self._with_roles(select(User)).where(User.email == email)
        return await self.db.scalar(statement)

    async def create(self, user: User) -> User:
        self.db.add(user)
        await self.db.flush()
        await self.db.refresh(user, attribute_names=["roles"])
        return user

    async def update(self, user: User) -> User:
        self.db.add(user)
        await self.db.flush()
        await self.db.refresh(user, attribute_names=["roles"])
        return user

    async def update_last_login(self, user: User) -> User:
        user.last_login_at = datetime.now(UTC)
        return await self.update(user)

    async def list_users(
        self,
        *,
        offset: int,
        limit: int,
        search: str | None = None,
        role: RoleName | None = None,
        is_active: bool | None = None,
    ) -> tuple[list[User], int]:
        filters = []
        if search:
            term = f"%{search.strip()}%"
            filters.append(
                or_(User.email.ilike(term), User.first_name.ilike(term), User.last_name.ilike(term))
            )
        if role is not None:
            filters.append(User.roles.any(Role.name == role))
        if is_active is not None:
            filters.append(User.is_active == is_active)
        statement = self._with_roles(select(User)).where(*filters).order_by(User.created_at.desc())
        total = await self.db.scalar(select(func.count()).select_from(User).where(*filters))
        users = (await self.db.scalars(statement.offset(offset).limit(limit))).unique().all()
        return list(users), int(total or 0)

    @staticmethod
    def _with_roles(statement: Select[tuple[User]]) -> Select[tuple[User]]:
        return statement.options(selectinload(User.roles).selectinload(Role.permissions))
