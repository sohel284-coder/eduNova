"""
Central model registry.

Importing this module guarantees every SQLAlchemy model is registered on
Base.metadata. Anything that needs full metadata (Alembic, tests, seed
scripts) should import this module rather than importing individual models.
"""

from app.modules.auth.models.permission import Permission
from app.modules.auth.models.refresh_token import RefreshToken
from app.modules.auth.models.role import Role
from app.modules.auth.models.role_permission import RolePermission
from app.modules.auth.models.user import User
from app.modules.auth.models.user_role import UserRole

__all__ = [
    "Permission",
    "RefreshToken",
    "Role",
    "RolePermission",
    "User",
    "UserRole",
]
