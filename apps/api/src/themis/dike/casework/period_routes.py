from collections.abc import Iterator
from contextlib import contextmanager
from uuid import UUID

from fastapi import APIRouter, Request, Response
from sqlalchemy import Engine

from themis.core.problems import Problem, problem
from themis.dike.casework.periods import (
    AffiliationFields,
    AffiliationPeriod,
    AffiliationPeriods,
    Kind,
    Periods,
    WorkFields,
    WorkPeriod,
    WorkPeriods,
)
from themis.dike.casework.routes import audit, authorize

router = APIRouter(
    prefix="/v1/cases/{case_id}",
    responses={status: {"model": Problem} for status in (401, 403, 404, 415, 422, 503)},
)


@contextmanager
def access(
    request: Request, case_id: UUID, kind: Kind, action: str
) -> Iterator[Periods | Response]:
    engine: Engine = request.app.state.engine
    request.state.casework_audit = action
    with engine.begin() as db:
        cases = authorize(db, request, action)
        if isinstance(cases, Response):
            yield cases
        elif cases.get(case_id, lock=request.method != "GET") is None:
            audit(db, request, action, "denied", cases.owner_id)
            yield missing(request)
        else:
            yield Periods(db, cases.owner_id, case_id, kind)


def missing(request: Request) -> Response:
    return problem(request, 404, "not_found", "Recurso no disponible")


def listing(
    request: Request,
    case_id: UUID,
    kind: Kind,
) -> WorkPeriods | AffiliationPeriods | Response:
    with access(request, case_id, kind, "case.read") as repo:
        if isinstance(repo, Response):
            return repo
        items = repo.items()
        audit(repo.db, request, "case.read", "success", repo.owner, case_id)
        if kind == "affiliation":
            return AffiliationPeriods(
                items=[item for item in items if isinstance(item, AffiliationPeriod)]
            )
        return WorkPeriods(items=items)


def write(
    request: Request,
    case_id: UUID,
    kind: Kind,
    body: WorkFields | None,
    period_id: UUID | None = None,
) -> WorkPeriod | Response:
    action = "case.update"
    with access(request, case_id, kind, action) as repo:
        if isinstance(repo, Response):
            return repo
        current = None
        if period_id is not None:
            items = repo.items(period_id)
            if not items:
                audit(repo.db, request, action, "denied", repo.owner)
                return missing(request)
            current = items[0]
        schema = AffiliationFields if kind == "affiliation" else WorkFields
        fields = current.model_dump(include=set(schema.model_fields)) if current else {}
        if body is not None:
            fields.update(body.model_dump(exclude_unset=True))
        values = schema.model_validate(fields)
        if (
            values.start_date is not None
            and values.end_date is not None
            and values.start_date > values.end_date
        ):
            audit(repo.db, request, action, "denied", repo.owner, case_id)
            return problem(request, 422, "validation_error", "El fin precede al inicio")
        result = repo.append(values, current, removed=body is None)
        audit(repo.db, request, action, "success", repo.owner, case_id)
        return result if result is not None else Response(status_code=204)


@router.get("/work-periods", response_model=WorkPeriods)
def list_work(request: Request, case_id: UUID) -> WorkPeriods | AffiliationPeriods | Response:
    return listing(request, case_id, "work")


@router.post("/work-periods", response_model=WorkPeriod, status_code=201)
def create_work(request: Request, case_id: UUID, body: WorkFields) -> WorkPeriod | Response:
    return write(request, case_id, "work", body)


@router.patch("/work-periods/{period_id}", response_model=WorkPeriod)
def update_work(
    request: Request,
    case_id: UUID,
    period_id: UUID,
    body: WorkFields,
) -> WorkPeriod | Response:
    return write(request, case_id, "work", body, period_id)


@router.delete("/work-periods/{period_id}", response_model=None, status_code=204)
def remove_work(request: Request, case_id: UUID, period_id: UUID) -> WorkPeriod | Response:
    return write(request, case_id, "work", None, period_id)


@router.get("/affiliation-periods", response_model=AffiliationPeriods)
def list_affiliation(
    request: Request,
    case_id: UUID,
) -> WorkPeriods | AffiliationPeriods | Response:
    return listing(request, case_id, "affiliation")


@router.post("/affiliation-periods", response_model=AffiliationPeriod, status_code=201)
def create_affiliation(
    request: Request,
    case_id: UUID,
    body: AffiliationFields,
) -> WorkPeriod | Response:
    return write(request, case_id, "affiliation", body)


@router.patch("/affiliation-periods/{period_id}", response_model=AffiliationPeriod)
def update_affiliation(
    request: Request,
    case_id: UUID,
    period_id: UUID,
    body: AffiliationFields,
) -> WorkPeriod | Response:
    return write(request, case_id, "affiliation", body, period_id)


@router.delete("/affiliation-periods/{period_id}", response_model=None, status_code=204)
def remove_affiliation(request: Request, case_id: UUID, period_id: UUID) -> WorkPeriod | Response:
    return write(request, case_id, "affiliation", None, period_id)
