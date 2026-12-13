from uuid import UUID, uuid4

from sqlalchemy import Connection, text
from sqlalchemy.engine import RowMapping

from themis.dike.casework.models import Case, CaseFields

FIELDS = (
    "id, company_id, declared_modality, start_date, end_date, dataset_kind, created_at, updated_at"
)
SCOPE = "owner_id=:owner AND deleted_at IS NULL"


def case_record(row: RowMapping) -> Case:
    recorded = (
        row["company_id"] is not None
        and row["start_date"] is not None
        and row["declared_modality"] != "unknown"
    )
    return Case.model_validate({**row, "status": "recorded" if recorded else "incomplete"})


class Cases:
    def __init__(self, db: Connection, owner_id: UUID) -> None:
        self.db = db
        self.owner_id = owner_id

    def list(self, page: int, size: int) -> tuple[list[Case], int]:
        total = self.db.execute(
            text(f"SELECT count(*) FROM atlas.casework_cases WHERE {SCOPE}"),
            {"owner": self.owner_id},
        ).scalar_one()
        rows = self.db.execute(
            text(f"""
            SELECT {FIELDS} FROM atlas.casework_cases WHERE {SCOPE}
            ORDER BY created_at DESC, id LIMIT :size OFFSET :offset
        """),
            {"owner": self.owner_id, "size": size, "offset": (page - 1) * size},
        ).mappings()
        return [case_record(row) for row in rows], int(total)

    def get(self, case_id: UUID, *, lock: bool = False) -> Case | None:
        locking = " FOR UPDATE" if lock else ""
        row = (
            self.db.execute(
                text(f"""
            SELECT {FIELDS} FROM atlas.casework_cases WHERE {SCOPE} AND id=:id{locking}
        """),
                {"owner": self.owner_id, "id": case_id},
            )
            .mappings()
            .one_or_none()
        )
        return case_record(row) if row else None

    def create(self, values: CaseFields) -> Case:
        row = (
            self.db.execute(
                text(f"""
            INSERT INTO atlas.casework_cases
                (id, owner_id, company_id, declared_modality, start_date, end_date)
            VALUES (:id, :owner, :company_id, :declared_modality, :start_date, :end_date)
            RETURNING {FIELDS}
        """),
                {"owner": self.owner_id, "id": uuid4(), **values.model_dump()},
            )
            .mappings()
            .one()
        )
        return case_record(row)

    def update(self, case_id: UUID, values: CaseFields) -> Case:
        row = (
            self.db.execute(
                text(f"""
            UPDATE atlas.casework_cases
            SET company_id=:company_id, declared_modality=:declared_modality,
                start_date=:start_date, end_date=:end_date,
                updated_at=greatest(updated_at, clock_timestamp())
            WHERE {SCOPE} AND id=:id RETURNING {FIELDS}
        """),
                {"owner": self.owner_id, "id": case_id, **values.model_dump()},
            )
            .mappings()
            .one()
        )
        return case_record(row)
