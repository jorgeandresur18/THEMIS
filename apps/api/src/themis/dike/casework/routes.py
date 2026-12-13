from datetime import UTC, datetime
from secrets import compare_digest
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Query, Request, Response
from fastapi.responses import JSONResponse
from sqlalchemy import Connection, Engine

from themis.core.problems import Problem, problem
from themis.dike.audit import Outcome, record
from themis.dike.casework.models import Case, CaseFields, CasePage
from themis.dike.casework.repository import Cases
from themis.dike.directory import has_synthetic_company
from themis.dike.identity.routes import current, pre_session, touch
from themis.dike.identity.security import token_digest
from themis.dike.lifecycle.confirmation import DeletionConfirmation, confirm

router = APIRouter(
    prefix="/v1/cases",
    responses={401: {"model": Problem}, 403: {"model": Problem}, 503: {"model": Problem}},
)


def audit(
    db: Connection,
    request: Request,
    action: str,
    outcome: Outcome,
    actor: UUID | None,
    target: UUID | None = None,
) -> None:
    record(
        db,
        request.state.request_id,
        action,
        outcome,
        actor=actor,
        role="worker" if getattr(request.state, "case_worker", False) else None,
        target_type="case",
        target=target,
    )


def authorize(db: Connection, request: Request, action: str) -> Cases | JSONResponse:
    now = datetime.now(UTC)
    session = current(db, request, now)
    if session is None:
        audit(db, request, action, "denied", None)
        return problem(request, 401, "unauthenticated", "Sesión requerida")
    owner_id = session.user.id
    if "worker" not in session.user.roles:
        audit(db, request, action, "denied", owner_id)
        return problem(request, 403, "forbidden", "Permiso insuficiente")
    request.state.case_worker = True
    if request.method in {"POST", "PATCH", "PUT", "DELETE"}:
        failure = pre_session(request)
        csrf = token_digest(request.headers.get("x-csrf-token"))
        if failure is None and (csrf is None or not compare_digest(csrf, session.csrf_hash)):
            failure = problem(request, 403, "csrf_failed", "Validación de solicitud fallida")
        if failure is not None:
            audit(db, request, action, "denied", owner_id)
            return failure
    touch(db, session, now)
    return Cases(db, owner_id)


def invalid_fields(db: Connection, fields: CaseFields) -> bool:
    return (
        fields.start_date is not None
        and fields.end_date is not None
        and fields.end_date < fields.start_date
    ) or (fields.company_id is not None and not has_synthetic_company(db, fields.company_id))


@router.post("", status_code=201, response_model=Case, responses={415: {"model": Problem}})
def create_case(body: CaseFields, request: Request) -> Case | Response:
    engine: Engine = request.app.state.engine
    action = "case.create"
    with engine.begin() as db:
        repo = authorize(db, request, action)
        if isinstance(repo, Response):
            return repo
        if invalid_fields(db, body):
            audit(db, request, action, "denied", repo.owner_id)
            return problem(request, 422, "validation_error", "Opciones sintéticas no válidas")
        case = repo.create(body)
        audit(db, request, action, "success", repo.owner_id, case.id)
        return case


@router.get("", response_model=CasePage)
def list_cases(
    request: Request,
    page: Annotated[int, Query(ge=1, le=100_000)] = 1,
    page_size: Annotated[int, Query(ge=1, le=50)] = 20,
) -> CasePage | Response:
    engine: Engine = request.app.state.engine
    action = "case.read"
    with engine.begin() as db:
        repo = authorize(db, request, action)
        if isinstance(repo, Response):
            return repo
        items, total = repo.list(page, page_size)
        audit(db, request, action, "success", repo.owner_id)
        return CasePage(items=items, total=total, page=page, page_size=page_size)


@router.get("/{case_id}", response_model=Case, responses={404: {"model": Problem}})
def get_case(case_id: UUID, request: Request) -> Case | Response:
    engine: Engine = request.app.state.engine
    action = "case.read"
    with engine.begin() as db:
        repo = authorize(db, request, action)
        if isinstance(repo, Response):
            return repo
        case = repo.get(case_id)
        if case is None:
            audit(db, request, action, "denied", repo.owner_id)
            return problem(request, 404, "not_found", "Expediente no disponible")
        audit(db, request, action, "success", repo.owner_id, case.id)
        return case


@router.patch(
    "/{case_id}",
    response_model=Case,
    responses={404: {"model": Problem}, 415: {"model": Problem}},
)
def update_case(case_id: UUID, body: CaseFields, request: Request) -> Case | Response:
    engine: Engine = request.app.state.engine
    action = "case.update"
    with engine.begin() as db:
        repo = authorize(db, request, action)
        if isinstance(repo, Response):
            return repo
        case = repo.get(case_id, lock=True)
        if case is None:
            audit(db, request, action, "denied", repo.owner_id)
            return problem(request, 404, "not_found", "Expediente no disponible")
        original = case.model_dump(include=set(CaseFields.model_fields))
        changes = body.model_dump(exclude_unset=True)
        fields = CaseFields.model_validate(original | changes)
        if not changes or invalid_fields(db, fields):
            audit(db, request, action, "denied", repo.owner_id, case.id)
            return problem(request, 422, "validation_error", "Opciones sintéticas no válidas")
        updated = repo.update(case.id, fields)
        audit(db, request, action, "success", repo.owner_id, case.id)
        return updated


@router.delete(
    "/{case_id}",
    status_code=204,
    responses={404: {"model": Problem}, 415: {"model": Problem}},
)
def delete_case(case_id: UUID, _body: DeletionConfirmation, request: Request) -> Response:
    engine: Engine = request.app.state.engine
    action = "case.delete"
    with engine.begin() as db:
        repo = authorize(db, request, action)
        if isinstance(repo, Response):
            return repo
        if repo.get(case_id, lock=True) is None:
            audit(db, request, action, "denied", repo.owner_id)
            return problem(request, 404, "not_found", "Expediente no disponible")
        confirm(db, request, "case", case_id)
        audit(db, request, action, "success", repo.owner_id, case_id)
    return Response(status_code=204)
