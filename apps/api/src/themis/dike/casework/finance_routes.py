from collections.abc import Iterator
from contextlib import contextmanager
from decimal import Decimal
from uuid import UUID

from fastapi import APIRouter, Request, Response
from pydantic import BaseModel, ValidationError
from sqlalchemy import Engine

from themis.core.problems import Problem, problem
from themis.dike.audit import record
from themis.dike.casework.finance_models import (
    Allocation,
    Obligation,
    ObligationFields,
    ObligationPatch,
    Obligations,
    Payment,
    PaymentFields,
    PaymentPatch,
    Payments,
    VoidPayment,
)
from themis.dike.casework.finance_repository import Finance, Resource
from themis.dike.casework.routes import audit, authorize

router = APIRouter(
    prefix="/v1/cases/{case_id}",
    responses={
        401: {"model": Problem},
        403: {"model": Problem},
        404: {"model": Problem},
        409: {"model": Problem},
        415: {"model": Problem},
        503: {"model": Problem},
    },
)


@contextmanager
def access(request: Request, case_id: UUID, action: str) -> Iterator[Finance | Response]:
    engine: Engine = request.app.state.engine
    request.state.casework_audit = action
    with engine.begin() as db:
        cases = authorize(db, request, action)
        if isinstance(cases, Response):
            yield cases
        elif cases.get(case_id, lock=request.method != "GET") is None:
            audit(db, request, action, "denied", cases.owner_id)
            yield problem(request, 404, "not_found", "Recurso no disponible")
        else:
            yield Finance(db, case_id, cases.owner_id)


def reject(request: Request, repo: Finance, action: str, resource: Resource, code: str) -> Response:
    record(
        repo.db,
        request.state.request_id,
        action,
        "denied",
        actor=repo.owner_id,
        role="worker",
        target_type=resource,
    )
    status, title = {
        "invalid": (422, "Opciones sintéticas no válidas"),
        "not_found": (404, "Recurso no disponible"),
        "conflict": (409, "La operación no es compatible con el registro actual"),
    }[code]
    return problem(request, status, code, title)


def success(
    request: Request, repo: Finance, action: str, resource: Resource, target: UUID | None = None
) -> None:
    record(
        repo.db,
        request.state.request_id,
        action,
        "success",
        actor=repo.owner_id,
        role="worker",
        target_type=resource,
        target=target,
    )


def merge[Fields: BaseModel](
    schema: type[Fields], current: BaseModel, patch: BaseModel
) -> Fields | None:
    changes = patch.model_dump(exclude_unset=True)
    if not changes:
        return None
    try:
        return schema.model_validate(current.model_dump(include=set(schema.model_fields)) | changes)
    except ValidationError:
        return None


def valid_period(fields: ObligationFields) -> bool:
    return (
        fields.period_start is None
        or fields.period_end is None
        or fields.period_start <= fields.period_end
    )


@router.get("/obligations", response_model=Obligations)
def list_obligations(case_id: UUID, request: Request) -> Obligations | Response:
    action = "obligation.read"
    with access(request, case_id, action) as repo:
        if isinstance(repo, Response):
            return repo
        result = Obligations(items=repo.obligations())
        success(request, repo, action, "obligation")
        return result


@router.post("/obligations", status_code=201, response_model=Obligation)
def create_obligation(
    case_id: UUID, request: Request, body: ObligationFields
) -> Obligation | Response:
    action = "obligation.create"
    with access(request, case_id, action) as repo:
        if isinstance(repo, Response):
            return repo
        if not valid_period(body):
            return reject(request, repo, action, "obligation", "invalid")
        item = repo.save_obligation(body)
        success(request, repo, action, "obligation", item.id)
        return item


@router.patch("/obligations/{obligation_id}", response_model=Obligation)
def update_obligation(
    case_id: UUID,
    obligation_id: UUID,
    request: Request,
    body: ObligationPatch,
) -> Obligation | Response:
    action = "obligation.update"
    with access(request, case_id, action) as repo:
        if isinstance(repo, Response):
            return repo
        item = repo.obligation(obligation_id)
        if item is None:
            return reject(request, repo, action, "obligation", "not_found")
        values = merge(ObligationFields, item, body)
        if values is None or not valid_period(values):
            return reject(request, repo, action, "obligation", "invalid")
        updated = repo.save_obligation(values, item.id)
        success(request, repo, action, "obligation", item.id)
        return updated


@router.delete("/obligations/{obligation_id}", status_code=204)
def delete_obligation(case_id: UUID, obligation_id: UUID, request: Request) -> Response:
    action = "obligation.delete"
    with access(request, case_id, action) as repo:
        if isinstance(repo, Response):
            return repo
        result = repo.delete_obligation(obligation_id)
        if result != "ok":
            return reject(request, repo, action, "obligation", result)
        success(request, repo, action, "obligation", obligation_id)
        return Response(status_code=204)


@router.get("/payments", response_model=Payments)
def list_payments(case_id: UUID, request: Request) -> Payments | Response:
    action = "payment.read"
    with access(request, case_id, action) as repo:
        if isinstance(repo, Response):
            return repo
        result = Payments(items=repo.payments())
        success(request, repo, action, "payment")
        return result


@router.post("/payments", status_code=201, response_model=Payment)
def create_payment(case_id: UUID, request: Request, body: PaymentFields) -> Payment | Response:
    action = "payment.create"
    with access(request, case_id, action) as repo:
        if isinstance(repo, Response):
            return repo
        item = repo.save_payment(body)
        success(request, repo, action, "payment", item.id)
        return item


@router.patch("/payments/{payment_id}", response_model=Payment)
def update_payment(
    case_id: UUID,
    payment_id: UUID,
    request: Request,
    body: PaymentPatch,
) -> Payment | Response:
    action = "payment.update"
    with access(request, case_id, action) as repo:
        if isinstance(repo, Response):
            return repo
        item = repo.payment(payment_id, lock=True)
        if item is None:
            return reject(request, repo, action, "payment", "not_found")
        values = merge(PaymentFields, item, body)
        if values is None:
            return reject(request, repo, action, "payment", "invalid")
        if item.voided_at is not None or Decimal(values.amount) < Decimal(item.allocated_amount):
            return reject(request, repo, action, "payment", "conflict")
        updated = repo.save_payment(values, item.id)
        success(request, repo, action, "payment", item.id)
        return updated


@router.post("/payments/{payment_id}/void", response_model=Payment)
def void_payment(
    case_id: UUID,
    payment_id: UUID,
    request: Request,
    body: VoidPayment,
) -> Payment | Response:
    action = "payment.void"
    with access(request, case_id, action) as repo:
        if isinstance(repo, Response):
            return repo
        item = repo.payment(payment_id, lock=True)
        if item is None:
            return reject(request, repo, action, "payment", "not_found")
        if item.voided_at is not None:
            return reject(request, repo, action, "payment", "conflict")
        updated = repo.void(item.id, body.reason)
        success(request, repo, action, "payment", item.id)
        return updated


@router.put("/payments/{payment_id}/allocations", response_model=Payment)
def replace_allocations(
    case_id: UUID,
    payment_id: UUID,
    request: Request,
    body: list[Allocation],
) -> Payment | Response:
    action = "allocation.replace"
    with access(request, case_id, action) as repo:
        if isinstance(repo, Response):
            return repo
        if len({item.obligation_id for item in body}) != len(body):
            return reject(request, repo, action, "payment", "invalid")
        result = repo.replace(payment_id, body)
        if result != "ok":
            return reject(request, repo, action, "payment", result)
        success(request, repo, action, "payment", payment_id)
        return repo.existing_payment(payment_id)
