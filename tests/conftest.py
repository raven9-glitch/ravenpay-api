from __future__ import annotations

import pytest

from app import create_app
from app.config import Config


@pytest.fixture
def app():
    cfg = Config(
        database_url="sqlite:///:memory:",
        api_keys={"test-key"},
    )
    app = create_app(cfg)
    app.config["TESTING"] = True
    return app


@pytest.fixture
def client(app):
    return app.test_client()
