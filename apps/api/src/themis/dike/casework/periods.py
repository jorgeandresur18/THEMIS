from datetime import date, datetime
from typing import Literal
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, field_validator
from sqlalchemy import Connection, text

Kind = Literal["work", "affiliation"]
Origin = Literal["SYN-SELF-REPORT"]
# A-03: common synthetic domain shared with affiliation evidence; inclusive civil days
# (America/Guayaquil). Consecutive periods meet without sharing a day, e.g. ... 03-31 | 04-01 ...
DATE_MIN = date(2024, 1, 1)
DATE_MAX = date(2025, 12, 31)


class WorkFields(BaseModel):
    model_config = ConfigDict(extra="forbid")

    start_date: date | None = None
    end_date: date | None = None

    @field_validator("start_date", "end_date", mode="before")
    @classmethod
    def domain_date(cls, value: object) -> date | None:
        if value is None:
            return None
        parsed = value if isinstance(value, date) else None
        if isinstance(value, str):
            try:
                parsed = date.fromisoformat(value)
            except ValueError:
                parsed = None
            if parsed is not None and parsed.isoformat() != value:
                parsed = None  # only the plain YYYY-MM-DD form is accepted
        if parsed is None or isinstance(parsed, datetime) or not DATE_MIN <= parsed <= DATE_MAX:
            raise ValueError("Fecha fuera del dominio sintético diario")
        return parsed


class AffiliationFields(WorkFields):
    declared_origin: Origin | None = None


class WorkPeriod(WorkFields):
    id: UUID
    case_id: UUID
    revision: int
    verification_level: Literal["declared"]
    catalog_code: Literal["SYN-CASEWORK-PERIODS"] = "SYN-CASEWORK-PERIODS"
    catalog_version: Literal["1.0.0"]
    created_at: datetime
    updated_at: datetime


class AffiliationPeriod(WorkPeriod):
    declared_origin: Origin | None


class WorkPeriods(BaseModel):
    items: list[WorkPeriod]
    date_min: date = DATE_MIN
    date_max: date = DATE_MAX


class AffiliationPeriods(BaseModel):
    items: list[AffiliationPeriod]
    date_min: date = DATE_MIN
    date_max: date = DATE_MAX


class Periods:
    def __init__(self, db: Connection, owner: UUID, case_id: UUID, kind: Kind) -> None:
        self.db = db
        self.owner = owner
        self.scope = {"owner": owner, "case_id": case_id}
        self.table = f"atlas.casework_{kind}_periods"
        self.affiliation = kind == "affiliation"

    def items(self, period_id: UUID | None = None) -> list[WorkPeriod]:
        origin_column = ", declared_origin" if self.affiliation else ""
        item_filter = "AND p.id=:id" if period_id is not None else ""
        rows = self.db.execute(
            text(f"""
                SELECT id,case_id,revision,start_date,end_date,verification_level,catalog_version,
                       created_at,recorded_at AS updated_at {origin_column}
                FROM (
                    SELECT DISTINCT ON (p.id) p.*,
                           first_value(p.recorded_at) OVER (
                               PARTITION BY p.id ORDER BY p.revision
                           ) AS created_at
                    FROM {self.table} p
                    JOIN atlas.casework_cases c ON c.id=p.case_id
                    WHERE p.case_id=:case_id AND c.owner_id=:owner AND c.deleted_at IS NULL
                      {item_filter}
                    ORDER BY p.id,p.revision DESC
                ) latest
                WHERE NOT removed ORDER BY start_date NULLS LAST,end_date NULLS LAST,id
            """),
            self.scope | {"id": period_id},
        ).mappings()
        schema = AffiliationPeriod if self.affiliation else WorkPeriod
        return [schema.model_validate(row) for row in rows]

    def append(
        self,
        fields: WorkFields,
        current: WorkPeriod | None = None,
        *,
        removed: bool = False,
    ) -> WorkPeriod | None:
        period_id = current.id if current else uuid4()
        origin_column = ",declared_origin" if self.affiliation else ""
        origin_parameter = ",:declared_origin" if self.affiliation else ""
        self.db.execute(
            text(f"""
                INSERT INTO {self.table}
                    (case_id,id,revision,start_date,end_date,removed{origin_column})
                SELECT id,:id,:revision,:start_date,:end_date,:removed{origin_parameter}
                FROM atlas.casework_cases
                WHERE id=:case_id AND owner_id=:owner AND deleted_at IS NULL
            """),
            self.scope
            | fields.model_dump()
            | {
                "id": period_id,
                "revision": current.revision + 1 if current else 1,
                "removed": removed,
            },
        )
        if removed:
            return None
        return self.items(period_id)[0]
