import json
from decimal import Decimal
from typing import Literal
from uuid import UUID, uuid4

from sqlalchemy import Connection, text

from themis.dike.casework.finance_models import (
    Allocation,
    Obligation,
    ObligationFields,
    Payment,
    PaymentFields,
    VoidReason,
)

Resource = Literal["obligation", "payment"]

SELECT_OBLIGATIONS = """
    SELECT id, case_id, concept, period_start, period_end, due_date, amount::text,
           currency, verification_level, catalog_version, revision, created_at, updated_at
    FROM atlas.casework_obligations WHERE case_id=:case_id
"""
SELECT_PAYMENTS = """
    SELECT p.id, p.case_id, p.amount::text, p.currency, p.paid_on,
           p.voided_at, p.void_reason, p.allocated_amount::text,
           CASE WHEN p.voided_at IS NULL THEN (p.amount-p.allocated_amount)::text END
             AS unallocated_credit,
           p.verification_level, p.catalog_version, p.revision, p.created_at, p.updated_at,
           COALESCE((
               SELECT jsonb_agg(jsonb_build_object('obligation_id',a.obligation_id,
                                'amount',a.amount::text) ORDER BY a.obligation_id)
               FROM atlas.casework_allocations a WHERE a.case_id=p.case_id AND a.payment_id=p.id
           ), '[]'::jsonb) AS allocations
    FROM atlas.casework_payments p WHERE p.case_id=:case_id
"""


class Finance:
    def __init__(self, db: Connection, case_id: UUID, owner_id: UUID) -> None:
        self.db = db
        self.case_id = case_id
        self.owner_id = owner_id

    def obligations(self) -> list[Obligation]:
        rows = self.db.execute(
            text(SELECT_OBLIGATIONS + " ORDER BY created_at,id"), {"case_id": self.case_id}
        ).mappings()
        return [Obligation.model_validate(row) for row in rows]

    def payments(self) -> list[Payment]:
        rows = self.db.execute(
            text(SELECT_PAYMENTS + " ORDER BY p.created_at,p.id"), {"case_id": self.case_id}
        ).mappings()
        return [Payment.model_validate(row) for row in rows]

    def obligation(self, obligation_id: UUID) -> Obligation | None:
        row = (
            self.db.execute(
                text(SELECT_OBLIGATIONS + " AND id=:id"),
                {"case_id": self.case_id, "id": obligation_id},
            )
            .mappings()
            .one_or_none()
        )
        return Obligation.model_validate(row) if row else None

    def payment(self, payment_id: UUID, *, lock: bool = False) -> Payment | None:
        locking = " FOR UPDATE OF p" if lock else ""
        row = (
            self.db.execute(
                text(SELECT_PAYMENTS + " AND p.id=:id" + locking),
                {"case_id": self.case_id, "id": payment_id},
            )
            .mappings()
            .one_or_none()
        )
        return Payment.model_validate(row) if row else None

    def save_obligation(
        self, body: ObligationFields, obligation_id: UUID | None = None
    ) -> Obligation:
        params = body.model_dump() | {"amount": Decimal(body.amount), "case_id": self.case_id}
        if obligation_id is None:
            obligation_id = uuid4()
            statement = """
                INSERT INTO atlas.casework_obligations
                    (id,case_id,concept,amount,currency,period_start,period_end,due_date)
                VALUES (:id,:case_id,:concept,:amount,:currency,:period_start,:period_end,:due_date)
            """
        else:
            statement = """
                UPDATE atlas.casework_obligations SET concept=:concept,amount=:amount,
                    period_start=:period_start,period_end=:period_end,due_date=:due_date
                WHERE id=:id AND case_id=:case_id
            """
        self.db.execute(text(statement), params | {"id": obligation_id})
        item = self.obligation(obligation_id)
        assert item is not None
        return item

    def save_payment(self, body: PaymentFields, payment_id: UUID | None = None) -> Payment:
        params = body.model_dump() | {"amount": Decimal(body.amount), "case_id": self.case_id}
        if payment_id is None:
            payment_id = uuid4()
            statement = """
                INSERT INTO atlas.casework_payments (id,case_id,amount,currency,paid_on)
                VALUES (:id,:case_id,:amount,:currency,:paid_on)
            """
        else:
            statement = """
                UPDATE atlas.casework_payments SET amount=:amount,paid_on=:paid_on
                WHERE id=:id AND case_id=:case_id
            """
        self.db.execute(text(statement), params | {"id": payment_id})
        return self.existing_payment(payment_id)

    def existing_payment(self, payment_id: UUID) -> Payment:
        item = self.payment(payment_id)
        assert item is not None
        return item

    def void(self, payment_id: UUID, reason: VoidReason) -> Payment:
        self.db.execute(
            text("""
            UPDATE atlas.casework_payments SET voided_at=clock_timestamp(),void_reason=:reason
            WHERE id=:id AND case_id=:case_id
        """),
            {"id": payment_id, "case_id": self.case_id, "reason": reason},
        )
        return self.existing_payment(payment_id)

    def delete_obligation(self, obligation_id: UUID) -> str:
        return str(
            self.db.execute(
                text("SELECT atlas.delete_finance_obligation(:case_id,:id)"),
                {"case_id": self.case_id, "id": obligation_id},
            ).scalar_one()
        )

    def replace(self, payment_id: UUID, items: list[Allocation]) -> str:
        payload = json.dumps([item.model_dump(mode="json") for item in items])
        return str(
            self.db.execute(
                text("""
            SELECT atlas.replace_finance_allocations(:case_id,:id,CAST(:items AS jsonb))
        """),
                {"case_id": self.case_id, "id": payment_id, "items": payload},
            ).scalar_one()
        )
