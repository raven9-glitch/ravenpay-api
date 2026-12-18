from __future__ import annotations

HTTP_OK = 200


def test_health_returns_ok(client) -> None:
    r = client.get("/v1/health")
    assert r.status_code == HTTP_OK
    data = r.get_json()
    assert data["status"] == "ok"
    assert data["service"] == "ravenpay-api"


def test_root_returns_service(client) -> None:
    r = client.get("/")
    assert r.status_code == HTTP_OK
    assert r.get_json()["service"] == "ravenpay-api"
