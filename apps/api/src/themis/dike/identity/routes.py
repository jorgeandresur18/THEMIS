from dataclasses import asdict
from datetime import UTC, datetime
from secrets import compare_digest
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Query, Request, Response
from fastapi.responses import JSONResponse
from pydantic import AwareDatetime, BaseModel, ConfigDict, Field
from sqlalchemy import Connection, Engine, text

from themis.core.problems import Problem, problem
from themis.dike.audit import list_events, record
from themis.dike.identity import service
from themis.dike.identity.security import catalog_email, token_digest
from themis.dike.identity.service import LIFETIME, Session
from themis.dike.lifecycle.confirmation import DeletionConfirmation, confirm

router = APIRouter(responses={503: {"model": Problem}})


class Credentials(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    email: str = Field(max_length=254)
    password: str = Field(max_length=128, repr=False)


class Invitation(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    token: str = Field(max_length=43, repr=False)


class Account(BaseModel):
    id: UUID
    email: str
    roles: list[str]


class Accepted(BaseModel):
    user: Account


class AuditEvent(BaseModel):
    id: int
    occurred_at: datetime
    actor_id: UUID | None
    actor_role: str | None
    action: str
    target_type: str | None
    target_id: UUID | None
    outcome: str
    request_id: UUID
    metadata: dict[str, str]


class AuditPage(BaseModel):
    items: list[AuditEvent]
    total: int
    page: int
    page_size: int


def origin_ok(request: Request) -> bool:
    return request.headers.get("origin") in request.app.state.allowed_origins


def cookie(request: Request, kind: str) -> str:
    return f"{request.app.state.cookie_prefix}_{kind}"


def pre_session(request: Request) -> JSONResponse | None:
    if not origin_ok(request):
        return problem(request, 403, "csrf_failed", "Origen no autorizado")
    if (
        request.headers.get("content-type", "").split(";", 1)[0].strip().lower()
        != "application/json"
    ):
        return problem(request, 415, "unsupported_media", "Se requiere JSON")
    return None


def current(db: Connection, request: Request, now: datetime) -> Session | None:
    session = service.session_for(
        db, token_digest(request.cookies.get(cookie(request, "session"))), now
    )
    if session:
        request.state.user_id = str(session.user.id)
    return session


def touch(db: Connection, session: Session, now: datetime) -> None:
    db.execute(
        text("""
        UPDATE atlas.identity_sessions SET last_seen_at=greatest(last_seen_at,:now)
         WHERE id=:id
    """),
        {"now": now, "id": session.id},
    )


@router.post(
    "/v1/auth/invitations/accept",
    status_code=201,
    response_model=Accepted,
    responses={403: {"model": Problem}, 409: {"model": Problem}, 415: {"model": Problem}},
)
def accept_invitation(body: Invitation, request: Request) -> Response | Accepted:
    failure = pre_session(request)
    engine: Engine = request.app.state.engine
    with engine.begin() as db:
        if failure is not None:
            record(db, request.state.request_id, "auth.invitation_accept", "denied")
            return failure
        user = service.accept(db, body.token, request.state.request_id)
    if user is None:
        return problem(request, 409, "invitation_unavailable", "Invitación no disponible")
    return Accepted(user=Account(**asdict(user)))


@router.post(
    "/v1/auth/login",
    status_code=204,
    responses={
        401: {"model": Problem},
        403: {"model": Problem},
        415: {"model": Problem},
        429: {"model": Problem},
    },
)
def sign_in(body: Credentials, request: Request) -> Response:
    failure = pre_session(request)
    engine: Engine = request.app.state.engine
    if failure is not None:
        with engine.begin() as db:
            record(db, request.state.request_id, "auth.login", "denied")
        return failure
    email = catalog_email(body.email)
    now = datetime.now(UTC)
    if not service.reserve_attempt(engine, email, now, request.state.request_id):
        limited = problem(request, 429, "rate_limited", "Demasiados intentos")
        limited.headers["Retry-After"] = str(900 - ((now.minute % 15) * 60 + now.second))
        return limited
    with engine.begin() as db:
        issued = service.login(
            db,
            email,
            body.password,
            token_digest(request.cookies.get(cookie(request, "session"))),
            request.state.request_id,
        )
    if issued is None:
        return problem(request, 401, "unauthenticated", "Credenciales no válidas")
    response = Response(status_code=204)
    age = int(LIFETIME.total_seconds())
    response.set_cookie(
        cookie(request, "session"), issued[0], max_age=age, httponly=True, samesite="lax"
    )
    response.set_cookie(cookie(request, "csrf"), issued[1], max_age=age, samesite="lax")
    return response


@router.get("/v1/auth/me", response_model=Account, responses={401: {"model": Problem}})
def me(request: Request) -> Response | Account:
    engine: Engine = request.app.state.engine
    now = datetime.now(UTC)
    with engine.begin() as db:
        session = current(db, request, now)
        if session is None:
            return problem(request, 401, "unauthenticated", "Sesión requerida")
        touch(db, session, now)
        return Account(**asdict(session.user))


@router.delete(
    "/v1/auth/me",
    status_code=204,
    responses={
        401: {"model": Problem},
        403: {"model": Problem},
        415: {"model": Problem},
        503: {"model": Problem},
    },
)
def delete_me(_body: DeletionConfirmation, request: Request) -> Response:
    engine: Engine = request.app.state.engine
    with engine.begin() as db:
        session = current(db, request, datetime.now(UTC))
        if session is None:
            record(db, request.state.request_id, "user.delete", "denied")
            return problem(request, 401, "unauthenticated", "Sesión requerida")
        failure = pre_session(request)
        csrf = token_digest(request.headers.get("X-CSRF-Token"))
        if failure is None and (csrf is None or not compare_digest(session.csrf_hash, csrf)):
            failure = problem(request, 403, "csrf_failed", "Validación de solicitud fallida")
        actor = session.user.id
        if failure is not None:
            record(db, request.state.request_id, "user.delete", "denied", actor=actor)
            return failure
        confirm(db, request, "user", actor)
        record(
            db,
            request.state.request_id,
            "user.delete",
            "success",
            actor=actor,
            target_type="user",
            target=actor,
        )
    response = Response(status_code=204)
    response.delete_cookie(cookie(request, "session"), httponly=True)
    response.delete_cookie(cookie(request, "csrf"))
    return response


@router.post(
    "/v1/auth/logout", status_code=204, responses={401: {"model": Problem}, 403: {"model": Problem}}
)
def sign_out(request: Request) -> Response:
    engine: Engine = request.app.state.engine
    now = datetime.now(UTC)
    with engine.begin() as db:
        session = current(db, request, now)
        if session is None:
            record(db, request.state.request_id, "auth.logout", "denied")
            return problem(request, 401, "unauthenticated", "Sesión requerida")
        csrf = token_digest(request.headers.get("X-CSRF-Token"))
        if not origin_ok(request) or csrf is None or not compare_digest(session.csrf_hash, csrf):
            record(db, request.state.request_id, "auth.logout", "denied", actor=session.user.id)
            return problem(request, 403, "csrf_failed", "Validación de solicitud fallida")
        db.execute(
            text("UPDATE atlas.identity_sessions SET revoked_at=:now WHERE id=:id"),
            {"now": now, "id": session.id},
        )
        record(
            db,
            request.state.request_id,
            "auth.logout",
            "success",
            actor=session.user.id,
            target_type="session",
            target=session.id,
        )
    response = Response(status_code=204)
    response.delete_cookie(cookie(request, "session"), httponly=True)
    response.delete_cookie(cookie(request, "csrf"))
    return response


@router.get(
    "/v1/admin/audit-events",
    response_model=AuditPage,
    responses={401: {"model": Problem}, 403: {"model": Problem}},
)
def audit_events(
    request: Request,
    action: Annotated[str | None, Query(max_length=48)] = None,
    since: Annotated[AwareDatetime | None, Query(alias="from")] = None,
    until: Annotated[AwareDatetime | None, Query(alias="to")] = None,
    actor_id: UUID | None = None,
    page: Annotated[int, Query(ge=1, le=100_000)] = 1,
    page_size: Annotated[int, Query(ge=1, le=50)] = 20,
) -> Response | AuditPage:
    engine: Engine = request.app.state.engine
    now = datetime.now(UTC)
    request_id = request.state.request_id
    with engine.begin() as db:
        session = current(db, request, now)
        if session is None:
            record(db, request_id, "audit.read", "denied", target_type="audit")
            return problem(request, 401, "unauthenticated", "Sesión requerida")
        if "auditor" not in session.user.roles:
            record(
                db, request_id, "audit.read", "denied", actor=session.user.id, target_type="audit"
            )
            return problem(request, 403, "forbidden", "Permiso insuficiente")
        touch(db, session, now)
        entries, count = list_events(db, action, since, until, actor_id, page, page_size)
        record(
            db,
            request_id,
            "audit.read",
            "success",
            actor=session.user.id,
            role="auditor",
            target_type="audit",
        )
    return AuditPage(
        items=[AuditEvent.model_validate(entry) for entry in entries],
        total=count,
        page=page,
        page_size=page_size,
    )
