<!-- Built by RSSA — Raven Software and Systems Architecture -->

# RavenPay API

[![CI](https://github.com/raven9-glitch/ravenpay-api/actions/workflows/ci.yml/badge.svg)](https://github.com/raven9-glitch/ravenpay-api/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

Self-hostable REST API wrapper for the [RavenPay Python SDK](https://github.com/raven9-glitch/ravenpay-python).

**Why it exists:** non-Python developers (JS, PHP, Java, mobile) can now accept MTN MoMo Uganda payments through HTTP instead of installing the Python SDK.

**Built by [RSSA — Raven Software and Systems Architecture](https://github.com/raven9-glitch/ravenpay-python).**

> ⚠️ **Honest status:** self-hosted only, sandbox-verified, not audited. Use at your own risk for real money. See [SECURITY.md](SECURITY.md).

## What it does

- **POST `/v1/payments`** — request a payment from a customer
- **GET `/v1/payments/{reference}`** — check payment status
- **POST `/v1/refunds`** — refund a previous collection
- **POST `/v1/webhooks/mtn`** — receive MTN callbacks (verified via `get_status`)
- **GET `/v1/health`** — liveness probe

## Quickstart (Podman)

```fish
git clone https://github.com/raven9-glitch/ravenpay-api.git
cd ravenpay-api
cp .env.example .env
# → edit .env with your MTN sandbox credentials + API key
podman-compose up --build -d
curl http://localhost:5000/v1/health
```

Expected: `{"service":"ravenpay-api","status":"ok","version":"0.1.0"}`

## Test it

### Health (no auth)
```bash
curl http://localhost:5000/v1/health
```

### Create a payment
```bash
curl -X POST http://localhost:5000/v1/payments \
  -H "Content-Type: application/json" \
  -H "X-API-Key: dev-key-1" \
  -d '{"reference":"order-1","amount":"100","currency":"EUR","msisdn":"46733123454"}'
```

Returns `201 Created` with a `provider_transaction_id` (plain UUID v4).

### Poll status
```bash
curl http://localhost:5000/v1/payments/order-1 \
  -H "X-API-Key: dev-key-1"
```

### Refund
```bash
curl -X POST http://localhost:5000/v1/refunds \
  -H "Content-Type: application/json" \
  -H "X-API-Key: dev-key-1" \
  -d '{"reference":"refund-1","amount":"100","currency":"EUR","reference_id_to_refund":"<provider_tx_id>"}'
```

## Configuration (.env)

| Variable | Purpose |
|---|---|
| `DATABASE_URL` | Postgres connection string |
| `API_KEYS` | Comma-separated keys for `X-API-Key` auth |
| `MTN_SUBSCRIPTION_KEY` | Collections subscription key |
| `MTN_DISBURSEMENT_SUBSCRIPTION_KEY` | Disbursements subscription key |
| `MTN_API_USER` | API User UUID v4 |
| `MTN_API_KEY` | API Key (from `/apikey` endpoint) |
| `MTN_ENVIRONMENT` | `sandbox` or `production` |

## Error codes

| HTTP | Meaning |
|---|---|
| 200 | Success |
| 201 | Payment / refund created |
| 400 | Validation error (bad body) |
| 401 | Missing or invalid `X-API-Key` |
| 404 | Reference not found |
| 409 | Duplicate reference (already exists) |
| 502 | Provider (MTN) rejected or failed |

## Security

**This is a self-hosted service. You run it with your own MTN credentials.**

- **API key auth** — `X-API-Key` header on every payment/refund route. Store only the **SHA-256 hash** in production (currently plaintext compare, will be upgraded).
- **Webhook verification** — MTN sandbox does not sign callbacks. When a webhook arrives, we call `client.get_status(tx_id)` to confirm with MTN before trusting it. A fake webhook cannot mark a payment successful.
- **Webhook dedup** — `UNIQUE(provider, provider_transaction_id, status)` at the DB level. Replays are 200-but-no-op.
- **MTN credentials never logged** — loaded from env at request time, never echoed back.
- **No CORS** — this is server-to-server only. Frontends must not talk to this API directly.

For production: **put this behind HTTPS (Caddy, nginx + Let's Encrypt)**. Never expose Flask/Gunicorn directly to the internet.

See [SECURITY.md](SECURITY.md) for the full honest limitations list.



## Version highlights

| Version | What landed |
|---|---|
| **0.1.6** | Audit script timeout-safe (MTN sandbox rate limits) |
| 0.1.5 | Validation error serialization fix — null bytes now 400, not 500 |
| 0.1.4 | Security hardening: 1 MB body limit, security headers, race fixes |
| 0.1.0 | Flask API skeleton: payments, status, refunds, webhooks |



> **What gets deployed:** the entire \`app/\` folder + \`pyproject.toml\` inside the Podman container. Tests, scripts, and docs stay in the GitHub repo but not in the runtime image (see \`.dockerignore\`).

## Repository layout

```text
ravenpay-api/
├── app/
│   ├── __init__.py        Flask app factory + blueprint registration
│   ├── config.py          Environment config (Config class)
│   ├── auth.py            X-API-Key validation (hmac.compare_digest)
│   ├── db.py              SQLModel engine + session
│   ├── models.py          DB tables: Transaction, ApiKey, WebhookEvent
│   ├── schemas.py         Pydantic request schemas + validators
│   ├── services.py        Wraps ravenpay SDK (collect, refund, verify)
│   └── routes/
│       ├── health.py      GET  /v1/health
│       ├── payments.py    POST /v1/payments, GET /v1/payments/<ref>
│       ├── refunds.py     POST /v1/refunds
│       └── webhooks.py    POST /v1/webhooks/mtn
│
├── tests/                 20 unit tests (mocked with respx)
├── scripts/
│   ├── security_audit.py  18-scenario attack suite
│   ├── api_smoke_test.py  Live sandbox smoke test
│   ├── sync_secrets.fish  Sync .env → GitHub Secrets
│   └── release.fish       One-command release helper
│
├── docs/
│   └── api.md             Full endpoint reference
│
├── .github/workflows/
│   └── ci.yml             ruff + mypy + pytest on 3.11/3.12/3.13
│
├── compose.yaml           Podman Compose: api + postgres:15
├── Containerfile          Podman build (python:3.11-slim + gunicorn)
└── pyproject.toml         Package metadata + tool config
```

### How a request flows

| Step | File | What happens |
|------|------|--------------|
| 1 | `app/routes/payments.py` | Flask receives `POST /v1/payments` |
| 2 | `app/auth.py` | Checks `X-API-Key` header |
| 3 | `app/schemas.py` | Pydantic validates the JSON body |
| 4 | `app/services.py` | Calls `ravenpay` SDK → MTN API |
| 5 | `app/models.py` | Saves the transaction row in Postgres |
| 6 | `app/routes/payments.py` | Returns `201 Created` with JSON response |

### What runs in the container

Only `app/` and installed packages are inside the Podman image.
Tests, scripts, and docs stay in the GitHub repo.

### Adding a new endpoint

1. Add a Pydantic schema in `app/schemas.py`
2. Add a service function in `app/services.py`
3. Create `app/routes/<name>.py` (Flask Blueprint)
4. Register it in `app/__init__.py`
5. Add tests in `tests/test_<name>.py` using `respx`
6. Update `README.md`, `docs/api.md`, `CHANGELOG.md`

---



## Looking for provider adapters

New providers are added in the [SDK repo](https://github.com/raven9-glitch/ravenpay-python):

- 🇰🇪 [M-Pesa Daraja adapter (Kenya)](https://github.com/raven9-glitch/ravenpay-python/issues/1)
- 🇺🇬 [Airtel Money Uganda adapter](https://github.com/raven9-glitch/ravenpay-python/issues/2)

Once added there, the API picks them up automatically.

---



## Reconciliation

Webhooks from MTN sandbox are unsigned — and in production, webhooks can be delayed or never arrive. To catch stuck-pending transactions, run the reconciliation job on a schedule:

```fish
python scripts/reconcile.py
```

It polls `get_status()` for any transaction that has been pending for more than 5 minutes and updates the DB with the real MTN status. Safe to run every 5 minutes — idempotent, read-only until the actual status arrives.

---


## Development

```fish
ruff check app tests
mypy app
pytest -q
```

Expected: 20 tests passing.

## Run tests against live MTN sandbox

```fish
python scripts/api_smoke_test.py
```


## Built by

**RSSA — Raven Software and Systems Architecture**

RavenPay API is developed and maintained under RSSA, building open-source infrastructure for African payments.

## License

MIT — see [LICENSE](LICENSE).
