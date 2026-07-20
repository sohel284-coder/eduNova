from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any
from uuid import UUID

from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.error_codes import ErrorCode
from app.db.base import Base
from app.exceptions.base import AppException
from app.repositories.base import BaseRepository
from app.schemas.filtering import FilteringParams
from app.schemas.pagination import PaginationParams
from app.schemas.sorting import SortingParams


class BaseService[
    ModelT: Base,
    CreateT: BaseModel | Mapping[str, Any],
    UpdateT: BaseModel | Mapping[str, Any],
]:
    """Reusable service base for future business modules."""

    def __init__(self, repository: BaseRepository[ModelT], session: Session) -> None:
        self.repository = repository
        self.session = session

    def get(self, entity_id: UUID) -> ModelT:
        entity = self.repository.get(entity_id)
        if entity is None:
            raise AppException(
                "Resource not found.",
                status_code=404,
                code=ErrorCode.NOT_FOUND,
            )
        return entity

    def list(
        self,
        *,
        pagination: PaginationParams | None = None,
        sorting: SortingParams | None = None,
        filtering: FilteringParams | None = None,
    ) -> Sequence[ModelT]:
        return self.repository.list(
            pagination=pagination,
            sorting=sorting,
            filtering=filtering,
        )

    def count(self, *, filtering: FilteringParams | None = None) -> int:
        return self.repository.count(filtering=filtering)

    def create(self, entity: ModelT) -> ModelT:
        try:
            created = self.repository.add(entity)
            self.session.commit()
            return created
        except Exception:
            self.session.rollback()
            raise

    def update(self, entity_id: UUID, payload: UpdateT) -> ModelT:
        entity = self.get(entity_id)
        values = self._payload_to_dict(payload, exclude_unset=True)
        try:
            updated = self.repository.update(entity, values)
            self.session.commit()
            return updated
        except Exception:
            self.session.rollback()
            raise

    def delete(self, entity_id: UUID) -> None:
        entity = self.get(entity_id)
        try:
            self.repository.delete(entity)
            self.session.commit()
        except Exception:
            self.session.rollback()
            raise

    def _payload_to_dict(
        self,
        payload: BaseModel | Mapping[str, Any],
        *,
        exclude_unset: bool,
    ) -> dict[str, Any]:
        if isinstance(payload, BaseModel):
            return payload.model_dump(exclude_unset=exclude_unset)
        return dict(payload)
