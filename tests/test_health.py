from fastapi.testclient import TestClient


def test_liveness_returns_ok(client: TestClient) -> None:
    response = client.get("/api/health/live")

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["app_env"] == "test"


def test_readiness_reports_components(client: TestClient) -> None:
    response = client.get("/api/health/ready")

    assert response.status_code in (200, 503)
    components = response.json()["components"]
    assert set(components) == {"postgres", "redis"}
