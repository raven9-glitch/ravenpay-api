"""Configuration loaded from environment variables."""

from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Config:
    database_url: str
    api_keys: set[str]
    mtn_subscription_key: str | None = None
    mtn_disbursement_subscription_key: str | None = None
    mtn_api_user: str | None = None
    mtn_api_key: str | None = None
    mtn_environment: str = "sandbox"
    version: str = "0.1.0"

    @classmethod
    def from_env(cls) -> Config:
        raw_keys = os.environ.get("API_KEYS", "dev-key-1")
        keys = {k.strip() for k in raw_keys.split(",") if k.strip()}
        return cls(
            database_url=os.environ.get("DATABASE_URL", "sqlite:///./dev.db"),
            api_keys=keys,
            mtn_subscription_key=os.environ.get("MTN_SUBSCRIPTION_KEY") or None,
            mtn_disbursement_subscription_key=os.environ.get(
                "MTN_DISBURSEMENT_SUBSCRIPTION_KEY"
            ) or None,
            mtn_api_user=os.environ.get("MTN_API_USER") or None,
            mtn_api_key=os.environ.get("MTN_API_KEY") or None,
            mtn_environment=os.environ.get("MTN_ENVIRONMENT", "sandbox"),
        )
