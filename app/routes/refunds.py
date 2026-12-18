"""Refund route — /v1/refunds."""

from __future__ import annotations

from typing import Any

from flask import Blueprint, Response, jsonify, request
from pydantic import ValidationError
from ravenpay.core.exceptions import ProviderError
from sqlmodel import Session

from app.auth import require_api_key
from app.db import get_engine
from app.models import Transaction
from app.schemas import RefundRequestAPI
from app.services import refund

bp = Blueprint("refunds", __name__)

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


def _opt_str(v: object) -> str | None:
    if v is None:
        return None
    return str(v)



@bp.post("/v1/refunds")
def create_refund() -> Response | tuple[Response, int]:
    auth_error = require_api_key()
    if auth_error is not None:
        return jsonify(auth_error[0]), auth_error[1]

    payload = request.get_json(silent=True) or {}
    try:
        req = RefundRequestAPI(**payload)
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
        tx = refund(
            reference=req.reference,
            amount=req.amount,
            currency=req.currency,
            reference_id_to_refund=req.reference_id_to_refund,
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
        session.commit()

    return jsonify(tx), HTTP_CREATED
