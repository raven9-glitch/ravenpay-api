"""SQLModel tables for ravenpay-api."""

from __future__ import annotations

from datetime import UTC, datetime

from sqlalchemy import UniqueConstraint
from sqlmodel import Field, SQLModel


class Transaction(SQLModel, table=True):
    __tablename__ = "transactions"

    id: int | None = Field(default=None, primary_key=True)
    reference: str = Field(index=True, unique=True)
    provider: str = Field(default="mtn")
    provider_transaction_id: str | None = Field(default=None, index=True)
    provider_financial_id: str | None = None
    status: str = Field(default="pending")
    amount: str
    currency: str
    msisdn: str | None = None
    raw: str | None = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class ApiKey(SQLModel, table=True):
    __tablename__ = "api_keys"

    id: int | None = Field(default=None, primary_key=True)
    key_hash: str = Field(unique=True, index=True)
    name: str | None = None
    active: bool = Field(default=True)
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class WebhookEvent(SQLModel, table=True):
    __tablename__ = "webhook_events"
    __table_args__ = (
        UniqueConstraint("provider", "provider_transaction_id", "status", name="uq_webhook_dedup"),
    )

    id: int | None = Field(default=None, primary_key=True)
    provider: str = Field(default="mtn")
    provider_transaction_id: str = Field(index=True)
    status: str = Field(index=True)
    payload: str
    received_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
