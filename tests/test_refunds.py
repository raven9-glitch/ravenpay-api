from __future__ import annotations

import httpx
import respx

MTN_BASE = "https://sandbox.momodeveloper.mtn.com"
HTTP_CREATED = 201
HTTP_UNAUTHORIZED = 401
HTTP_BAD_REQUEST = 400


@respx.mock
def test_refund_returns_201(client, monkeypatch):
    monkeypatch.setenv("MTN_SUBSCRIPTION_KEY", "s")
    monkeypatch.setenv("MTN_API_USER", "u")
    monkeypatch.setenv("MTN_API_KEY", "k")
    monkeypatch.setenv("MTN_DISBURSEMENT_SUBSCRIPTION_KEY", "d")
    respx.post(f"{MTN_BASE}/disbursement/token/").mock(
        return_value=httpx.Response(200, json={"access_token": "dtok"})
    )
    respx.post(f"{MTN_BASE}/disbursement/v1_0/refund").mock(
        return_value=httpx.Response(202)
    )
    r = client.post(
        "/v1/refunds",
        headers={"X-API-Key": "test-key"},
        json={
            "reference": "ref-1",
            "amount": "50",
            "currency": "EUR",
            "reference_id_to_refund": "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa",
        },
    )
    assert r.status_code == HTTP_CREATED
    assert r.get_json()["reference"] == "ref-1"


def test_refund_requires_api_key(client):
    r = client.post("/v1/refunds", json={})
    assert r.status_code == HTTP_UNAUTHORIZED


def test_refund_invalid_body_returns_400(client):
    r = client.post(
        "/v1/refunds",
        headers={"X-API-Key": "test-key"},
        json={"reference": "x"},
    )
    assert r.status_code == HTTP_BAD_REQUEST
