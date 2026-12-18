#!/usr/bin/env python
"""End-to-end smoke test against the live ravenpay-api."""

from __future__ import annotations

import time
import uuid

import httpx

BASE = "http://localhost:5000"
KEY = "dev-key-1"
HEADERS = {"X-API-Key": KEY, "Content-Type": "application/json"}


def main() -> None:
    ref = "smoke-" + uuid.uuid4().hex[:8]
    print("→ Creating payment:", ref)
    r = httpx.post(
        BASE + "/v1/payments",
        headers=HEADERS,
        json={
            "reference": ref,
            "amount": "100",
            "currency": "EUR",
            "msisdn": "46733123454",
        },
        timeout=30,
    )
    assert r.status_code == 201, r.text
    tx = r.json()
    mtn_ref = tx["provider_transaction_id"]
    print("  created:", mtn_ref)

    print("→ Polling status (60s max)")
    for _ in range(20):
        time.sleep(3)
        resp = httpx.get(BASE + "/v1/payments/" + ref, headers=HEADERS, timeout=30)
        s = resp.json()
        status_val = s.get("status")
        print("  status:", status_val)
        if status_val in ("successful", "failed"):
            break

    print("→ Posting webhook (MTN callback simulation)")
    w = httpx.post(
        BASE + "/v1/webhooks/mtn",
        json={"referenceId": mtn_ref, "status": "SUCCESSFUL"},
        timeout=30,
    )
    print("  webhook:", w.status_code, w.json())

    print("→ Posting webhook AGAIN (idempotency test)")
    w2 = httpx.post(
        BASE + "/v1/webhooks/mtn",
        json={"referenceId": mtn_ref, "status": "SUCCESSFUL"},
        timeout=30,
    )
    print("  second webhook:", w2.status_code, w2.json())
    assert w2.json()["status"] == "duplicate"

    print("")
    print("✅ Smoke test passed")


if __name__ == "__main__":
    main()
