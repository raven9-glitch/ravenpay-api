# Changelog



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
