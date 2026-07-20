from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any
from uuid import UUID

from sqlalchemy import Select, func, select
from sqlalchemy.orm import InstrumentedAttribute, Session

from app.db.base import Base
from app.schemas.filtering import FilteringParams, FilterOperator
from app.schemas.pagination import PaginationParams
from app.schemas.sorting import SortDirection, SortingParams
from app.utils.date_utils import utc_now


class BaseRepository[ModelT: Base]:
    """Reusable SQLAlchemy repository for module repositories.

    Repositories own database access. They do not commit transactions; services or
    request-level units of work decide transaction boundaries.
    """

    def __init__(self, session: Session, model: type[ModelT]) -> None:
        self.session = session
        self.model = model

    def get(self, entity_id: UUID) -> ModelT | None:
        return self.session.get(self.model, entity_id)

    def list(
        self,
        *,
        pagination: PaginationParams | None = None,
        sorting: SortingParams | None = None,
        filtering: FilteringParams | None = None,
    ) -> Sequence[ModelT]:
        statement = self._apply_query_options(
            select(self.model),
            sorting=sorting,
            filtering=filtering,
        )

        if pagination is not None:
            statement = statement.offset(pagination.offset).limit(pagination.limit)

        return self.session.scalars(statement).all()

    def count(self, *, filtering: FilteringParams | None = None) -> int:
        statement = select(func.count()).select_from(self.model)
        statement = self._apply_filters(statement, filtering)
        return int(self.session.scalar(statement) or 0)

    def exists(self, entity_id: UUID) -> bool:
        return self.get(entity_id) is not None

    def add(self, entity: ModelT) -> ModelT:
        self.session.add(entity)
        self.session.flush()
        self.session.refresh(entity)
        return entity

    def update(self, entity: ModelT, values: Mapping[str, Any]) -> ModelT:
        for field, value in values.items():
            if hasattr(entity, field):
                setattr(entity, field, value)
        self.session.add(entity)
        self.session.flush()
        self.session.refresh(entity)
        return entity

    def delete(self, entity: ModelT) -> None:
        """Delete an entity.

        If a model defines `deleted_at`, soft delete is used automatically. This
        supports the ADR without forcing infrastructure tables into the project.
        """

        if hasattr(entity, "deleted_at"):
            setattr(entity, "deleted_at", utc_now())  # noqa: B010
            self.session.add(entity)
            self.session.flush()
            return

        self.session.delete(entity)
        self.session.flush()

    def _apply_query_options(
        self,
        statement: Select[tuple[ModelT]],
        *,
        sorting: SortingParams | None,
        filtering: FilteringParams | None,
    ) -> Select[tuple[ModelT]]:
        statement = self._apply_filters(statement, filtering)
        return self._apply_sorting(statement, sorting)

    def _apply_filters(
        self,
        statement: Select[Any],
        filtering: FilteringParams | None,
    ) -> Select[Any]:
        if filtering is None:
            return statement

        for criterion in filtering.criteria:
            column = self._column(criterion.field)
            value = criterion.value

            if criterion.operator is FilterOperator.EQ:
                statement = statement.where(column == value)
            elif criterion.operator is FilterOperator.NE:
                statement = statement.where(column != value)
            elif criterion.operator is FilterOperator.LT:
                statement = statement.where(column < value)
            elif criterion.operator is FilterOperator.LTE:
                statement = statement.where(column <= value)
            elif criterion.operator is FilterOperator.GT:
                statement = statement.where(column > value)
            elif criterion.operator is FilterOperator.GTE:
                statement = statement.where(column >= value)
            elif criterion.operator is FilterOperator.IN:
                values = value if isinstance(value, list) else []
                statement = statement.where(column.in_(values))
            elif criterion.operator is FilterOperator.CONTAINS:
                statement = statement.where(column.ilike(f"%{value}%"))
            elif criterion.operator is FilterOperator.STARTS_WITH:
                statement = statement.where(column.ilike(f"{value}%"))
            elif criterion.operator is FilterOperator.ENDS_WITH:
                statement = statement.where(column.ilike(f"%{value}"))
            elif criterion.operator is FilterOperator.IS_NULL:
                statement = statement.where(column.is_(None) if value else column.is_not(None))

        return statement

    def _apply_sorting(
        self,
        statement: Select[tuple[ModelT]],
        sorting: SortingParams | None,
    ) -> Select[tuple[ModelT]]:
        if sorting is None:
            return statement

        for criterion in sorting.criteria:
            column = self._column(criterion.field)
            order_by = column.desc() if criterion.direction is SortDirection.DESC else column.asc()
            statement = statement.order_by(order_by)

        return statement

    def _column(self, field: str) -> InstrumentedAttribute[Any]:
        column = getattr(self.model, field, None)
        if not isinstance(column, InstrumentedAttribute):
            raise ValueError(f"Unknown model field: {field}")
        return column
