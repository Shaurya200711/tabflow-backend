from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_endpoint() -> None:
    response = client.get("/health")
    assert response.status_code in (200, 503)


def test_workspaces_list_scaffold() -> None:
    response = client.get("/workspaces/")
    assert response.status_code == 200
    assert response.json() == []