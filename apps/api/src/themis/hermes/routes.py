from datetime import UTC, date, datetime
from secrets import compare_digest
from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, Query, Request, Response
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import Connection, Engine, text
from starlette.concurrency import run_in_threadpool

from themis.core.problems import Problem, problem
from themis.dike.audit import record
from themis.dike.identity.routes import current, origin_ok, touch
from themis.dike.identity.security import token_digest
from themis.hermes import imports
from themis.hermes.catalog import MAX_BYTES
from themis.hermes.upload import Upload, parse_upload, read_body

router = APIRouter(
    prefix="/v1/admin",
    responses={401: {"model": Problem}, 403: {"model": Problem}, 503: {"model": Problem}},
)


class SourceRegistration(BaseModel):
    model_config = ConfigDict(extra="forbid")
    code: str = Field(max_length=64)


class SourceVersion(BaseModel):
    version: str
    reference_date: date
    manifest_sha256: str


class Source(BaseModel):
    id: UUID
    code: str
    name: str
    license_status: Literal["synthetic"]
    provenance: str
    generator_version: str
    registered_at: datetime
    versions: list[SourceVersion]


class ImportSummary(BaseModel):
    id: UUID
    source_id: UUID
    source_version: str
    file_sha256: str
    dry_run: bool
    status: Literal["previewed", "rejected", "committed"]
    rows_total: int
    rows_ok: int
    rows_rejected: int
    created_at: datetime


class ImportResult(BaseModel):
    batch: ImportSummary = Field(serialization_alias="import")


class ImportPage(BaseModel):
    items: list[ImportSummary]
    total: int
    page: int
    page_size: int


class ImportError(BaseModel):
    row_number: int
    field: str
    error_code: str


class ImportErrors(BaseModel):
    items: list[ImportError]


def authorize(db: Connection, request: Request, action: str | None = None) -> UUID | JSONResponse:
    now = datetime.now(UTC)
    session = current(db, request, now)
    status = 0
    code = title = ""
    if session is None:
        status, code, title = 401, "unauthenticated", "Sesión requerida"
    elif "data_admin" not in session.user.roles:
        status, code, title = 403, "forbidden", "Permiso insuficiente"
    elif action:
        csrf = token_digest(request.headers.get("x-csrf-token"))
        if not origin_ok(request) or csrf is None or not compare_digest(session.csrf_hash, csrf):
            status, code, title = 403, "csrf_failed", "Validación de solicitud fallida"
    if status:
        if action:
            record(
                db,
                request.state.request_id,
                action,
                "denied",
                actor=session.user.id if session else None,
            )
        return problem(request, status, code, title)
    assert session is not None
    touch(db, session, now)
    return session.user.id


@router.get("/sources", response_model=list[Source])
def list_sources(request: Request) -> list[Source] | Response:
    engine: Engine = request.app.state.engine
    with engine.begin() as db:
        actor = authorize(db, request)
        if isinstance(actor, Response):
            return actor
        return [Source.model_validate(row) for row in imports.sources(db)]


@router.post("/sources", response_model=Source)
def register_source(body: SourceRegistration, request: Request) -> Source | Response:
    engine: Engine = request.app.state.engine
    with engine.begin() as db:
        actor = authorize(db, request, "source.create")
        if isinstance(actor, Response):
            return actor
        row = imports.register(db, body.code, actor, request.state.request_id)
        if row is None:
            return problem(request, 422, "unknown_source", "Fuente no autorizada")
        return Source.model_validate(row)


def check_upload(request: Request, status: int | None = None) -> Response | None:
    engine: Engine = request.app.state.engine
    with engine.begin() as db:
        actor = authorize(db, request, "import.reject")
        if isinstance(actor, Response):
            return actor
        if status is not None:
            record(
                db,
                request.state.request_id,
                "import.reject",
                "denied",
                actor=actor,
                role="data_admin",
            )
            return problem(request, status, "invalid_upload", "Archivo o solicitud no válidos")
    return None


def submit(request: Request, upload: Upload) -> Response:
    engine: Engine = request.app.state.engine
    with engine.begin() as db:
        actor = authorize(db, request, "import.reject")
        if isinstance(actor, Response):
            return actor
        status, row = imports.ingest(
            db,
            upload.source_id,
            upload.source_version,
            upload.dry_run,
            upload.data,
            actor,
            request.state.request_id,
        )
        if status >= 400:
            title = (
                "Manifiesto no disponible. Se conserva el directorio vigente."
                if status == 503
                else "Importación rechazada"
            )
            response = problem(request, status, "import_rejected", title)
            if row is not None:
                response.headers["Location"] = f"/v1/admin/imports/{row['id']}"
            return response
        result = ImportResult(batch=ImportSummary.model_validate(row))
        return JSONResponse(result.model_dump(mode="json", by_alias=True), status_code=status)


@router.post(
    "/imports",
    status_code=201,
    response_model=ImportResult,
    responses={
        200: {"model": ImportResult},
        409: {"model": Problem},
        413: {"model": Problem},
        415: {"model": Problem},
    },
    openapi_extra={
        "requestBody": {
            "required": True,
            "content": {
                "multipart/form-data": {
                    "schema": {
                        "type": "object",
                        "required": ["file", "source_id", "source_version", "dry_run"],
                        "properties": {
                            "file": {"type": "string", "format": "binary"},
                            "source_id": {"type": "string", "format": "uuid"},
                            "source_version": {"type": "string"},
                            "dry_run": {"type": "boolean"},
                        },
                    },
                }
            },
        }
    },
)
async def upload_csv(request: Request) -> Response:
    content_type = request.headers.get("content-type", "")
    unsupported = content_type.split(";", 1)[0].strip().lower() != "multipart/form-data"
    denial = await run_in_threadpool(check_upload, request, 415 if unsupported else None)
    if denial is not None:
        return denial
    body = await read_body(request)
    if body is None:
        return await reject_upload(request, 413)
    try:
        upload = await run_in_threadpool(parse_upload, content_type, body)
    except ValueError:
        return await reject_upload(request, 422)
    if len(upload.data) > MAX_BYTES:
        return await reject_upload(request, 413)
    return await run_in_threadpool(submit, request, upload)


async def reject_upload(request: Request, status: int) -> Response:
    response = await run_in_threadpool(check_upload, request, status)
    assert response is not None
    return response


@router.get("/imports", response_model=ImportPage)
def list_imports(
    request: Request,
    page: Annotated[int, Query(ge=1, le=100_000)] = 1,
    page_size: Annotated[int, Query(ge=1, le=50)] = 20,
) -> ImportPage | Response:
    engine: Engine = request.app.state.engine
    with engine.begin() as db:
        actor = authorize(db, request)
        if isinstance(actor, Response):
            return actor
        total = db.execute(text("SELECT count(*) FROM atlas.hermes_imports")).scalar_one()
        rows = db.execute(
            text("""
            SELECT * FROM atlas.hermes_imports ORDER BY created_at DESC, id
            LIMIT :size OFFSET :offset
        """),
            {"size": page_size, "offset": (page - 1) * page_size},
        ).mappings()
        return ImportPage(
            items=[ImportSummary.model_validate(row) for row in rows],
            total=total,
            page=page,
            page_size=page_size,
        )


@router.get(
    "/imports/{import_id}", response_model=ImportSummary, responses={404: {"model": Problem}}
)
@router.get(
    "/imports/{import_id}/errors", response_model=ImportErrors, responses={404: {"model": Problem}}
)
def get_import(import_id: UUID, request: Request) -> ImportSummary | ImportErrors | Response:
    engine: Engine = request.app.state.engine
    with engine.begin() as db:
        actor = authorize(db, request)
        if isinstance(actor, Response):
            return actor
        row = (
            db.execute(text("SELECT * FROM atlas.hermes_imports WHERE id=:id"), {"id": import_id})
            .mappings()
            .one_or_none()
        )
        if row is None:
            return problem(request, 404, "not_found", "Importación no disponible")
        if request.url.path.endswith("/errors"):
            rows = db.execute(
                text("""
                SELECT row_number, field, error_code FROM atlas.hermes_row_errors
                WHERE import_id=:id ORDER BY row_number,id
            """),
                {"id": import_id},
            ).mappings()
            return ImportErrors(items=[ImportError.model_validate(error) for error in rows])
        return ImportSummary.model_validate(row)
