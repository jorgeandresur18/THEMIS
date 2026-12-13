from datetime import date, datetime
from decimal import Decimal
from typing import Annotated, Literal
from uuid import UUID

from pydantic import AfterValidator, BaseModel, BeforeValidator, ConfigDict, StringConstraints

from themis.dike.casework.models import DATE_OPTIONS

AMOUNTS = tuple(
    Decimal(raw)
    for raw in (
        "0.00",
        "0.01",
        "10.00",
        "25.00",
        "50.00",
        "60.00",
        "75.00",
        "90.00",
        "100.00",
        "110.00",
        "125.00",
        "150.00",
        "160.00",
        "190.00",
        "200.00",
        "250.00",
        "300.00",
        "310.00",
        "500.00",
        "600.00",
        "9999999999.99",
    )
)
FINANCE_DATES = tuple(
    sorted((*DATE_OPTIONS, *(date(2024, m, d) for m in (4, 7) for d in (10, 20))))
)
Concept = Literal["agreed_remuneration", "other_agreed_payment"]
VoidReason = Literal["duplicate", "entry_error"]


def synthetic_day(value: object) -> object:
    if value is None or any(value in (day, day.isoformat()) for day in FINANCE_DATES):
        return value
    raise ValueError("Fecha fuera del catálogo sintético")


def synthetic_amount(value: str) -> str:
    money = Decimal(value)
    if money not in AMOUNTS:
        raise ValueError("Importe fuera del catálogo sintético")
    return f"{money:.2f}"


def positive(value: str) -> str:
    if Decimal(value) <= 0:
        raise ValueError("Importe no positivo")
    return value


Money = Annotated[
    str,
    StringConstraints(strict=True, pattern=r"^[0-9]{1,10}(\.[0-9]{1,2})?$"),
    AfterValidator(synthetic_amount),
]
PositiveMoney = Annotated[Money, AfterValidator(positive)]
SyntheticDay = Annotated[date | None, BeforeValidator(synthetic_day)]


class Closed(BaseModel):
    model_config = ConfigDict(extra="forbid")


class ObligationFields(Closed):
    concept: Concept
    amount: Money
    currency: Literal["USD"] = "USD"
    period_start: SyntheticDay = None
    period_end: SyntheticDay = None
    due_date: SyntheticDay = None


class ObligationPatch(Closed):
    concept: Concept | None = None
    amount: Money | None = None
    period_start: SyntheticDay = None
    period_end: SyntheticDay = None
    due_date: SyntheticDay = None


class PaymentFields(Closed):
    amount: PositiveMoney
    currency: Literal["USD"] = "USD"
    paid_on: SyntheticDay = None


class PaymentPatch(Closed):
    amount: PositiveMoney | None = None
    paid_on: SyntheticDay = None


class Allocation(Closed):
    obligation_id: UUID
    amount: PositiveMoney


class VoidPayment(Closed):
    reason: VoidReason


class Metadata(BaseModel):
    id: UUID
    case_id: UUID
    verification_level: Literal["declared"]
    catalog_code: Literal["SYN-CASEWORK-FINANCE"] = "SYN-CASEWORK-FINANCE"
    catalog_version: Literal["1.0.0"]
    revision: int
    created_at: datetime
    updated_at: datetime


class Obligation(Metadata):
    concept: Concept
    amount: str
    currency: Literal["USD"]
    period_start: date | None
    period_end: date | None
    due_date: date | None


class Payment(Metadata):
    amount: str
    currency: Literal["USD"]
    paid_on: date | None
    voided_at: datetime | None
    void_reason: VoidReason | None
    allocated_amount: str
    unallocated_credit: str | None
    allocations: list[Allocation]


class FinanceOptions(BaseModel):
    amounts: tuple[str, ...] = tuple(f"{amount:.2f}" for amount in AMOUNTS)
    dates: tuple[date, ...] = FINANCE_DATES


class Obligations(BaseModel):
    items: list[Obligation]
    options: FinanceOptions = FinanceOptions()


class Payments(BaseModel):
    items: list[Payment]
