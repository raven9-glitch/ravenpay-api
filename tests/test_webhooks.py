from __future__ import annotations

import httpx
import respx

MTN_BASE = "https://sandbox.momodeveloper.mtn.com"
HTTP_OK = 200
HTTP_BAD_REQUEST = 400
HTTP_BAD_GATEWAY = 502


def _mock_get_status(status: str = "SUCCESSFUL", fin_id: str | None = "999") -> None:
    respx.post(f"{MTN_BASE}/collection/token/").mock(
        return_value=httpx.Response(200, json={"access_token": "tok"})
    )
    respx.get(f"{MTN_BASE}/collection/v1_0/requesttopay/aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa").mock(
        return_value=httpx.Response(200, json={
            "externalId": "ref-1",
            "status": status,
            "financialTransactionId": fin_id,
            "amount": "100",
            "currency": "EUR",
        })
    )


@respx.mock
def test_webhook_fresh_200(client, monkeypatch):
    monkeypatch.setenv("MTN_SUBSCRIPTION_KEY", "s")
    monkeypatch.setenv("MTN_API_USER", "u")
    monkeypatch.setenv("MTN_API_KEY", "k")
    _mock_get_status("SUCCESSFUL", "999")
    r = client.post(
        "/v1/webhooks/mtn",
        json={"referenceId": "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa", "status": "SUCCESSFUL"},
    )
    assert r.status_code == HTTP_OK
    assert r.get_json()["status"] == "ok"


@respx.mock
def test_webhook_duplicate_returns_200_no_op(client, monkeypatch):
    monkeypatch.setenv("MTN_SUBSCRIPTION_KEY", "s")
    monkeypatch.setenv("MTN_API_USER", "u")
    monkeypatch.setenv("MTN_API_KEY", "k")
    _mock_get_status("SUCCESSFUL", "999")
    body = {"referenceId": "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa", "status": "SUCCESSFUL"}
    client.post("/v1/webhooks/mtn", json=body)
    r = client.post("/v1/webhooks/mtn", json=body)
    assert r.status_code == HTTP_OK
    assert r.get_json()["status"] == "duplicate"


def test_webhook_malformed_400(client):
    r = client.post("/v1/webhooks/mtn", json={})
    assert r.status_code == HTTP_BAD_REQUEST


def test_webhook_not_json_400(client):
    r = client.post("/v1/webhooks/mtn", data="not json", content_type="text/plain")
    assert r.status_code == HTTP_BAD_REQUEST


@respx.mock
def test_webhook_mtn_fails_but_webhook_says_success_trusts_mtn(client, monkeypatch):
    monkeypatch.setenv("MTN_SUBSCRIPTION_KEY", "s")
    monkeypatch.setenv("MTN_API_USER", "u")
    monkeypatch.setenv("MTN_API_KEY", "k")
    _mock_get_status("FAILED", None)
    r = client.post(
        "/v1/webhooks/mtn",
        json={"referenceId": "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa", "status": "SUCCESSFUL"},
    )
    assert r.status_code == HTTP_OK
    assert r.get_json()["verified"]["status"] == "failed"


@respx.mock
def test_webhook_provider_error_502(client, monkeypatch):
    monkeypatch.setenv("MTN_SUBSCRIPTION_KEY", "s")
    monkeypatch.setenv("MTN_API_USER", "u")
    monkeypatch.setenv("MTN_API_KEY", "k")
    respx.post(f"{MTN_BASE}/collection/token/").mock(
        return_value=httpx.Response(401, json={"error": "bad"})
    )
    r = client.post(
        "/v1/webhooks/mtn",
        json={"referenceId": "bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb", "status": "SUCCESSFUL"},
    )
    assert r.status_code == HTTP_BAD_GATEWAY
