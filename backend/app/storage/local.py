from __future__ import annotations

from pathlib import Path

from app.core.config import get_settings


class LocalStorage:
    def __init__(self, root: str | Path | None = None) -> None:
        settings = get_settings()
        self.root = Path(root or settings.local_storage_root).resolve()
        self.root.mkdir(parents=True, exist_ok=True)

    def write_bytes(self, key: str, content: bytes) -> str:
        path = self._resolve_key(key)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
        return key

    def read_bytes(self, key: str) -> bytes:
        return self._resolve_key(key).read_bytes()

    def delete(self, key: str) -> None:
        path = self._resolve_key(key)
        if path.exists():
            path.unlink()

    def exists(self, key: str) -> bool:
        return self._resolve_key(key).exists()

    def _resolve_key(self, key: str) -> Path:
        if not key or key.startswith("/"):
            raise ValueError("Storage key must be a relative path.")

        path = (self.root / key).resolve()
        if not path.is_relative_to(self.root):
            raise ValueError("Storage key escapes the storage root.")
        return path


def local_storage_dependency() -> LocalStorage:
    return LocalStorage()
