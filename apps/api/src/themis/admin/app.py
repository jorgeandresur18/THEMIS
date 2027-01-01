"""Private research panel (053, ADR-0035, Proposed): composition root of its own process.

- Authentication and roles reuse domain A identity (DIKE): argon2id accounts, server-side
  sessions with idle and absolute expiry, the per-account lockout and the append-only audit.
  Only accounts with ``research_admin`` enter; any other account is signed out at once.
- Reads only aggregates of the scientific cluster (``themis.research.monitor``) with the
  read-only role; never a response or an identifier. No route of the public site reaches it.
- Forms only (no JavaScript): same-origin checked by ``Origin``, ``SameSite=Strict`` cookies
  scoped to ``/admin`` and a CSRF token bound to the session for every POST.
"""

from __future__ import annotations

import asyncio
import json
import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager, suppress
from datetime import UTC, datetime
from pathlib import Path
from secrets import compare_digest
from typing import Any
from urllib.parse import parse_qs
from uuid import UUID, uuid4
from zoneinfo import ZoneInfo

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, RedirectResponse, Response
from sqlalchemy import Engine, create_engine, text
from sqlalchemy.exc import SQLAlchemyError
from starlette.exceptions import HTTPException
from starlette.middleware.base import RequestResponseEndpoint
from starlette.middleware.trustedhost import TrustedHostMiddleware

from themis.dike.audit import record
from themis.dike.identity import service
from themis.dike.identity.routes import touch
from themis.dike.identity.security import catalog_email, token_digest
from themis.dike.identity.service import LIFETIME, Session
from themis.research.microdata.dataset import PSEUDONYM, Names, view
from themis.research.microdata.postgres import MicrodataReader, MicrodataUnavailable
from themis.research.monitor.aggregates import (
    DailyTotals,
    PublicProgress,
    digest,
    export_csv,
    progress,
)
from themis.research.monitor.postgres import MonitorReader, MonitorUnavailable

from . import pages, system
from .names import canton_names, occupation_names, province_names
from .settings import ROLE, AdminSettings

BUSINESS_ZONE = ZoneInfo("America/Guayaquil")
SESSION, CSRF = "themis_admin_session", "themis_admin_csrf"
SAMPLE_SECONDS = 600
MAX_FORM = 4096
SECURITY_HEADERS = {
    "Cache-Control": "no-store",
    "Content-Security-Policy": (
        "default-src 'none'; style-src 'self'; form-action 'self'; frame-ancestors 'none'; "
        "base-uri 'none'"
    ),
    "X-Frame-Options": "DENY",
    "X-Content-Type-Options": "nosniff",
    # 053-C: not no-referrer. With it, browsers send `Origin: null` on the panel's own form posts
    # (Fetch, origin serialisation), so _same_origin() refused every sign-in. same-origin keeps the
    # Referer off every other origin and lets the strict Origin check work.
    "Referrer-Policy": "same-origin",
    "Cross-Origin-Opener-Policy": "same-origin",
    "Cross-Origin-Resource-Policy": "same-origin",
}

logger = logging.getLogger(__name__)


class ExportLog:
    """Local list of exports of the panel (time, account, SHA-256); the audit is in domain A."""

    def __init__(self, path: Path) -> None:
        self._path = path

    def append(self, when: datetime, account: str, digest: str) -> None:
        self._path.parent.mkdir(parents=True, exist_ok=True)
        line = json.dumps({"at": when.isoformat(), "account": account, "sha256": digest})
        with self._path.open("a", encoding="utf-8") as handle:
            handle.write(line + "\n")

    def latest(self, limit: int = 5) -> list[tuple[str, str, str]]:
        try:
            lines = self._path.read_text(encoding="utf-8").splitlines()
        except OSError:
            return []
        rows = []
        for line in reversed(lines[-limit:]):
            try:
                row = json.loads(line)
                rows.append((str(row["at"])[:16].replace("T", " "), row["account"], row["sha256"]))
            except (ValueError, KeyError, TypeError):
                continue
        return rows


def create_app(
    settings: AdminSettings | None = None,
    reader: MonitorReader | None = None,
    microdata: MicrodataReader | None = None,
) -> FastAPI:
    config = settings or AdminSettings.load()

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        app.state.engine = create_engine(
            config.domain_a.database_url,
            connect_args={"connect_timeout": 2},
            hide_parameters=True,
            pool_pre_ping=True,
        )
        app.state.reader = reader or MonitorReader.connect(config.research_password, config.profile)
        # 057: research_microdata only when the view is enabled (secret and listed accounts).
        app.state.microdata = microdata
        if microdata is None and config.microdata and config.microdata_password:
            app.state.microdata = MicrodataReader.connect(config.microdata_password, config.profile)
        sampler = asyncio.create_task(_sample(app))
        try:
            yield
        finally:
            sampler.cancel()
            with suppress(asyncio.CancelledError):
                await sampler
            app.state.reader.close()
            if app.state.microdata is not None:
                app.state.microdata.close()
            app.state.engine.dispose()

    app = FastAPI(
        title="THEMIS admin", lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None
    )
    app.state.config = config
    app.state.daily = DailyTotals(config.state / "daily.json")
    app.state.exports = ExportLog(config.state / "exports.jsonl")
    app.state.names = province_names(config.names)
    app.state.occupations = occupation_names(config.occupations)
    app.state.cantons = canton_names(config.names)
    app.state.public = PublicProgress(config.public)

    @app.middleware("http")
    async def headers(request: Request, call_next: RequestResponseEndpoint) -> Response:
        request.state.request_id = uuid4()
        response = await call_next(request)
        for name, value in SECURITY_HEADERS.items():
            response.headers.setdefault(name, value)
        return response

    @app.exception_handler(HTTPException)
    async def not_found(_request: Request, exc: HTTPException) -> Response:
        return HTMLResponse("No encontrado", status_code=404 if exc.status_code == 404 else 400)

    @app.exception_handler(SQLAlchemyError)
    def database_error(_request: Request, _exc: SQLAlchemyError) -> Response:
        return HTMLResponse(pages.unavailable(), status_code=503)

    @app.get("/admin/estilo.css")
    def stylesheet() -> Response:
        return Response(pages.CSS, media_type="text/css")

    @app.get("/admin/acceso")
    def login_page() -> Response:
        return HTMLResponse(pages.login())

    @app.post("/admin/acceso")
    async def login(request: Request) -> Response:
        form = await _form(request)
        engine: Engine = request.app.state.engine
        request_id: UUID = request.state.request_id
        if form is None or not _same_origin(request):
            with engine.begin() as db:
                record(db, request_id, "auth.login", "denied")
            return HTMLResponse(pages.login("Solicitud no válida."), status_code=403)
        email = catalog_email(form.get("email", ""))
        now = datetime.now(UTC)
        if not service.reserve_attempt(engine, email, now, request_id):
            return HTMLResponse(
                pages.login("Demasiados intentos. Espere 15 minutos."), status_code=429
            )
        with engine.begin() as db:
            issued = service.login(
                db,
                email,
                form.get("password", ""),
                token_digest(request.cookies.get(SESSION)),
                request_id,
            )
            if issued is None:
                return HTMLResponse(pages.login("Credenciales no válidas."), status_code=401)
            session = service.session_for(db, token_digest(issued[0]), now)
            if session is None or ROLE not in session.user.roles:
                # Signed in but not authorised: the session is closed at once.
                db.execute(
                    text("UPDATE atlas.identity_sessions SET revoked_at=:now WHERE token_hash=:t"),
                    {"now": now, "t": token_digest(issued[0])},
                )
                record(
                    db,
                    request_id,
                    "research.panel_read",
                    "denied",
                    actor=session.user.id if session else None,
                    target_type="research",
                )
                return HTMLResponse(pages.forbidden(), status_code=403)
        response = RedirectResponse("/admin", status_code=303)
        age = int(LIFETIME.total_seconds())
        for name, value, http_only in ((SESSION, issued[0], True), (CSRF, issued[1], True)):
            response.set_cookie(
                name, value, max_age=age, httponly=http_only, samesite="strict", path="/admin"
            )
        return response

    @app.get("/admin")
    def dashboard(request: Request) -> Response:
        now = datetime.now(UTC)
        engine: Engine = request.app.state.engine
        with engine.begin() as db:
            session = _session(db, request, now)
            if isinstance(session, Response):
                return session
            touch(db, session, now)
            record(
                db,
                request.state.request_id,
                "research.panel_read",
                "success",
                actor=session.user.id,
                role=ROLE,
                target_type="research",
            )
        reader: MonitorReader = request.app.state.reader
        try:
            snapshot = reader.snapshot()
        except MonitorUnavailable:
            return HTMLResponse(pages.unavailable(), status_code=503)
        today = now.astimezone(BUSINESS_ZONE).date()
        request.app.state.daily.record(today, progress(snapshot))
        with suppress(OSError):
            request.app.state.public.record(snapshot, today)
        found = system.backups(config.backups)
        html = pages.dashboard(
            user=session.user.email,
            csrf=request.cookies.get(CSRF, ""),
            snapshot=snapshot,
            names=request.app.state.names,
            daily=request.app.state.daily.daily(),
            backups=found,
            backups_stale=system.stale(found, now),
            journal=system.journal(config.journal),
            host=system.host(config.backups),
            health={
                "API del sitio": system.api_healthy(config.api_health),
                "Base científica": reader.available(),
                "Base del dominio A (cuentas)": True,
            },
            exports=request.app.state.exports.latest(),
            now=now,
            today=today,
            occupations=request.app.state.occupations,
            microdata=_microdata_allowed(request, session),
        )
        return HTMLResponse(html)

    @app.post("/admin/exportar")
    async def export(request: Request) -> Response:
        now = datetime.now(UTC)
        form = await _form(request)
        engine: Engine = request.app.state.engine
        with engine.begin() as db:
            session = _session(db, request, now)
            if isinstance(session, Response):
                return session
            if form is None or not _csrf_ok(request, session, form):
                record(
                    db,
                    request.state.request_id,
                    "research.export",
                    "denied",
                    actor=session.user.id,
                    role=ROLE,
                    target_type="research",
                )
                return HTMLResponse("Solicitud no válida", status_code=403)
            try:
                snapshot = request.app.state.reader.snapshot()
            except MonitorUnavailable:
                record(
                    db,
                    request.state.request_id,
                    "research.export",
                    "failure",
                    actor=session.user.id,
                    role=ROLE,
                    target_type="research",
                )
                return HTMLResponse(pages.unavailable(), status_code=503)
            day = now.astimezone(BUSINESS_ZONE).date()
            payload = export_csv(
                snapshot, request.app.state.names, day, request.app.state.occupations
            )
            sha = digest(payload)
            touch(db, session, now)
            record(
                db,
                request.state.request_id,
                "research.export",
                "success",
                actor=session.user.id,
                role=ROLE,
                target_type="research",
            )
        request.app.state.exports.append(now, session.user.email, sha)
        name = f"themis-agregados-{day:%Y%m%d}.csv"
        return Response(
            payload,
            media_type="text/csv; charset=utf-8",
            headers={"Content-Disposition": f'attachment; filename="{name}"', "X-SHA256": sha},
        )

    # --- 057 (ADR-0036): microdata, only for the listed accounts (consent P-v1.0) -----------
    @app.get("/admin/microdatos")
    def microdata_list(request: Request) -> Response:
        now = datetime.now(UTC)
        access = _microdata_access(request, now)
        if isinstance(access, Response):
            return access
        session, account = access
        microdata: MicrodataReader = request.app.state.microdata
        try:
            records = microdata.responses(account)
            exports = microdata.exports()
        except MicrodataUnavailable:
            return HTMLResponse(pages.unavailable(), status_code=503)
        html = pages.microdata_list(
            user=session.user.email,
            csrf=request.cookies.get(CSRF, ""),
            records=records,
            exports=exports,
            now=now,
        )
        return HTMLResponse(html)

    @app.get("/admin/microdatos/{pseudonym}")
    def microdata_response(request: Request, pseudonym: str) -> Response:
        now = datetime.now(UTC)
        if not PSEUDONYM.fullmatch(pseudonym):
            raise HTTPException(404)
        access = _microdata_access(request, now)
        if isinstance(access, Response):
            return access
        session, account = access
        microdata: MicrodataReader = request.app.state.microdata
        try:
            record = microdata.response(account, pseudonym)
        except MicrodataUnavailable:
            return HTMLResponse(pages.unavailable(), status_code=503)
        if record is None:
            raise HTTPException(404)
        state = request.app.state
        names = Names(state.names, state.cantons, state.occupations)
        html = pages.microdata_response(
            user=session.user.email,
            csrf=request.cookies.get(CSRF, ""),
            record=record,
            sections=view(record, names),
        )
        return HTMLResponse(html)

    @app.post("/admin/salir")
    async def logout(request: Request) -> Response:
        now = datetime.now(UTC)
        form = await _form(request)
        engine: Engine = request.app.state.engine
        with engine.begin() as db:
            session = service.session_for(db, token_digest(request.cookies.get(SESSION)), now)
            if session is not None and form is not None and _csrf_ok(request, session, form):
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
        response = RedirectResponse("/admin/acceso", status_code=303)
        for name in (SESSION, CSRF):
            response.delete_cookie(name, path="/admin", httponly=True, samesite="strict")
        return response

    @app.get("/")
    def root() -> Response:
        return RedirectResponse("/admin", status_code=303)

    app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost"])
    return app


def _same_origin(request: Request) -> bool:
    config: AdminSettings = request.app.state.config
    return request.headers.get("origin") in config.origins


def _csrf_ok(request: Request, session: Session, form: dict[str, str]) -> bool:
    given = token_digest(form.get("csrf"))
    cookie = token_digest(request.cookies.get(CSRF))
    return (
        _same_origin(request)
        and given is not None
        and cookie is not None
        and compare_digest(given, cookie)
        and compare_digest(session.csrf_hash, given)
    )


def _session(db: Any, request: Request, now: datetime) -> Session | Response:
    session = service.session_for(db, token_digest(request.cookies.get(SESSION)), now)
    if session is None:
        return RedirectResponse("/admin/acceso", status_code=303)
    if ROLE not in session.user.roles:
        record(
            db,
            request.state.request_id,
            "research.panel_read",
            "denied",
            actor=session.user.id,
            target_type="research",
        )
        return HTMLResponse(pages.forbidden(), status_code=403)
    return session


def _account(session: Session) -> str:
    return session.user.email.partition("@")[0]


def _microdata_allowed(request: Request, session: Session) -> bool:
    config: AdminSettings = request.app.state.config
    return (
        request.app.state.microdata is not None and _account(session) in config.microdata_accounts
    )


def _microdata_access(request: Request, now: datetime) -> tuple[Session, str] | Response:
    """A signed-in panel account listed for microdata; 404 otherwise, so a closed view and an
    account without permission look the same. Every access is audited in domain A."""
    if request.app.state.microdata is None:
        raise HTTPException(404)
    engine: Engine = request.app.state.engine
    with engine.begin() as db:
        session = _session(db, request, now)
        if isinstance(session, Response):
            return session
        allowed = _microdata_allowed(request, session)
        if allowed:
            touch(db, session, now)
        record(
            db,
            request.state.request_id,
            "research.panel_read",
            "success" if allowed else "denied",
            actor=session.user.id,
            role=ROLE,
            target_type="research",
        )
    if not allowed:
        raise HTTPException(404)
    return session, _account(session)


async def _form(request: Request) -> dict[str, str] | None:
    """URL-encoded form of at most MAX_FORM bytes; ``None`` otherwise (standard library only)."""
    kind = request.headers.get("content-type", "").split(";")[0].strip().lower()
    if kind != "application/x-www-form-urlencoded":
        return None
    body = await request.body()
    if len(body) > MAX_FORM:
        return None
    try:
        fields = parse_qs(body.decode("utf-8"), keep_blank_values=True, max_num_fields=8)
    except (UnicodeDecodeError, ValueError):
        return None
    return {key: values[0] for key, values in fields.items() if values}


async def _sample(app: FastAPI) -> None:
    """Every SAMPLE_SECONDS, the cumulative totals of the business day (DailyTotals)."""
    while True:
        with suppress(MonitorUnavailable, OSError):
            snapshot = app.state.reader.snapshot()
            day = datetime.now(UTC).astimezone(BUSINESS_ZONE).date()
            app.state.daily.record(day, progress(snapshot))
            # 056: the public follow-up, written at most once per business day.
            app.state.public.record(snapshot, day)
        await asyncio.sleep(SAMPLE_SECONDS)
