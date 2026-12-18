from __future__ import annotations

import httpx
import respx

MTN_BASE = "https://sandbox.momodeveloper.mtn.com"
HTTP_CREATED = 201
HTTP_OK = 200
HTTP_BAD_REQUEST = 400
HTTP_UNAUTHORIZED = 401
HTTP_BAD_GATEWAY = 502
HTTP_NOT_FOUND = 404


def _mock_mtn_ok() -> None:
    respx.post(f"{MTN_BASE}/collection/token/").mock(
        return_value=httpx.Response(200, json={"access_token": "tok"})
    )
    respx.post(f"{MTN_BASE}/collection/v1_0/requesttopay").mock(
        return_value=httpx.Response(202)
    )


@respx.mock
def test_create_payment_returns_201(client, monkeypatch):
    monkeypatch.setenv("MTN_SUBSCRIPTION_KEY", "s")
    monkeypatch.setenv("MTN_API_USER", "u")
    monkeypatch.setenv("MTN_API_KEY", "k")
    _mock_mtn_ok()
    r = client.post(
        "/v1/payments",
        headers={"X-API-Key": "test-key"},
        json={
            "reference": "order-1",
            "amount": "100",
            "currency": "EUR",
            "msisdn": "46733123454",
        },
    )
    assert r.status_code == HTTP_CREATED
    data = r.get_json()
    assert data["reference"] == "order-1"
    assert data["status"] == "pending"


@respx.mock
def test_create_payment_missing_api_key_returns_401(client):
    r = client.post("/v1/payments", json={})
    assert r.status_code == HTTP_UNAUTHORIZED


@respx.mock
def test_create_payment_invalid_body_returns_400(client):
    r = client.post(
        "/v1/payments",
        headers={"X-API-Key": "test-key"},
        json={"reference": "x"},
    )
    assert r.status_code == HTTP_BAD_REQUEST


@respx.mock
def test_create_payment_provider_error_returns_502(client, monkeypatch):
    monkeypatch.setenv("MTN_SUBSCRIPTION_KEY", "s")
    monkeypatch.setenv("MTN_API_USER", "u")
    monkeypatch.setenv("MTN_API_KEY", "k")
    respx.post(f"{MTN_BASE}/collection/token/").mock(
        return_value=httpx.Response(401, json={"error": "bad"})
    )
    r = client.post(
        "/v1/payments",
        headers={"X-API-Key": "test-key"},
        json={
            "reference": "order-2",
            "amount": "100",
            "currency": "EUR",
            "msisdn": "46733123454",
        },
    )
    assert r.status_code == HTTP_BAD_GATEWAY


def test_get_payment_unknown_reference_returns_404(client):
    r = client.get("/v1/payments/does-not-exist", headers={"X-API-Key": "test-key"})
    assert r.status_code == HTTP_NOT_FOUND
