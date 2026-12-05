from fastapi.testclient import TestClient

from app.db.session import get_db
from app.main import app


class FakeResult:
    def scalar_one(self) -> int:
        return 1


class FakeSession:
    def execute(self, statement: object) -> FakeResult:
        assert str(statement) == "SELECT 1"
        return FakeResult()


def override_get_db():
    yield FakeSession()


def test_health_checks_database() -> None:
    app.dependency_overrides[get_db] = override_get_db
    try:
        with TestClient(app) as client:
            response = client.get("/api/health")
        assert response.status_code == 200
        assert response.json() == {"status": "ok", "db": "connected"}
    finally:
        app.dependency_overrides.clear()
