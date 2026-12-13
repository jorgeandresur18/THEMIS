from datetime import date, datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, field_validator

Modality = Literal[
    "employment_contract", "professional_services_invoice", "verbal_agreement", "other", "unknown"
]
DATE_OPTIONS = tuple(date(year, month, 1) for year in (2024, 2025) for month in (1, 4, 7, 10))


class CaseFields(BaseModel):
    model_config = ConfigDict(extra="forbid")

    company_id: UUID | None = None
    declared_modality: Modality = "unknown"
    start_date: date | None = None
    end_date: date | None = None

    @field_validator("start_date", "end_date", mode="before")
    @classmethod
    def catalog_date(cls, value: object) -> date | None:
        if value is None:
            return None
        for option in DATE_OPTIONS:
            if value == option or value == option.isoformat():
                return option
        raise ValueError("Fecha fuera del catálogo sintético")


class CaseProvenance(BaseModel):
    code: Literal["SYN-CASEWORK"] = "SYN-CASEWORK"
    version: Literal["1.0.0"] = "1.0.0"
    verification_level: Literal["declared"] = "declared"


class Case(CaseFields):
    id: UUID
    dataset_kind: Literal["synthetic"]
    status: Literal["incomplete", "recorded"]
    provenance: CaseProvenance = CaseProvenance()
    created_at: datetime
    updated_at: datetime


class CasePage(BaseModel):
    items: list[Case]
    total: int
    page: int
    page_size: int
