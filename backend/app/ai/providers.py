from __future__ import annotations

from collections.abc import Sequence
from typing import Protocol


class LLMProvider(Protocol):
    def generate(self, prompt: str, *, model: str | None = None) -> str:
        """Generate text from a prompt."""
        ...


class EmbeddingProvider(Protocol):
    def embed_text(self, text: str) -> Sequence[float]:
        """Create an embedding vector for text."""
        ...


class OCRProvider(Protocol):
    def extract_text(self, content: bytes, *, content_type: str) -> str:
        """Extract text from document bytes."""
        ...
