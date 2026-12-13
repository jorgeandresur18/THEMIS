import re
import unicodedata
from datetime import date
from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, Query, Request
from fastapi.responses import Response
from pydantic import BaseModel
from sqlalchemy import Connection, Engine, text
from sqlalchemy.engine import RowMapping

from themis.core.problems import Problem, problem

Sector = Literal["manufacturing", "commerce", "services"]
Province = Literal["Azuay", "Guayas", "Pichincha"]
Status = Literal["active", "inactive", "unknown"]

router = APIRouter(prefix="/v1/companies", responses={503: {"model": Problem}})


class Provenance(BaseModel):
    source_code: str = "SYN-DIRECTORY"
    source_version: str = "1.0.0"
    source_updated_at: date = date(2026, 12, 13)


class Company(BaseModel):
    id: UUID
    tax_id: str
    tax_id_kind: Literal["synthetic"] = "synthetic"
    legal_name: str
    sector_code: Sector
    province: Province
    tax_status: Literal["active", "inactive"] | None
    is_synthetic: Literal[True] = True
    provenance: Provenance = Provenance()


def catalog_rows(db: Connection) -> list[RowMapping]:
    return list(
        db.execute(
            text("""
        SELECT catalog_number, tax_id, legal_name, sector_code, province, tax_status
        FROM atlas.directory_companies ORDER BY catalog_number
    """)
        ).mappings()
    )


def has_synthetic_company(db: Connection, company_id: UUID) -> bool:
    return (
        db.execute(
            text("SELECT 1 FROM atlas.directory_companies WHERE id=:id"), {"id": company_id}
        ).scalar_one_or_none()
        is not None
    )


def company_record(row: RowMapping) -> Company:
    return Company.model_validate(
        {
            **row,
            "provenance": {
                "source_code": row["source_code"],
                "source_version": row["source_version"],
                "source_updated_at": row["source_updated_at"],
            },
        }
    )


class CompanyPage(BaseModel):
    items: list[Company]
    total: int
    page: int
    page_size: int


def normalize_name(value: str) -> str:
    decomposed = unicodedata.normalize("NFD", value.strip())
    return "".join(char for char in decomposed if not unicodedata.combining(char)).casefold()


@router.get("", response_model=CompanyPage)
def companies(
    request: Request,
    tax_id: Annotated[str | None, Query(max_length=13)] = None,
    q: Annotated[str | None, Query(max_length=400)] = None,
    sector_code: Sector | None = None,
    province: Province | None = None,
    tax_status: Status | None = None,
    page: Annotated[int, Query(ge=1, le=100_000)] = 1,
    page_size: Annotated[int, Query(ge=1, le=50)] = 20,
) -> CompanyPage | Response:
    term = normalize_name(q) if q is not None else None
    if (
        (tax_id is not None and q is not None)
        or (tax_id is not None and not re.fullmatch(r"SYN[0-9]{10}", tax_id))
        or (term is not None and (not 3 <= len(term) <= 100 or "\x00" in term))
    ):
        return problem(request, 422, "validation_error", "Búsqueda no válida")

    # Escape LIKE metacharacters so queries remain literal and index-compatible.
    pattern = (
        None
        if term is None
        else "%" + (term.replace("!", "!!").replace("%", "!%").replace("_", "!_")) + "%"
    )
    filters = {
        "tax_id": ("tax_id = :tax_id", tax_id),
        "pattern": ("legal_name_norm LIKE :pattern ESCAPE '!'", pattern),
        "sector_code": ("sector_code = :sector_code", sector_code),
        "province": ("province = :province", province),
        "tax_status": (
            "tax_status IS NOT DISTINCT FROM NULLIF(:tax_status, 'unknown')",
            tax_status,
        ),
    }
    conditions = [condition for condition, value in filters.values() if value is not None]
    where = " WHERE " + " AND ".join(conditions) if conditions else ""
    params = {key: value for key, (_, value) in filters.items() if value is not None}
    engine: Engine = request.app.state.engine
    with engine.connect() as db:
        total = db.execute(
            text(f"SELECT count(*) FROM atlas.directory_current{where}"), params
        ).scalar_one()
        rows = db.execute(
            text(f"""
                SELECT id, tax_id, legal_name, sector_code, province, tax_status,
                       source_code, source_version, source_updated_at
                FROM atlas.directory_current{where}
                ORDER BY legal_name_norm, id LIMIT :size OFFSET :offset
            """),
            {**params, "size": page_size, "offset": (page - 1) * page_size},
        ).mappings()
        return CompanyPage(
            items=[company_record(row) for row in rows],
            total=total,
            page=page,
            page_size=page_size,
        )


@router.get("/{company_id}", response_model=Company, responses={404: {"model": Problem}})
def company(company_id: UUID, request: Request) -> Company | Response:
    engine: Engine = request.app.state.engine
    with engine.connect() as db:
        row = (
            db.execute(
                text("""
            SELECT id, tax_id, legal_name, sector_code, province, tax_status,
                   source_code, source_version, source_updated_at
            FROM atlas.directory_current WHERE id = :id
        """),
                {"id": company_id},
            )
            .mappings()
            .one_or_none()
        )
    if row is None:
        return problem(request, 404, "not_found", "Sociedad no disponible")
    return company_record(row)
