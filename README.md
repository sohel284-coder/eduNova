# EduNova

EduNova is a commercial SaaS education platform. This repository is organized as a monorepo so the
backend, future frontend, infrastructure, and product documentation can evolve together.

## Repository Layout

```text
EduNova/
  .github/
  backend/
  frontend/
  docs/
    architecture/
    product/
    api/
    database/
    roadmap/
    decisions/
  docker-compose.yml
  LICENSE
  README.md
```

## Applications

- `backend/` contains the FastAPI backend foundation.
- `frontend/` is reserved for the planned Next.js application.
- `docs/` contains product, architecture, API, database, roadmap, and decision records.

## Development Workflow

Run backend commands from `backend/`:

```bash
cd backend
uv sync --all-groups
uv run uvicorn app.main:app --reload
```

Run the full local stack from the repository root:

```bash
docker compose up --build
```

If the default database or Redis ports are already in use, override the host ports:

```bash
POSTGRES_PORT=15432 REDIS_PORT=16379 BACKEND_PORT=18000 docker compose up --build
```

Backend health check:

```text
http://localhost:8000/api/v1/health
```

Swagger UI:

```text
http://localhost:8000/docs
```
