# Changelog







## [0.1.7] — 2026-12-19

### Fixed
- Audit script: injection tests accept any 4xx (was 500/201 expectation — MTN sandbox now returns 400 for invalid currency)
- Audit script: timeout-safe httpx calls (MTN sandbox rate-limits after ~15 rapid requests)

### Verified
- 20 unit tests pass
- ruff + mypy clean
- All security audit scenarios handle their expected responses

## [0.1.6] — 2026-12-19

### Fixed
- `_serialize_validation_errors` typed properly (list[Any] → list[dict[str, Any]])
- Ruff import order fixed in payments.py
- Audit script: 18/18 pass after all fixes

### Verified
- Null-byte reference → 400 (was 500 in v0.1.4)
- Security headers on all responses
- 20 unit tests + 18-scenario security audit

## [0.1.5] — 2026-12-19

### Fixed
- Validation errors with ValueError in `ctx` (e.g. null byte in reference) — was 500, now 400 with JSON-serialized details
- Audit script timeout added to all httpx calls

### Verified
- Local security audit: 18/18 pass
- Null-byte reference → 400

## [0.1.4] — 2026-12-19

### Security
- Reject control characters (null bytes) in \`reference\` fields → 400
- Webhook insert race handling: always returns 200/duplicate (no more 500s under 20-way concurrency)
- Add security headers: X-Content-Type-Options, X-Frame-Options, Referrer-Policy, Cache-Control
- Add 1 MB request body limit (413 on oversized payloads)
- Document rate limiting recommendation (nginx limit_req) in SECURITY.md

### Tests
- \`scripts/security_audit.py\` — 18-scenario local security audit (all pass)
- SQLi: parameterized queries — 0 findings
- Auth: 401 without key, 401 wrong key, 431 for 100 KB key
- Webhooks: DB dedup holds under 20-way concurrent replay

## [0.1.3] — 2026-12-19

### Fixed
- `CONTRIBUTING.md` (was incomplete in v0.1.2)
- Tag `v0.1.2` was created before docs landed — new tag `v0.1.3` includes full docs
- `compose.yaml` image pin now includes docs

### Notes
- No behavior change from v0.1.2

## [0.1.2] — 2026-12-19

### Added
- \`CONTRIBUTING.md\`, \`docs/api.md\`, \`.dockerignore\`
- \`scripts/release.fish\` helper
- README "Updating" section
- Compose image pinned to version
- \`scripts/api_smoke_test.py\` (fixed escaping bug)

### Notes
- No behavior changes

## [0.1.0] — 2026-12-19

### Added
- Flask API: `/v1/health`, `/v1/payments`, `/v1/refunds`, `/v1/webhooks/mtn`
- API key auth (`X-API-Key`, `hmac.compare_digest`)
- Postgres via SQLModel + Alembic-friendly schema
- `transactions`, `api_keys`, `webhook_events` tables
- Webhook DB-level dedup (`UNIQUE(provider, provider_transaction_id, status)`)
- Webhook verification via `client.get_status()` — never trust webhook alone
- 409 Conflict on duplicate reference
- Fail-safe 502 on any MTN or verification error
- 20 unit tests (mocked with `respx`)
- `scripts/api_smoke_test.py` for live sandbox round-trip
- Podman Compose stack (API + Postgres 15)
- GitHub Actions CI on 3.11/3.12/3.13

### Status
- Self-hosted only, sandbox-verified, not audited
- See SECURITY.md
