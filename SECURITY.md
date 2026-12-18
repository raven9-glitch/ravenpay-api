# Security — RavenPay API

## Honest status

- **Self-hosted only** — you run this with your own MTN credentials. There is no shared hosted service.
- **Sandbox-verified** — tested end-to-end against MTN Uganda sandbox. **Not audited.** **Not battle-tested with real production money.**
- **Use at your own risk for real money.**

## What this API protects

- **API key** — every payment/refund route requires `X-API-Key` header (checked with `hmac.compare_digest`).
- **Webhook verification** — MTN sandbox does not sign webhooks. We call `client.get_status(tx_id)` to confirm every webhook against MTN before trusting it.
- **Webhook dedup at DB level** — `UNIQUE(provider, provider_transaction_id, status)` on `webhook_events`. Replays are rejected by Postgres.
- **MTN credentials never logged** — loaded from env at request time; error messages never include secrets.
- **No CORS** — server-to-server only. Do not expose this API to browsers.

## Known limitations (v0.1.0)

- **API key store is plaintext in `.env`** — for production, store only SHA-256 hashes in a DB and rotate keys.
- **No rate limiting** — put this behind nginx `limit_req` or Caddy for production.
- **Postgres volume is not encrypted** — encrypt at rest at the disk level if you store real money.
- **No auth on `/v1/health`** — by design (for liveness probes).
- **No multi-tenancy** — one `.env` = one MTN merchant account.

## Reporting a vulnerability

Email `jovanraven9@gmail.com` — do not open a public issue.
