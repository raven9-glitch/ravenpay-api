#!/usr/bin/env python
"""Reconciliation job — poll pending transactions, catch missing webhooks."""

from __future__ import annotations

import os
from datetime import UTC, datetime, timedelta

from ravenpay import MTNAdapter, MTNCredentials, RavenPay
from ravenpay.core.exceptions import ProviderError
from sqlmodel import Session, select

from app.db import get_engine
from app.models import Transaction

PENDING_WINDOW_MINUTES = 5


def main() -> None:
    creds = MTNCredentials(
        subscription_key=os.environ["MTN_SUBSCRIPTION_KEY"],
        api_user=os.environ["MTN_API_USER"],
        api_key=os.environ["MTN_API_KEY"],
        environment=os.environ.get("MTN_ENVIRONMENT", "sandbox"),
        disbursement_subscription_key=os.environ.get(
            "MTN_DISBURSEMENT_SUBSCRIPTION_KEY"
        ) or None,
    )
    client = RavenPay({"mtn": MTNAdapter(creds)})

    cutoff = datetime.now(UTC) - timedelta(minutes=PENDING_WINDOW_MINUTES)

    with Session(get_engine()) as session:
        stuck = session.exec(
            select(Transaction).where(
                Transaction.status == "pending",
                Transaction.updated_at < cutoff,
                Transaction.provider_transaction_id.is_not(None),
            )
        ).all()

        print(f"Found {len(stuck)} stuck pending transaction(s)")

        for tx in stuck:
            ref = tx.provider_transaction_id or ""
            try:
                fresh = client.get_status("mtn", ref)
            except ProviderError as e:
                print(f"  {tx.reference} — provider error {e.status_code}: {e}")
                continue

            print(f"  {tx.reference} → {fresh.status.value}")
            tx.status = fresh.status.value
            if fresh.provider_financial_id:
                tx.provider_financial_id = fresh.provider_financial_id
            tx.updated_at = datetime.now(UTC)
            session.add(tx)

        session.commit()
    print("Reconciliation complete.")


if __name__ == "__main__":
    main()
