# Contributing to RavenPay API

Community-driven. Every contribution is welcome.

## Setup

```fish
git clone https://github.com/raven9-glitch/ravenpay-api.git
cd ravenpay-api
python -m venv .venv
source .venv/bin/activate.fish
pip install -e ".[dev]"
cp .env.example .env
```

## Before every commit

```fish
ruff check app tests
mypy app
pytest -q
```

All must pass. 20 tests.

## Adding a new endpoint

1. `app/routes/<name>.py` — Flask Blueprint
2. `app/schemas.py` — request schema
3. `app/services.py` — wraps ravenpay SDK
4. `app/__init__.py` — register blueprint
5. `tests/test_<name>.py` — respx mocks
6. Update `README.md` + `CHANGELOG.md`

## Adding a new provider

Providers live in the SDK: https://github.com/raven9-glitch/ravenpay-python

## PR checklist

- [ ] One feature per PR
- [ ] New tests (respx)
- [ ] README + CHANGELOG updated
- [ ] `ruff` + `mypy` + `pytest` clean
- [ ] No secrets committed

## Release

Maintainers run `fish scripts/release.fish <version> "<summary>"`.
