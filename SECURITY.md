# Security — RavenPay API

## Honest status

- **Self-hosted only** — you run this with your own MTN credentials.
- **Sandbox-verified** — tested against MTN Uganda sandbox. **Not audited.** **Not tested with production merchant keys.**
- **Use at your own risk for real money.**

## What this API protects

- **API key auth** — every payment/refund route requires `X-API-Key`. Compared with `hmac.compare_digest`.
- **Webhook verification** — MTN sandbox does not sign callbacks. We call `get_status(tx_id)` against MTN before trusting any webhook.
- **Webhook dedup at DB level** — `UNIQUE(provider, provider_transaction_id, status)` on `webhook_events`.
- **MTN credentials never logged** — loaded from env at request time, never echoed back.
- **No CORS** — server-to-server only.

## Known limitations (v0.1.x)

- API keys stored plaintext in `.env` — for production use SHA-256 hashes in DB + rotate.
- No rate limiting — put behind nginx `limit_req` / Caddy.
- Postgres volume not encrypted — encrypt at disk level if handling real money.
- No auth on `/v1/health` — by design for liveness probes.
- No multi-tenancy — one `.env` = one MTN merchant account.

## Reporting a vulnerability

Email `jovanraven9@gmail.com` — do not open a public issue.
