# RavenPay API — Endpoint Reference

Base URL: `http://localhost:5000` (dev)

Auth header for protected routes: `X-API-Key: <key>`

---

## GET /v1/health

No auth required.

**Response 200:** `{"service":"ravenpay-api","status":"ok","version":"0.1.1"}`

---

## POST /v1/payments

Request a payment from a customer via MTN MoMo.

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

| Field | Required | Notes |
|---|---|---|
| `reference` | ✅ | unique per transaction. 1–128 chars |
| `amount` | ✅ | positive decimal string, no scientific notation |
| `currency` | ✅ | ISO 4217 3-letter (sandbox: `EUR` only) |
| `msisdn` | ✅ | customer phone. Sandbox: `46733123454` |
| `payer_message` | ❌ | max 140 chars |
| `payee_note` | ❌ | max 140 chars |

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

**Errors:**

- `400` — validation error (see `details` in response)
- `401` — missing or invalid `X-API-Key`
- `409` — duplicate `reference` already exists
- `502` — provider (MTN) rejected the request

---

## GET /v1/payments/{reference}

Fetch status of a payment by your `reference`.

**Headers:** `X-API-Key: <key>`

**Response 200:** same shape as POST /v1/payments. Status is refreshed against MTN.

**Errors:**

- `401` — missing or invalid API key
- `404` — reference not found in DB
- `502` — MTN status check failed

---

## POST /v1/refunds

Refund a previous collection.

**Headers:** `Content-Type: application/json`, `X-API-Key: <key>`

**Body:**

```json
{
  "reference": "refund-1",
  "amount": "100",
  "currency": "EUR",
  "reference_id_to_refund": "<original-provider_transaction_id>",
  "payer_message": "optional",
  "payee_note": "optional"
}
```

**Response 201:** same shape as payments.

**Errors:** `400`, `401`, `409`, `502`

---

## POST /v1/webhooks/mtn

Receive MTN callbacks. **No auth** — MTN does not send auth headers. **We verify every webhook against MTN via `get_status` before trusting it.**

**Body:** `{"referenceId": "<provider_transaction_id>", "status": "SUCCESSFUL"}`

**Response 200:**

- First delivery: `{"status":"ok","verified":{"status":"successful","provider_financial_id":"...","reference":"...","reason":null}}`
- Duplicate: `{"status":"duplicate","message":"already received"}`

**Errors:**

- `400` — malformed body / missing `referenceId` or `status`
- `502` — verification against MTN failed (provider error or network)

**Behaviour:**

1. Insert into `webhook_events` (UNIQUE prevents replay)
2. If already inserted → return 200 no-op
3. Call `get_status(referenceId)` against MTN
4. Update `transactions.status` + `provider_financial_id` with MTN truth
5. Return 200 with verified payload

Never trust a webhook body alone. The DB always reflects MTN's actual status.
