from __future__ import annotations

from fastapi.testclient import TestClient

from app.main import app


def test_health_endpoint():
    c = TestClient(app)
    r = c.get("/health")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert "version" in body


def test_unauthenticated_routes_require_token():
    c = TestClient(app)
    for path in ("/api/evidence", "/api/jobs", "/api/dashboard"):
        r = c.get(path)
        assert r.status_code in (401, 422)
