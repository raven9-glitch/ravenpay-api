"""Request and response schemas for the API."""

from __future__ import annotations

from decimal import Decimal

from pydantic import BaseModel, Field, field_validator

MIN_PRINTABLE = 32  # printable ASCII starts here


class PaymentRequest(BaseModel):
    reference: str = Field(..., min_length=1, max_length=128)

    @field_validator("reference")
    @classmethod
    def _no_control_chars(cls, v: str) -> str:
        if any(ord(c) < MIN_PRINTABLE for c in v):
            raise ValueError("reference cannot contain control characters")
        return v
    amount: Decimal = Field(..., gt=0)
    currency: str = Field(..., min_length=3, max_length=3)
    msisdn: str = Field(..., min_length=5, max_length=20)
    payer_message: str | None = Field(default=None, max_length=140)
    payee_note: str | None = Field(default=None, max_length=140)
    provider: str = Field(default="mtn")


class RefundRequestAPI(BaseModel):
    reference: str = Field(..., min_length=1, max_length=128)

    @field_validator("reference")
    @classmethod
    def _no_control_chars(cls, v: str) -> str:
        if any(ord(c) < MIN_PRINTABLE for c in v):
            raise ValueError("reference cannot contain control characters")
        return v
    amount: Decimal = Field(..., gt=0)
    currency: str = Field(..., min_length=3, max_length=3)
    reference_id_to_refund: str = Field(..., min_length=1)
    payer_message: str | None = Field(default=None, max_length=140)
    payee_note: str | None = Field(default=None, max_length=140)
    provider: str = Field(default="mtn")


class TransactionResponse(BaseModel):
    reference: str
    provider: str
    status: str
    provider_transaction_id: str | None = None
    provider_financial_id: str | None = None
    amount: str
    currency: str
    msisdn: str | None = None
    reason: str | None = None
