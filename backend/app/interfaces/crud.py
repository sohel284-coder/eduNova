from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any, Protocol, TypeVar

from app.schemas.filtering import FilteringParams
from app.schemas.pagination import PaginationParams
from app.schemas.sorting import SortingParams

ModelT = TypeVar("ModelT")
ModelT_co = TypeVar("ModelT_co", covariant=True)
IdT_contra = TypeVar("IdT_contra", contravariant=True)


class ReadRepository(Protocol[ModelT_co, IdT_contra]):
    def get(self, entity_id: IdT_contra) -> ModelT_co | None: ...

    def list(
        self,
        *,
        pagination: PaginationParams | None = None,
        sorting: SortingParams | None = None,
        filtering: FilteringParams | None = None,
    ) -> Sequence[ModelT_co]: ...

    def count(self, *, filtering: FilteringParams | None = None) -> int: ...


class CRUDRepository(ReadRepository[ModelT, IdT_contra], Protocol[ModelT, IdT_contra]):
    def add(self, entity: ModelT) -> ModelT: ...

    def update(self, entity: ModelT, values: Mapping[str, Any]) -> ModelT: ...

    def delete(self, entity: ModelT) -> None: ...


class CRUDService(Protocol[ModelT_co, IdT_contra]):
    def get(self, entity_id: IdT_contra) -> ModelT_co: ...

    def list(
        self,
        *,
        pagination: PaginationParams | None = None,
        sorting: SortingParams | None = None,
        filtering: FilteringParams | None = None,
    ) -> Sequence[ModelT_co]: ...

    def count(self, *, filtering: FilteringParams | None = None) -> int: ...
