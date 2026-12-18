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
# edit .env with your MTN sandbox creds
```

## Before every commit

```fish
ruff check app tests
mypy app
pytest -q
```

All must pass. 20+ tests.

## Adding a new endpoint

1. Create `app/routes/<name>.py` — Flask Blueprint
2. Add request schema in `app/schemas.py`
3. Add service function in `app/services.py` (wraps ravenpay SDK)
4. Register blueprint in `app/__init__.py`
5. Write tests in `tests/test_<name>.py` using `respx` mocks
6. Update `README.md` + `CHANGELOG.md`

## Adding a new provider

Providers live in the SDK: https://github.com/raven9-glitch/ravenpay-python
Add the adapter there first. Then add `POST /v1/<provider>/...` routes here.

## Pull request checklist

- [ ] One feature per PR
- [ ] New tests added (respx mocks)
- [ ] README / CHANGELOG updated
- [ ] `ruff` + `mypy` + `pytest` clean
- [ ] No new secrets committed

## Release process

Maintainers use `fish scripts/release.fish <version> "<summary>"`.
