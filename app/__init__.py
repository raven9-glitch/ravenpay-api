"""Flask app factory for ravenpay-api."""

from __future__ import annotations

from flask import Flask

from app.config import Config
from app.db import init_engine
from app.routes.health import bp as health_bp


def create_app(config: Config | None = None) -> Flask:
    app = Flask(__name__)
    cfg = config or Config.from_env()
    app.config["RAVENPAY_CONFIG"] = cfg

    init_engine(cfg.database_url)

    app.register_blueprint(health_bp)

    @app.get("/")
    def root() -> dict[str, str]:
        return {"service": "ravenpay-api", "version": cfg.version}

    return app
