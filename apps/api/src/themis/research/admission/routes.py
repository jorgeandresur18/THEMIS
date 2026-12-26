"""HTTP routes of the channel A form, under their own OpenAPI tag (ADR-0021 §10, V-05).

Anonymous by design: no account, cookie, session or tracker. Codes and keys travel only in
the body; nothing from the body is logged, and since ADR-0027 D27-01 (Proposed) no line is
written per request: outcomes are only counted in aggregated windows (``telemetry``). Every
response is ``no-store``.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field, StrictBool, StringConstraints

from themis.core.problems import Problem, problem

from ..storage.postgres import ResearchStorageError
from ..storage.submissions import SubmissionResult
from .service import Busy, FormEvent, FormService, StatusOutcome, WithdrawalResult
from .telemetry import Telemetry

MAX_BODY = 16 * 1024
_SubmissionKey = Annotated[str, StringConstraints(pattern=r"^SYN-K02-[0-9a-f]{32}$")]
_Code = Annotated[str, StringConstraints(min_length=1, max_length=64)]
_Variable = Annotated[str, StringConstraints(pattern=r"^[A-Za-z0-9_]{1,16}$")]
_Answer = _Code | Annotated[list[_Code], Field(max_length=24)]


class ResearchSelector(BaseModel):
    """S1 (HER-10b): the one snapshot fixed by the campaign; the browser checks its bytes."""

    code: str
    fingerprint: str


class ResearchOpening(BaseModel):
    status: Literal["open", "unavailable"]
    instrument_version: str | None = None
    consent_version: str | None = None
    selector: ResearchSelector | None = None


class ResearchEventRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    event: FormEvent


class ResearchEventResult(BaseModel):
    recorded: bool


class ResearchSubmissionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    # K02: 128 random bits from the browser, kept across retries of the same submission.
    submission_key: _SubmissionKey
    consent_affirmed: StrictBool
    consent_version: _Code
    instrument_version: _Code
    answers: Annotated[dict[_Variable, _Answer], Field(max_length=40)]
    # 029 (ADR-0031): RUC of the organisation confirmed in the pinned list, only with the
    # «selected» route of S1 v0.2. Never stored, logged or returned: the API keeps only the
    # keyed reference derived from it, outside the answers.
    organisation: Annotated[str, StringConstraints(pattern=r"^[0-9]{13}$")] | None = None


class ResearchSubmissionResult(BaseModel):
    result: SubmissionResult
    # MNE-11 and ADR-0027 D27-03: with ``admitted`` and, while it is registered, with
    # ``duplicate`` (the same code, derived from the same K02); never logged.
    withdrawal_code: str | None = None


class ResearchStatusRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    submission_key: _SubmissionKey


class ResearchStatusResult(BaseModel):
    # ADR-0027 D27-04: whether the earlier submission with this K02 was stored.
    result: StatusOutcome
    withdrawal_code: str | None = None


class ResearchWithdrawalRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    code: Annotated[str, StringConstraints(min_length=1, max_length=128)]


class ResearchWithdrawalResult(BaseModel):
    result: WithdrawalResult


_ERRORS: dict[int | str, dict[str, object]] = {
    status: {"model": Problem} for status in (403, 413, 415, 429, 503)
}
router = APIRouter(prefix="/v1/research/s0", tags=["research"], responses=_ERRORS)


class _Refused(Exception):
    def __init__(self, status: int, code: str, title: str) -> None:
        self.status, self.code, self.title = status, code, title


def _guard(request: Request) -> FormService:
    """Same-origin JSON only, bounded size, and a configured research store."""
    if request.headers.get("origin") not in request.app.state.allowed_origins:
        raise _Refused(403, "origin_rejected", "Origen no permitido")
    if request.headers.get("content-type", "").split(";")[0].strip() != "application/json":
        raise _Refused(415, "unsupported_media_type", "Formato no admitido")
    length = request.headers.get("content-length")
    if length is not None and (not length.isdecimal() or int(length) > MAX_BODY):
        raise _Refused(413, "payload_too_large", "Solicitud demasiado grande")
    service: FormService | None = getattr(request.app.state, "research_form", None)
    if service is None:
        raise _Refused(503, "research_unavailable", "Cuestionario no disponible")
    return service


Guarded = Annotated[FormService, Depends(_guard)]


def telemetry(request: Request) -> Telemetry:
    """The aggregated counts of this process (created by the composition root)."""
    found = getattr(request.app.state, "research_telemetry", None)
    if not isinstance(found, Telemetry):
        found = request.app.state.research_telemetry = Telemetry()
    return found


# Daily outcome classes (ADR-0027 D27-05); nothing finer than this reaches the counts.
_SUBMISSION_CLASS: dict[str, str] = {
    "admitted": "submission_admitted",
    "duplicate": "submission_duplicate",
    "invalid": "submission_invalid",
}


def _call[T](request: Request, operation: Callable[[], T]) -> T | JSONResponse:
    try:
        return operation()
    except Busy:
        response = problem(request, 429, "research_busy", "Servicio ocupado; reintente")
        response.headers["Retry-After"] = "2"
        return response
    except ResearchStorageError:
        telemetry(request).count("storage_error")
        return problem(request, 503, "research_unavailable", "Cuestionario no disponible")


@router.post("/opening", response_model=ResearchOpening)
def opening(request: Request, service: Guarded) -> ResearchOpening | JSONResponse:
    result = _call(request, service.open)
    if isinstance(result, JSONResponse):
        return result
    if not result:
        return ResearchOpening(status="unavailable")
    instrument, consent, pin = service.served()
    return ResearchOpening(
        status="open",
        instrument_version=instrument,
        consent_version=consent,
        selector=ResearchSelector(code=pin.code, fingerprint=pin.fingerprint) if pin else None,
    )


@router.post("/events", response_model=ResearchEventResult)
def event(
    request: Request, body: ResearchEventRequest, service: Guarded
) -> ResearchEventResult | JSONResponse:
    result = _call(request, lambda: service.record(body.event))
    if isinstance(result, JSONResponse):
        return result
    if result and body.event == "consent_accepted":
        telemetry(request).count("consent_accepted")  # U4 of PP-10, as CNT-02
    return ResearchEventResult(recorded=result)


@router.post("/submissions", response_model=ResearchSubmissionResult)
def submission(
    request: Request, body: ResearchSubmissionRequest, service: Guarded
) -> ResearchSubmissionResult | JSONResponse:
    result = _call(
        request,
        lambda: service.submit(
            key=body.submission_key,
            consent_affirmed=body.consent_affirmed,
            consent_version=body.consent_version,
            instrument_version=body.instrument_version,
            answers=body.answers,
            organisation=body.organisation,
        ),
    )
    if isinstance(result, JSONResponse):
        return result
    outcome, code = result
    telemetry(request).count(_SUBMISSION_CLASS.get(outcome, "submission_refused"))
    return ResearchSubmissionResult(result=outcome, withdrawal_code=code)


@router.post("/submissions/status", response_model=ResearchStatusResult)
def submission_status(
    request: Request, body: ResearchStatusRequest, service: Guarded
) -> ResearchStatusResult | JSONResponse:
    """ADR-0027 D27-04: same protections as a submission; counts nothing in the database."""
    telemetry(request).count("status_queries")
    result = _call(request, lambda: service.status(body.submission_key))
    if isinstance(result, JSONResponse):
        return result
    outcome, code = result
    telemetry(request).count("status_stored" if outcome == "stored" else "status_not_stored")
    return ResearchStatusResult(result=outcome, withdrawal_code=code)


@router.post("/withdrawals", response_model=ResearchWithdrawalResult)
def withdrawal(
    request: Request, body: ResearchWithdrawalRequest, service: Guarded
) -> ResearchWithdrawalResult | JSONResponse:
    result = _call(request, lambda: service.withdraw(body.code))
    if isinstance(result, JSONResponse):
        return result
    if result == "received":
        telemetry(request).count("withdrawal_requests")
    return ResearchWithdrawalResult(result=result)


def refused_handler(request: Request, exc: Exception) -> JSONResponse:
    assert isinstance(exc, _Refused)
    return problem(request, exc.status, exc.code, exc.title)


REFUSED = _Refused
