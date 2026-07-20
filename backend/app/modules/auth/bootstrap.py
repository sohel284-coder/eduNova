from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.modules.auth.models import Permission, Role, RoleName

ROLE_PERMISSIONS: dict[RoleName, set[str]] = {
    RoleName.SUPER_ADMIN: {
        "profile.read", "profile.update", "user.create", "user.read", "user.update",
        "user.status.update", "user.password.reset",
    },
    RoleName.TEACHER: {"profile.read", "profile.update"},
    RoleName.STUDENT: {"profile.read", "profile.update"},
}


async def seed_authorization(session: AsyncSession) -> None:
    """Create the fixed MVP roles and permission grants if absent."""
    permission_names = set().union(*ROLE_PERMISSIONS.values())
    existing_permissions = {
        permission.name: permission
        for permission in (
            await session.scalars(select(Permission).where(Permission.name.in_(permission_names)))
        ).all()
    }
    for permission_name in permission_names - existing_permissions.keys():
        permission = Permission(name=permission_name)
        session.add(permission)
        existing_permissions[permission_name] = permission
    await session.flush()

    existing_roles = {
        role.name: role
        for role in (
            await session.scalars(select(Role).options(selectinload(Role.permissions)))
        ).all()
    }
    for role_name, permissions in ROLE_PERMISSIONS.items():
        role = existing_roles.get(role_name)
        if role is None:
            role = Role(name=role_name, is_system=True)
            session.add(role)
            existing_roles[role_name] = role
        assigned = {permission.name for permission in role.permissions}
        role.permissions.extend(existing_permissions[name] for name in permissions - assigned)
    await session.flush()
