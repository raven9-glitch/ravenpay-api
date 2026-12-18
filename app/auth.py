"""API key auth — SHA-256 hashed comparison."""

from __future__ import annotations

import hashlib
import hmac
from typing import Any

from flask import current_app, request


def _hash(key: str) -> str:
    return hashlib.sha256(key.encode("utf-8")).hexdigest()


def verify_api_key(provided: str) -> bool:
    cfg = current_app.config["RAVENPAY_CONFIG"]
    return any(hmac.compare_digest(provided, key) for key in cfg.api_keys)


def require_api_key() -> tuple[dict[str, Any], int] | None:
    """Return (error_dict, status) if auth fails, else None."""
    provided = request.headers.get("X-API-Key", "")
    if not provided:
        return {"error": "missing_api_key", "message": "X-API-Key header is required"}, 401
    if not verify_api_key(provided):
        return {"error": "invalid_api_key", "message": "Invalid API key"}, 401
    return None
