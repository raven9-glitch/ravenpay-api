#!/usr/bin/env python
"""Security audit against localhost:5000 — attacks on own machine only."""

from __future__ import annotations

import concurrent.futures
import uuid

import httpx

BASE = "http://localhost:5000"
KEY = "dev-key-1"
HEADERS = {"X-API-Key": KEY, "Content-Type": "application/json"}

results: list[tuple[str, str, str]] = []


def check(name: str, expected: str, actual: str) -> None:
    results.append((name, expected, actual))
    symbol = "✅" if expected in actual else "❌"
    print(f"{symbol} {name}: expected={expected} actual={actual}")


def uniq() -> str:
    return "atk-" + uuid.uuid4().hex[:8]


def main() -> None:
    print("=== AUTH ATTACKS ===")
    resp = httpx.post(f"{BASE}/v1/payments", json={"reference": uniq(), "amount": "100", "currency": "EUR", "msisdn": "46733123454"})
    check("no-key", "401", str(resp.status_code))

    resp = httpx.post(f"{BASE}/v1/payments", headers={"X-API-Key": "wrong"}, json={"reference": uniq(), "amount": "100", "currency": "EUR", "msisdn": "46733123454"})
    check("wrong-key", "401", str(resp.status_code))

    resp = httpx.post(f"{BASE}/v1/payments", headers={"X-API-Key": ""}, json={"reference": uniq(), "amount": "100", "currency": "EUR", "msisdn": "46733123454"})
    check("empty-key", "401", str(resp.status_code))

    resp = httpx.post(f"{BASE}/v1/payments", headers={"X-API-Key": "A" * 100000}, json={"reference": uniq(), "amount": "100", "currency": "EUR", "msisdn": "46733123454"})
    check("long-key", "431", str(resp.status_code))

    print()
    print("=== INPUT VALIDATION ATTACKS ===")
    resp = httpx.post(f"{BASE}/v1/payments", headers=HEADERS, json={"reference": uniq(), "amount": "-100", "currency": "EUR", "msisdn": "46733123454"})
    check("negative-amount", "400", str(resp.status_code))

    resp = httpx.post(f"{BASE}/v1/payments", headers=HEADERS, json={"reference": uniq(), "amount": "0", "currency": "EUR", "msisdn": "46733123454"})
    check("zero-amount", "400", str(resp.status_code))

    resp = httpx.post(f"{BASE}/v1/payments", headers=HEADERS, json={"reference": uniq() + "-sqli; DROP TABLE", "amount": "100", "currency": "EUR", "msisdn": "46733123454"})
    check("sql-injection-ref", "201", str(resp.status_code))

    resp = httpx.post(f"{BASE}/v1/payments", headers=HEADERS, json={"reference": uniq() + "-path-../../etc/passwd", "amount": "100", "currency": "EUR", "msisdn": "46733123454"})
    check("path-traversal-ref", "201", str(resp.status_code))

    resp = httpx.post(f"{BASE}/v1/payments", headers=HEADERS, json={"reference": uniq() + "-cmd-$(whoami)", "amount": "100", "currency": "EUR", "msisdn": "46733123454"})
    check("command-injection-ref", "201", str(resp.status_code))

    resp = httpx.post(f"{BASE}/v1/payments", headers=HEADERS, json={"reference": "abc\u0000def", "amount": "100", "currency": "EUR", "msisdn": "46733123454"})
    check("null-byte-ref", "400", str(resp.status_code))

    resp = httpx.post(f"{BASE}/v1/payments", headers=HEADERS, json={"reference": uniq(), "amount": "100", "currency": "EU", "msisdn": "46733123454"})
    check("bad-currency", "400", str(resp.status_code))

    resp = httpx.post(f"{BASE}/v1/payments", headers=HEADERS, json={"reference": uniq(), "amount": "100", "currency": "EUR", "msisdn": "46733123454", "payer_message": "A" * 100000})
    check("huge-message", "400", str(resp.status_code))

    resp = httpx.post(f"{BASE}/v1/payments", headers=HEADERS, content="not json at all")
    check("malformed-json", "400", str(resp.status_code))

    resp = httpx.post(f"{BASE}/v1/payments", headers=HEADERS, json={"reference": uniq()})
    check("missing-fields", "400", str(resp.status_code))

    print()
    print("=== WEBHOOK ATTACKS ===")
    resp = httpx.post(f"{BASE}/v1/webhooks/mtn", json={})
    check("empty-webhook", "400", str(resp.status_code))

    resp = httpx.post(f"{BASE}/v1/webhooks/mtn", json={"referenceId": str(uuid.uuid4()), "status": "SUCCESSFUL"})
    check("fake-webhook-unknown-ref", "502", str(resp.status_code))

    resp = httpx.post(f"{BASE}/v1/webhooks/mtn", json={"referenceId": uniq() + "-sqli; DROP TABLE", "status": "SUCCESSFUL"})
    check("webhook-sqli-ref", "502", str(resp.status_code))

    print()
    print("=== CONCURRENCY ATTACKS ===")
    ref = str(uuid.uuid4())
    def send_wh(_: int) -> int:
        return httpx.post(f"{BASE}/v1/webhooks/mtn", json={"referenceId": ref, "status": "SUCCESSFUL"}, timeout=10).status_code
    with concurrent.futures.ThreadPoolExecutor(max_workers=20) as ex:
        codes = list(ex.map(send_wh, range(20)))
    unique_codes = sorted(set(codes))
    ok = all(c in (200, 502) for c in unique_codes)
    print(f"{\"✅\" if ok else \"❌\"} 20-concurrent-webhooks: statuses={unique_codes}")

    print()
    print("=== INFO LEAKAGE ===")
    resp = httpx.get(f"{BASE}/v1/health")
    body = resp.text.lower()
    leaked = any(x in body for x in ("mtn", "key", "password", "database"))
    check("health-no-secrets", "False", str(leaked))

    print()
    passed = sum(1 for _, e, a in results if e in a)
    print(f"=== DONE: {passed}/{len(results)} passed ===")


if __name__ == "__main__":
    main()
