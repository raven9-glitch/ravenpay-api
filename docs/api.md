# RavenPay API — Endpoint Reference

Base URL: `http://localhost:5000` (dev)

Auth header for protected routes: `X-API-Key: <key>`

---

## GET /v1/health

No auth required. Response 200: `{"service":"ravenpay-api","status":"ok","version":"0.1.2"}`

---

## POST /v1/payments

**Headers:** `Content-Type: application/json`, `X-API-Key: <key>`

**Body:**

```json
{
  "reference": "order-1",
  "amount": "100",
  "currency": "EUR",
  "msisdn": "46733123454",
  "payer_message": "optional",
  "payee_note": "optional"
}
```

**Response 201:**

```json
{
  "reference": "order-1",
  "provider": "mtn",
  "status": "pending",
  "provider_transaction_id": "uuid-v4",
  "provider_financial_id": null,
  "amount": "100",
  "currency": "EUR",
  "msisdn": "46733123454",
  "reason": null
}
```

**Errors:** 400 validation / 401 auth / 409 duplicate / 502 provider

---

## GET /v1/payments/{reference}

Refresh status from MTN. Same shape as POST response.

---

## POST /v1/refunds

**Body:** `{"reference":"refund-1","amount":"100","currency":"EUR","reference_id_to_refund":"<provider_transaction_id>"}`

---

## POST /v1/webhooks/mtn

**No auth.** MTN does not send auth headers. We verify via `get_status()` before trusting.

**Body:** `{"referenceId":"<provider_transaction_id>","status":"SUCCESSFUL"}`

**Response 200:**

- First: `{"status":"ok","verified":{"status":"successful","provider_financial_id":"...","reference":"...","reason":null}}`
- Duplicate: `{"status":"duplicate","message":"already received"}`

**Errors:** 400 malformed / 502 verification failed
