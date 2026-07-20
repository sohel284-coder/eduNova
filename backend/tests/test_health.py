from __future__ import annotations

from fastapi.testclient import TestClient

from app.api.v1.health import health
from app.core.config import Environment, Settings
from app.main import app, create_app


def test_health_endpoint_is_registered() -> None:
    assert str(app.url_path_for("health")) == "/api/v1/health"


def test_health_endpoint_response_shape() -> None:
    response = health()
    payload = response.model_dump()

    assert payload["success"] is True
    assert payload["message"] == "Service is healthy."
    assert payload["data"]["status"] == "healthy"


def test_system_endpoints_return_standard_envelopes() -> None:
    test_app = create_app(
        Settings(
            environment=Environment.testing,
            log_file_enabled=False,
        )
    )
    paths = (
        "/api/v1/health",
        "/api/v1/live",
        "/api/v1/ready",
        "/api/v1/version",
        "/api/v1/metadata",
    )

    with TestClient(test_app) as client:
        for path in paths:
            response = client.get(path, headers={"X-Request-ID": "test-request-id"})

            assert response.status_code == 200
            assert response.headers["X-Request-ID"] == "test-request-id"
            assert response.json()["success"] is True


def test_ready_endpoint_skips_external_dependencies_by_default() -> None:
    test_app = create_app(
        Settings(
            environment=Environment.testing,
            log_file_enabled=False,
        )
    )
    with TestClient(test_app) as client:
        response = client.get("/api/v1/ready")

    assert response.status_code == 200
    components = response.json()["data"]["components"]
    assert {"name": "database", "status": "skipped", "detail": None} in components
    assert {"name": "redis", "status": "skipped", "detail": None} in components
