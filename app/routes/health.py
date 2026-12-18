"""Health endpoint."""

from __future__ import annotations

from flask import Blueprint, Response, current_app, jsonify

bp = Blueprint("health", __name__)


@bp.get("/v1/health")
def health() -> Response:
    cfg = current_app.config["RAVENPAY_CONFIG"]
    return jsonify({"status": "ok", "version": cfg.version, "service": "ravenpay-api"})
