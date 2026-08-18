from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.core.exceptions import AccessDeniedError, LimitExceededError, NotFoundError


def test_domain_errors_map_to_http_statuses(app: FastAPI) -> None:
    @app.get("/api/_test/not-found")
    async def not_found() -> None:
        raise NotFoundError

    @app.get("/api/_test/access-denied")
    async def access_denied() -> None:
        raise AccessDeniedError

    @app.get("/api/_test/limit")
    async def limit() -> None:
        raise LimitExceededError

    with TestClient(app) as client:
        assert client.get("/api/_test/not-found").status_code == 404
        assert client.get("/api/_test/access-denied").status_code == 403

        response = client.get("/api/_test/limit")
        assert response.status_code == 429
        assert response.json()["error"] == "limit_exceeded"
