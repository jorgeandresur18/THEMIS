"""SQLAlchemy Core adapter; connects only as the scientific application role."""

from __future__ import annotations

from collections.abc import Mapping
from typing import cast, get_args

from sqlalchemy import URL, Engine, LargeBinary, bindparam, create_engine, text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.sql.elements import TextClause

from ..domain.profile import SYNTHETIC, DatasetProfile
from .submissions import (
    StatusResult,
    StorageResult,
    Submission,
    SubmissionResult,
)
from .versions import AnchoredVersions

# r0009 (ADR-0031): the organisation reference travels apart from the answers.
_ADMIT = text(
    "SELECT admission.admit(:campaign, :digest, :affirmed, :consent, :instrument, :answers,"
    " :withdrawal, :organisation)"
).bindparams(
    bindparam("digest", type_=LargeBinary),
    bindparam("answers", type_=JSONB(none_as_null=True)),
    bindparam("withdrawal", type_=LargeBinary),
)
_REQUEST_WITHDRAWAL = text("SELECT withdrawal.request(:digest)").bindparams(
    bindparam("digest", type_=LargeBinary)
)
# r0005 (ADR-0027 D27-02): the database no longer answers ``throttled``.
WITHDRAWAL_RESULTS = frozenset({"received", "invalid"})
_REJECT_INVALID = text(
    "SELECT admission.reject_invalid(:campaign, :digest, :affirmed, :consent, :instrument)"
).bindparams(bindparam("digest", type_=LargeBinary))
_SUBMISSION_STATUS = text(
    "SELECT admission.submission_status(:campaign, :digest, :withdrawal)"
).bindparams(
    bindparam("digest", type_=LargeBinary),
    bindparam("withdrawal", type_=LargeBinary),
)
_STATUS_RESULTS = frozenset(get_args(StatusResult))
_RECORD_EVENT = text("SELECT admission.record_event(:campaign, :instrument, :code, :channel)")
_SELECTOR_PIN = text("SELECT code, fingerprint FROM admission.selector_pin(:campaign)")
_RESULTS = frozenset(get_args(SubmissionResult)) | {"duplicate_coded"}
_EVENT_RESULTS = frozenset({"recorded", "not_open", "invalid"})


class ResearchStorageError(RuntimeError):
    """A sanitized storage failure, without query parameters or server diagnostics."""


class PostgresSubmissionStorage:
    def __init__(self, engine: Engine, profile: DatasetProfile = SYNTHETIC) -> None:
        self._engine = engine
        # ADR-0033: only codes of the profile of this cluster cross the boundary.
        self._code = profile.code

    def close(self) -> None:
        self._engine.dispose()

    def anchored_versions(self, pinned: Mapping[str, tuple[str, str]]) -> AnchoredVersions:
        """Resolver over the same research_app engine, bound to the anchors verified at startup."""
        return AnchoredVersions(self._engine, pinned)

    @classmethod
    def disposable(
        cls, password: str, profile: DatasetProfile = SYNTHETIC
    ) -> PostgresSubmissionStorage:
        url = URL.create(
            "postgresql+psycopg",
            username="research_app",
            password=password,
            host="research-db",
            database=profile.database,
        )
        engine = create_engine(url, hide_parameters=True, isolation_level="READ COMMITTED")
        return cls(engine, profile)

    @staticmethod
    def _parameters(submission: Submission) -> dict[str, object]:
        return {
            "campaign": submission.campaign,
            "digest": submission.digest,
            "affirmed": submission.consent_affirmed,
            "consent": submission.consent_version,
            "instrument": submission.instrument_version,
        }

    def _execute(
        self, statement: TextClause, parameters: Mapping[str, object], allowed: frozenset[str]
    ) -> str:
        try:
            with self._engine.begin() as connection:
                result = connection.execute(statement, dict(parameters)).scalar_one()
                if not isinstance(result, str) or result not in allowed:
                    raise ResearchStorageError("Resultado científico no reconocido")
                return result
        except SQLAlchemyError:
            raise ResearchStorageError("Falló la operación de almacenamiento científico") from None

    def admit(self, submission: Submission, answers: Mapping[str, object] | None) -> StorageResult:
        parameters = self._parameters(submission)
        parameters["answers"] = dict(answers) if answers is not None else None
        parameters["withdrawal"] = submission.withdrawal_digest
        parameters["organisation"] = submission.organisation_ref if answers is not None else None
        return cast(StorageResult, self._execute(_ADMIT, parameters, _RESULTS))

    def request_withdrawal(self, code_digest: bytes) -> str:
        """MNE-11: the same answer for any code; the database never says whether it exists."""
        return self._execute(_REQUEST_WITHDRAWAL, {"digest": code_digest}, WITHDRAWAL_RESULTS)

    def submission_status(
        self, campaign: str, digest: bytes, withdrawal_digest: bytes
    ) -> StatusResult:
        """r0005 (ADR-0027 D27-04): whether a K02 digest was admitted; counts nothing."""
        return cast(
            StatusResult,
            self._execute(
                _SUBMISSION_STATUS,
                {
                    "campaign": self._code(campaign),
                    "digest": digest,
                    "withdrawal": withdrawal_digest,
                },
                _STATUS_RESULTS,
            ),
        )

    def reject_invalid(self, submission: Submission) -> StorageResult:
        return cast(
            StorageResult, self._execute(_REJECT_INVALID, self._parameters(submission), _RESULTS)
        )

    def selector_pin(self, campaign: str) -> tuple[str, str] | None:
        """HER-10b: the snapshot registered by the campaign, if any (r0005, read-only)."""
        try:
            with self._engine.connect() as connection:
                row = connection.execute(
                    _SELECTOR_PIN, {"campaign": self._code(campaign)}
                ).one_or_none()
        except SQLAlchemyError:
            raise ResearchStorageError("Falló la operación de almacenamiento científico") from None
        return (str(row.code), str(row.fingerprint)) if row is not None else None

    def record_event(
        self, campaign: str, instrument: str, code: str, channel: str | None = None
    ) -> str:
        return self._execute(
            _RECORD_EVENT,
            {
                "campaign": self._code(campaign),
                "instrument": self._code(instrument),
                "code": code,
                "channel": channel,
            },
            _EVENT_RESULTS,
        )

    def record_opening(self, campaign: str, instrument: str, channel: str) -> str:
        """CNT-01 and its channel breakdown CNT-01c in one transaction (V-08, 024-E.3).

        If the campaign is not open nothing is counted. If the breakdown is not recorded the
        whole transaction is rolled back, so CNT-01 = CNT-01c holds after any failure.
        """
        base = {"campaign": self._code(campaign), "instrument": self._code(instrument)}
        try:
            with self._engine.begin() as connection:
                first = connection.execute(
                    _RECORD_EVENT, {**base, "code": "CNT-01", "channel": None}
                ).scalar_one()
                if first not in _EVENT_RESULTS:
                    raise ResearchStorageError("Resultado científico no reconocido")
                if first != "recorded":
                    return cast(str, first)
                second = connection.execute(
                    _RECORD_EVENT, {**base, "code": "CNT-01c", "channel": channel}
                ).scalar_one()
                if second != "recorded":
                    # Raising inside begin() rolls back CNT-01 as well.
                    raise ResearchStorageError("Apertura no registrada de forma completa")
                return "recorded"
        except SQLAlchemyError:
            raise ResearchStorageError("Falló la operación de almacenamiento científico") from None
