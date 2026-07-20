"""Database foundation package."""

from app.db.base import Base
from app.db.models import BaseModel


__all__ = [
    "Base",
    "BaseModel",
]