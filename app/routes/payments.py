"""Payment routes — /v1/payments."""

from __future__ import annotations

from typing import Any

from datetime import UTC, datetime

from flask import Blueprint, Response, jsonify, request
from pydantic import ValidationError
from ravenpay.core.exceptions import ProviderError
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session, select

from app.auth import require_api_key
from app.db import get_engine
from app.models import Transaction
from app.schemas import PaymentRequest
from app.services import collect, get_status

bp = Blueprint("payments", __name__)

HTTP_CREATED = 201

def _serialize_validation_errors(errors: list[dict[str, object]]) -> list[dict[str, object]]:
    """Convert Pydantic ValidationError errors to JSON-safe dicts."""
    out = []
    for err in errors:
        e = dict(err)
        if "ctx" in e and isinstance(e["ctx"], dict):
            e["ctx"] = {k: str(v) for k, v in e["ctx"].items()}
        out.append(e)
    return out

HTTP_OK = 200

def _opt_str(v: object) -> str | None:
    if v is None:
        return None
    return str(v)



@bp.post("/v1/payments")
def create_payment() -> Response | tuple[Response, int]:
    auth_error = require_api_key()
    if auth_error is not None:
        return jsonify(auth_error[0]), auth_error[1]

    payload = request.get_json(silent=True) or {}
    try:
        req = PaymentRequest(**payload)
    except ValidationError as e:
        return (
            jsonify(
                {
                    "error": "validation_error",
                    "details": _serialize_validation_errors(e.errors()),
                }
            ),
            400,
        )

    try:
        tx = collect(
            reference=req.reference,
            amount=req.amount,
            currency=req.currency,
            msisdn=req.msisdn,
            payer_message=req.payer_message,
            payee_note=req.payee_note,
        )
    except ProviderError as e:
        return jsonify({"error": "provider_error", "message": str(e)}), 502


    with Session(get_engine()) as session:
        row = Transaction(
            reference=str(tx["reference"]),
            provider=str(tx["provider"]),
            provider_transaction_id=_opt_str(tx.get("provider_transaction_id")),
            provider_financial_id=_opt_str(tx.get("provider_financial_id")),
            status=str(tx["status"]),
            amount=str(tx["amount"]),
            currency=str(tx["currency"]),
            msisdn=_opt_str(tx.get("msisdn")),
            raw="{}",
        )
        session.add(row)
        try:
            session.commit()
        except IntegrityError:
            session.rollback()
            return jsonify({
                "error": "duplicate_reference",
                "message": f"reference {tx['reference']} already exists",
            }), 409
        session.refresh(row)

    return jsonify(tx), HTTP_CREATED


@bp.get("/v1/payments/<reference>")
def get_payment(reference: str) -> Response | tuple[Response, int]:
    auth_error = require_api_key()
    if auth_error is not None:
        return jsonify(auth_error[0]), auth_error[1]

    with Session(get_engine()) as session:
        row = session.exec(select(Transaction).where(Transaction.reference == reference)).first()
    if row is None:
        return jsonify({"error": "not_found", "message": f"reference {reference} not found"}), 404

    if not row.provider_transaction_id:
        return jsonify({"error": "no_provider_reference"}), 409

    try:
        tx = get_status(row.provider_transaction_id)
    except ProviderError as e:
        return jsonify({"error": "provider_error", "message": str(e)}), 502

    with Session(get_engine()) as session:
        row = session.exec(select(Transaction).where(Transaction.reference == reference)).first()
        if row:
            row.status = str(tx["status"])
            row.provider_financial_id = _opt_str(tx.get("provider_financial_id"))
            row.updated_at = datetime.now(UTC)
            session.add(row)
            session.commit()

    return jsonify(tx), HTTP_OK
