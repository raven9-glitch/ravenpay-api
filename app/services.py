"""Service layer — wraps the ravenpay SDK."""

from __future__ import annotations

import os
from decimal import Decimal

from ravenpay import (
    CollectRequest,
    Money,
    MTNAdapter,
    MTNCredentials,
    RavenPay,
    RefundRequest,
)
from ravenpay.core.exceptions import ProviderError


def _make_client() -> RavenPay:
    creds = MTNCredentials(
        subscription_key=os.environ["MTN_SUBSCRIPTION_KEY"],
        api_user=os.environ["MTN_API_USER"],
        api_key=os.environ["MTN_API_KEY"],
        environment=os.environ.get("MTN_ENVIRONMENT", "sandbox"),  # type: ignore[arg-type]
        disbursement_subscription_key=os.environ.get(
            "MTN_DISBURSEMENT_SUBSCRIPTION_KEY"
        ) or None,
    )
    return RavenPay({"mtn": MTNAdapter(creds)})


def collect(
    reference: str,
    amount: Decimal,
    currency: str,
    msisdn: str,
    *,
    payer_message: str | None = None,
    payee_note: str | None = None,
) -> dict[str, object]:
    client = _make_client()
    req = CollectRequest(
        reference=reference,
        amount=Money(amount=amount, currency=currency),
        msisdn=msisdn,
        payer_message=payer_message,
        payee_note=payee_note,
    )
    tx = client.collect("mtn", req)
    return {
        "reference": tx.reference,
        "provider": tx.provider,
        "status": tx.status.value,
        "provider_transaction_id": tx.provider_transaction_id,
        "provider_financial_id": tx.provider_financial_id,
        "amount": str(tx.amount.amount) if tx.amount else str(amount),
        "currency": tx.amount.currency if tx.amount else currency,
        "msisdn": tx.msisdn,
        "reason": tx.reason,
    }


def get_status(mtn_reference: str) -> dict[str, object]:
    client = _make_client()
    tx = client.get_status("mtn", mtn_reference)
    return {
        "reference": tx.reference,
        "provider": tx.provider,
        "status": tx.status.value,
        "provider_transaction_id": tx.provider_transaction_id,
        "provider_financial_id": tx.provider_financial_id,
        "amount": str(tx.amount.amount) if tx.amount else "",
        "currency": tx.amount.currency if tx.amount else "",
        "msisdn": tx.msisdn,
        "reason": tx.reason,
    }


def refund(
    reference: str,
    amount: Decimal,
    currency: str,
    reference_id_to_refund: str,
    *,
    payer_message: str | None = None,
    payee_note: str | None = None,
) -> dict[str, object]:
    client = _make_client()
    req = RefundRequest(
        reference=reference,
        amount=Money(amount=amount, currency=currency),
        reference_id_to_refund=reference_id_to_refund,
        payer_message=payer_message,
        payee_note=payee_note,
    )
    tx = client.refund("mtn", req)
    return {
        "reference": tx.reference,
        "provider": tx.provider,
        "status": tx.status.value,
        "provider_transaction_id": tx.provider_transaction_id,
        "provider_financial_id": tx.provider_financial_id,
        "amount": str(tx.amount.amount) if tx.amount else str(amount),
        "currency": tx.amount.currency if tx.amount else currency,
        "msisdn": tx.msisdn,
        "reason": tx.reason,
    }


__all__ = ["collect", "get_status", "refund", "ProviderError"]


def verify_webhook_status(provider_transaction_id: str) -> dict[str, object]:
    """Confirm webhook claim by asking MTN the real status."""
    client = _make_client()
    tx = client.get_status("mtn", provider_transaction_id)
    return {
        "reference": tx.reference,
        "status": tx.status.value,
        "provider_financial_id": tx.provider_financial_id,
        "reason": tx.reason,
    }
