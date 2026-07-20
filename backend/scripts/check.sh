#!/usr/bin/env sh
set -eu

uv run ruff check .
uv run black --check .
uv run mypy .
uv run pytest
