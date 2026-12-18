"""Webhook receiver — /v1/webhooks/mtn."""

from __future__ import annotations

from flask import Blueprint, Response, jsonify, request
from ravenpay.core.exceptions import ProviderError
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session, select

from app.db import get_engine
from app.models import Transaction, WebhookEvent
from app.services import verify_webhook_status

bp = Blueprint("webhooks", __name__)

HTTP_OK = 200
HTTP_BAD_REQUEST = 400
HTTP_BAD_GATEWAY = 502


@bp.post("/v1/webhooks/mtn")
def receive_mtn_webhook() -> Response | tuple[Response, int]:  # noqa: PLR0911
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify({"error": "invalid_body"}), HTTP_BAD_REQUEST

    tx_id = payload.get("referenceId")
    claimed_status = payload.get("status")
    if not tx_id or not claimed_status:
        return jsonify({"error": "missing_fields"}), HTTP_BAD_REQUEST

    tx_id_str = str(tx_id)
    claimed_str = str(claimed_status)

    with Session(get_engine()) as session:
        event = WebhookEvent(
            provider="mtn",
            provider_transaction_id=tx_id_str,
            status=claimed_str,
            payload=__import__("json").dumps(payload),
        )
        session.add(event)
        try:
            session.commit()
        except IntegrityError:
            session.rollback()
            return jsonify({"status": "duplicate", "message": "already received"}), HTTP_OK
        except Exception:  # noqa: BLE001 — any DB error during insert → assume duplicate
            session.rollback()
            return jsonify({"status": "duplicate", "message": "insert race"}), HTTP_OK

    # Verify with MTN before trusting the webhook
    try:
        verified = verify_webhook_status(tx_id_str)
    except ProviderError as e:
        return jsonify({"error": "provider_error", "message": str(e)}), HTTP_BAD_GATEWAY
    except Exception as e:  # noqa: BLE001 — fail safe on any provider error
        return jsonify({"error": "verification_failed", "message": str(e)}), HTTP_BAD_GATEWAY

    with Session(get_engine()) as session:
        row = session.exec(
            select(Transaction).where(Transaction.provider_transaction_id == tx_id_str)
        ).first()
        if row:
            row.status = str(verified["status"])
            if verified.get("provider_financial_id"):
                row.provider_financial_id = str(verified["provider_financial_id"])
            session.add(row)
            session.commit()

    return jsonify({"status": "ok", "verified": verified}), HTTP_OK
