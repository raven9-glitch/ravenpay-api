from __future__ import annotations

import pytest

from app.auth import _hash, require_api_key

HTTP_UNAUTHORIZED = 401


def test_hash_is_stable() -> None:
    assert _hash("abc") == _hash("abc")
    assert _hash("abc") != _hash("xyz")


def test_auth_missing_header_returns_401(app) -> None:
    with app.test_request_context("/", headers={}):
        result = require_api_key()
        assert result is not None
        assert result[1] == HTTP_UNAUTHORIZED


def test_auth_invalid_key_returns_401(app) -> None:
    with app.test_request_context("/", headers={"X-API-Key": "wrong"}):
        result = require_api_key()
        assert result is not None
        assert result[1] == HTTP_UNAUTHORIZED


def test_auth_valid_key_passes(app) -> None:
    with app.test_request_context("/", headers={"X-API-Key": "test-key"}):
        assert require_api_key() is None


pytestmark = pytest.mark.usefixtures("app")
