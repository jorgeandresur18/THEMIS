import asyncio
import json
import logging
import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager, suppress
from datetime import UTC, datetime
from pathlib import Path
from time import perf_counter
from typing import Any, Literal
from uuid import uuid4

import uvicorn
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, Response
from pydantic import BaseModel
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
from sqlalchemy.exc import SQLAlchemyError
from starlette.exceptions import HTTPException
from starlette.middleware.base import RequestResponseEndpoint
from starlette.middleware.trustedhost import TrustedHostMiddleware

from themis.core.config import Settings
from themis.core.lifecycle_gate import LifecycleGate
from themis.core.problems import Problem, problem
from themis.dike.audit import record
from themis.dike.casework.finance_routes import router as finance_router
from themis.dike.casework.period_routes import router as period_router
from themis.dike.casework.routes import router as casework_router
from themis.dike.directory import router as directory_router
from themis.dike.identity.routes import router
from themis.dike.lifecycle.journal import Store, Unavailable
from themis.hermes.routes import router as hermes_router

# Composition root only (ADR-0021 §2.2, DH4-02): the research form is wired here and nowhere
# else in the application domains.
from themis.research.admission.routes import REFUSED, refused_handler
from themis.research.admission.routes import router as research_router
from themis.research.admission.telemetry import Telemetry
from themis.research.admission.wiring import build_form

# ADR-0027 D27-01 (Proposed): scientific routes are never logged one by one.
RESEARCH_PREFIX = "/v1/research/"

logger = logging.getLogger(__name__)
research_windows = logging.getLogger("themis.research.windows")


def _emit_window(line: str) -> None:
    research_windows.info("%s", line)


class Health(BaseModel):
    status: Literal["ok"] = "ok"


class ThemisAPI(FastAPI):
    def openapi(self) -> dict[str, Any]:
        schema = super().openapi()
        for path in schema["paths"].values():
            for operation in path.values():
                for code, entry in operation.get("responses", {}).items():
                    content = entry.get("content", {})
                    if code.isdecimal() and int(code) >= 400 and "application/json" in content:
                        content["application/problem+json"] = content.pop("application/json")
        return schema


def create_app(settings: Settings | None = None) -> FastAPI:
    config = settings or Settings.load("themis_app")

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        engine = create_engine(
            config.database_url,
            connect_args={"connect_timeout": 2},
            hide_parameters=True,
            pool_pre_ping=True,
        )
        app.state.engine = engine
        try:
            form, close_form = build_form(os.environ)
        except (ValueError, OSError):
            logger.warning("research_form_disabled")
            form, close_form = None, lambda: None
        app.state.research_form = form
        windows: asyncio.Task[None] | None = None
        if form is not None:
            # Aggregated windows only while the form is served (ADR-0027 D27-05).
            windows = asyncio.create_task(app.state.research_telemetry.run(_emit_window))
        try:
            yield
        finally:
            if windows is not None:
                windows.cancel()
                with suppress(asyncio.CancelledError):
                    await windows
                for line in app.state.research_telemetry.partial():
                    _emit_window(line)
            close_form()
            engine.dispose()

    app = ThemisAPI(
        title="THEMIS",
        version="0.1.0",
        lifespan=lifespan,
        docs_url=None,
        redoc_url=None,
        openapi_url=None,
        responses={422: {"model": Problem}},
    )
    app.state.allowed_origins = {
        f"http://127.0.0.1:{config.web_port}",
        f"http://localhost:{config.web_port}",
    }
    app.state.cookie_prefix = f"themis_{config.mode}"
    app.state.lifecycle_store = Store(
        Path(os.environ.get("THEMIS_LIFECYCLE_DIR", "/var/lib/themis-lifecycle")), config.mode
    )
    app.include_router(router)
    app.include_router(directory_router)
    app.include_router(hermes_router)
    app.include_router(casework_router)
    app.include_router(finance_router)
    app.include_router(period_router)
    app.state.research_form = None
    app.state.research_telemetry = Telemetry()
    app.include_router(research_router)
    app.add_exception_handler(REFUSED, refused_handler)

    @app.middleware("http")
    async def request_context(request: Request, call_next: RequestResponseEndpoint) -> Response:
        request.state.request_id = uuid4()
        start = perf_counter()
        research = request.url.path.startswith(RESEARCH_PREFIX)
        try:
            response = await call_next(request)
        except Exception:
            if not research:
                raise
            # R-E2-4 (026): an unexpected error on a scientific route leaves no line with a
            # traceback or a time; it is only counted as http_5xx_other below.
            response = problem(request, 500, "internal_error", "Servicio no disponible")
        response.headers["X-Request-ID"] = str(request.state.request_id)
        response.headers["Cache-Control"] = "no-store"
        if research:
            # No line, no timestamp: only the aggregated count of this response (R-H6-3).
            request.app.state.research_telemetry.observe(response.status_code)
            return response
        route = getattr(request.scope.get("route"), "path", "unmatched")
        logger.info(
            "%s",
            json.dumps(
                {
                    "timestamp": datetime.now(UTC).isoformat(),
                    "level": "INFO",
                    "request_id": str(request.state.request_id),
                    "route": route,
                    "status": response.status_code,
                    "duration_ms": round((perf_counter() - start) * 1000),
                    "user_id": getattr(request.state, "user_id", None),
                }
            ),
        )
        return response

    @app.exception_handler(HTTPException)
    async def http_error(request: Request, exc: HTTPException) -> JSONResponse:
        code = "not_found" if exc.status_code == 404 else "http_error"
        return problem(request, exc.status_code, code, "Solicitud no disponible")

    @app.exception_handler(RequestValidationError)
    async def validation_error(request: Request, _exc: RequestValidationError) -> JSONResponse:
        return problem(request, 422, "validation_error", "Entrada no válida")

    @app.exception_handler(Unavailable)
    async def lifecycle_error(request: Request, _exc: Unavailable) -> JSONResponse:
        return problem(request, 503, "lifecycle_unavailable", "Servicio no disponible")

    @app.exception_handler(SQLAlchemyError)
    def database_error(request: Request, _exc: SQLAlchemyError) -> JSONResponse:
        route = getattr(request.scope.get("route"), "path", None)
        action = {
            "/v1/auth/login": "auth.login",
            "/v1/auth/logout": "auth.logout",
            "/v1/auth/invitations/accept": "auth.invitation_accept",
            "/v1/admin/audit-events": "audit.read",
        }.get(route or "")
        if request.method == "POST":
            action = {
                "/v1/admin/sources": "source.create",
                "/v1/admin/imports": "import.reject",
            }.get(route or "", action)
        if route in {"/v1/cases", "/v1/cases/{case_id}"}:
            action = {
                "GET": "case.read",
                "POST": "case.create",
                "PATCH": "case.update",
                "DELETE": "case.delete",
            }.get(request.method)
        if route == "/v1/auth/me" and request.method == "DELETE":
            action = "user.delete"
        action = getattr(request.state, "casework_audit", action)
        if action:
            engine: Engine = app.state.engine
            try:
                with engine.begin() as db:
                    record(db, request.state.request_id, action, "failure")
            except SQLAlchemyError:
                logger.warning(
                    "audit_persistence_unavailable request_id=%s", request.state.request_id
                )
        return problem(request, 503, "database_unavailable", "Servicio no disponible")

    @app.get("/v1/health", response_model=Health)
    def health(request: Request) -> JSONResponse:
        engine: Engine = request.app.state.engine
        try:
            with engine.connect() as connection:
                connection.execute(text("SELECT 1"))
        except SQLAlchemyError:
            logger.warning("database_unavailable")
            return problem(request, 503, "database_unavailable", "Servicio no disponible")
        return JSONResponse(Health().model_dump(), headers={"Cache-Control": "no-store"})

    app.add_middleware(LifecycleGate)
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=["api", "127.0.0.1", "localhost"])
    return app


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    uvicorn.run(create_app(), host="0.0.0.0", port=8000, access_log=False, proxy_headers=False)
