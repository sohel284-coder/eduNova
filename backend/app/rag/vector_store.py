from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from typing import Protocol


@dataclass(frozen=True, slots=True)
class VectorDocument:
    id: str
    embedding: Sequence[float]
    metadata: Mapping[str, object] = field(default_factory=dict)


@dataclass(frozen=True, slots=True)
class VectorSearchResult:
    id: str
    score: float
    metadata: Mapping[str, object] = field(default_factory=dict)


class VectorStore(Protocol):
    def add(self, documents: Sequence[VectorDocument]) -> None:
        """Add vector documents to the store."""
        ...

    def search(
        self,
        embedding: Sequence[float],
        *,
        limit: int = 10,
    ) -> Sequence[VectorSearchResult]:
        """Search by embedding."""
        ...

    def delete(self, ids: Sequence[str]) -> None:
        """Delete vectors by id."""
        ...
