"""SQLAlchemy Core adapter of the batch importer; connects only as research_importer.

One transaction per import attempt, READ COMMITTED, with local resource limits. A dry run
always rolls back. Failures are reported without parameters or server diagnostics.
"""

from __future__ import annotations

from collections.abc import Iterator, Mapping, Sequence
from contextlib import contextmanager
from typing import cast

from sqlalchemy import URL, Connection, Engine, LargeBinary, bindparam, create_engine, text
from sqlalchemy.dialects.postgresql import ARRAY, JSONB
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.pool import NullPool
from sqlalchemy.sql.elements import TextClause

from ..intake.manifest import BatchManifest
from ..intake.service import Decision
from .postgres import ResearchStorageError
from .version_gate import verify_database_identity
from .versions import AnchoredVersions

_PRECHECK = frozenset(
    {
        "already_admitted",
        "closed_limit",
        "closed_deadline",
        "closed_early",
        "deadline",
        "not_open",
        "paused",
        "limit",
        "invalid",
    }
)
STATUS_RESULTS = _PRECHECK | {"proceed"}
CAPACITY_RESULTS = _PRECHECK | {"capacity", "fits"}
DECISION_RESULTS = _PRECHECK | {"capacity", "admitted", "retry_required"}
# The role defaults (init-research.sh) also set transaction_timeout; these bound this attempt.
_LIMITS = (
    "SET LOCAL lock_timeout = '5s'",
    "SET LOCAL statement_timeout = '30s'",
    "SET LOCAL idle_in_transaction_session_timeout = '30s'",
)
_STATUS = text("SELECT admission.batch_status(:campaign, :digest, :batch, :instrument)").bindparams(
    bindparam("digest", type_=LargeBinary)
)
_CAPACITY = text(
    "SELECT admission.batch_capacity(:campaign, :digest, :batch, :instrument, :k02)"
).bindparams(
    bindparam("digest", type_=LargeBinary),
    bindparam("k02", type_=ARRAY(LargeBinary)),
)
_DECIDE = text(
    "SELECT admission.admit_batch(:campaign, :batch, :digest, :instrument, :declared, :rows,"
    " :structure_ok, :content_ok)"
).bindparams(
    bindparam("digest", type_=LargeBinary),
    bindparam("rows", type_=JSONB(none_as_null=True)),
)


def _envelope(manifest: BatchManifest) -> dict[str, object]:
    return {
        "campaign": manifest.campaign,
        "digest": manifest.file_digest,
        "batch": manifest.batch_code,
        "instrument": manifest.instrument_version,
    }


class PostgresBatchTransaction:
    def __init__(self, connection: Connection) -> None:
        self._connection = connection

    def _scalar(self, statement: TextClause, parameters: Mapping[str, object]) -> object:
        try:
            return self._connection.execute(statement, dict(parameters)).scalar_one()
        except SQLAlchemyError:
            raise ResearchStorageError("Falló la operación de importación científica") from None

    def status(self, manifest: BatchManifest) -> str:
        result = self._scalar(_STATUS, _envelope(manifest))
        if not isinstance(result, str) or result not in STATUS_RESULTS:
            raise ResearchStorageError("Resultado científico no reconocido")
        return result

    def capacity(self, manifest: BatchManifest, k02_digests: Sequence[bytes]) -> str:
        result = self._scalar(_CAPACITY, {**_envelope(manifest), "k02": list(k02_digests)})
        if not isinstance(result, str) or result not in CAPACITY_RESULTS:
            raise ResearchStorageError("Resultado científico no reconocido")
        return result

    def decide(
        self,
        manifest: BatchManifest,
        rows: Sequence[Mapping[str, object]] | None,
        *,
        structure_ok: bool | None,
        content_ok: bool | None,
    ) -> Decision:
        result = self._scalar(
            _DECIDE,
            {
                **_envelope(manifest),
                "declared": manifest.rows,
                "rows": [dict(row) for row in rows] if rows is not None else None,
                "structure_ok": structure_ok,
                "content_ok": content_ok,
            },
        )
        if not isinstance(result, dict) or result.get("result") not in DECISION_RESULTS:
            raise ResearchStorageError("Resultado científico no reconocido")
        admitted, duplicates = result.get("admitted_rows"), result.get("duplicate_rows")
        coded = result.get("coded_digests", [])
        if result["result"] == "admitted" and not (
            type(admitted) is int
            and type(duplicates) is int
            and isinstance(coded, list)
            and all(isinstance(d, str) for d in coded)
            and len(set(coded)) == len(coded) == admitted
        ):
            raise ResearchStorageError("Resultado científico no reconocido")
        return Decision(
            cast(str, result["result"]),
            cast(int | None, admitted),
            cast(int | None, duplicates),
            frozenset(cast(list[str], coded)),
        )


class PostgresBatchStorage:
    def __init__(self, engine: Engine) -> None:
        self._engine = engine

    def close(self) -> None:
        self._engine.dispose()

    def anchored_versions(self, pinned: Mapping[str, tuple[str, str]]) -> AnchoredVersions:
        """Resolver over the importer engine (SELECT on instrument.approved_versions only)."""
        return AnchoredVersions(self._engine, pinned)

    @classmethod
    def disposable(cls, password: str) -> PostgresBatchStorage:
        url = URL.create(
            "postgresql+psycopg",
            username="research_importer",
            password=password,
            host="research-db",
            database="themis_research_test",
        )
        return cls(
            create_engine(
                url, hide_parameters=True, poolclass=NullPool, isolation_level="READ COMMITTED"
            )
        )

    @contextmanager
    def transaction(self, *, dry_run: bool) -> Iterator[PostgresBatchTransaction]:
        try:
            with self._engine.connect() as connection:
                transaction = connection.begin()
                try:
                    verify_database_identity(connection, "research_importer")
                    for statement in _LIMITS:
                        connection.exec_driver_sql(statement)
                    yield PostgresBatchTransaction(connection)
                except BaseException:
                    transaction.rollback()
                    raise
                if dry_run:
                    transaction.rollback()
                else:
                    transaction.commit()
        except SQLAlchemyError:
            raise ResearchStorageError("Falló la operación de importación científica") from None
