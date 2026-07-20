from __future__ import annotations

from typing import Protocol


class StorageProvider(Protocol):
    def write_bytes(self, key: str, content: bytes) -> str:
        """Persist bytes and return the storage key."""
        ...

    def read_bytes(self, key: str) -> bytes:
        """Read bytes by storage key."""
        ...

    def delete(self, key: str) -> None:
        """Delete bytes by storage key."""
        ...

    def exists(self, key: str) -> bool:
        """Return whether a storage key exists."""
        ...
