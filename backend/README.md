# EduNova Backend

FastAPI backend foundation for EduNova, built with Python 3.13 and uv.

The current MVP milestone delivers authentication, authorization, and platform-managed users only.
Product modules beyond that foundation are intentionally out of scope.

## Architecture

The backend is a modular monolith foundation aligned with the EduNova ADRs:

- FastAPI application with `/api/v1` route versioning
- Pydantic Settings for environment-based configuration
- structured JSON logging with request IDs
- Async SQLAlchemy 2.x sessions
- Single `User` model with `SUPER_ADMIN`, `TEACHER`, and `STUDENT` roles
- JWT access/refresh authentication and a manual super-admin bootstrap command
- Alembic migrations
- Redis connection layer
- Celery worker initialization
- storage and AI/vector provider abstractions
- request ID, CORS, trusted host, GZip, and security headers middleware
- global exception handling with standard JSON error responses

## Requirements

- Python 3.13+
- uv
- Docker and Docker Compose

## Setup

From the repository root:

```bash
cd backend
uv python install 3.13
uv sync --all-groups
cp .env.example .env
```

`uv run` automatically uses the project virtual environment. Manual activation is optional:

```bash
source .venv/bin/activate
```

## Run FastAPI

From `backend/`:

```bash
uv run uvicorn app.main:app --reload
```

Health check:

```bash
curl http://localhost:8000/api/v1/health
```

Expected response:

```json
{"status":"healthy"}
```

Swagger UI:

```text
http://localhost:8000/docs
```

## Docker

Run Docker Compose from the repository root:

```bash
docker compose up --build
```

If local ports are already occupied, override the host ports:

```bash
POSTGRES_PORT=15432 REDIS_PORT=16379 BACKEND_PORT=18000 docker compose up --build
```

The backend service builds from `backend/Dockerfile` and listens on:

```text
http://localhost:8000
```

## Development

Use `uv run` for project commands so the correct virtual environment is used:

```bash
uv run uvicorn app.main:app --reload
uv run pytest
uv run ruff check .
uv run mypy .
```

## Database

Alembic is initialized and wired to the SQLAlchemy metadata.

From `backend/`, create a migration:

```bash
uv run alembic revision --autogenerate -m "message"
```

Run migrations:

```bash
uv run alembic upgrade head
```

The initial schema contains only `users` and `refresh_tokens`.

Create the platform administrator after migration:

```bash
uv run edunova create-superuser
```

## Active API surface

- `POST /api/v1/auth/login`
- `POST /api/v1/auth/refresh`
- `POST /api/v1/auth/logout`
- `GET|PATCH /api/v1/me`
- `POST|GET /api/v1/users`
- `GET|PATCH /api/v1/users/{user_id}`
- `PATCH /api/v1/users/{user_id}/status`
- `POST /api/v1/users/{user_id}/reset-password`

## Quality Checks

From `backend/`:

```bash
uv run ruff check .
uv run black --check .
uv run mypy .
uv run pytest
```

Or run all checks:

```bash
sh scripts/check.sh
```

Install pre-commit hooks from `backend/`:

```bash
uv run pre-commit install
```

## Environment Variables

| Variable | Purpose |
| --- | --- |
| `APP_NAME` | FastAPI application name |
| `APP_VERSION` | Application version |
| `ENVIRONMENT` | `development`, `testing`, `staging`, or `production` |
| `DEBUG` | Enables FastAPI debug mode |
| `API_V1_PREFIX` | API v1 route prefix |
| `DATABASE_URL` | SQLAlchemy PostgreSQL URL |
| `DATABASE_ECHO` | SQLAlchemy query logging |
| `DATABASE_POOL_SIZE` | Database pool size |
| `DATABASE_MAX_OVERFLOW` | Database pool overflow |
| `REDIS_URL` | Redis URL |
| `CELERY_BROKER_URL` | Celery broker URL |
| `CELERY_RESULT_BACKEND` | Celery result backend URL |
| `CORS_ORIGINS` | JSON list of allowed CORS origins |
| `TRUSTED_HOSTS` | JSON list of allowed host headers |
| `GZIP_MINIMUM_SIZE` | Minimum response size for GZip compression |
| `LOG_LEVEL` | Python logging level |
| `LOG_FILE_ENABLED` | Enables file logging |
| `LOG_FILE_PATH` | Log file path |
| `LOCAL_STORAGE_ROOT` | Local storage root directory |

## Folder Structure

```text
backend/
  app/
  alembic/
  tests/
  docker/
  scripts/
  docs/
  logs/
  pyproject.toml
  Dockerfile
  alembic.ini
```
