"""SQLAlchemy Core adapter of frozen snapshots (MNE-09, ADR-0024, r0003).

Two separate credentials, never both in one process: ``research_operator`` freezes a paused
or closed campaign through ``snapshot.freeze``; ``research_analyst`` reads a frozen snapshot
in a read-only transaction. Rows are read in the order of their salted key, never by
``ctid`` or ``xmin`` (AC-25). Failures are reported without parameters or server text.
"""

from __future__ import annotations

from dataclasses import dataclass

from sqlalchemy import URL, Connection, Engine, create_engine, text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.pool import NullPool

from ..analysis.snapshot import CounterValue, Snapshot, SnapshotRow, VersionRef
from .postgres import ResearchStorageError
from .version_gate import verify_database_identity

_ANALYST_LIMITS = (
    "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY",
    "SET LOCAL statement_timeout = '60s'",
    "SET LOCAL lock_timeout = '5s'",
)
# MNE-11: registering a publication locks its campaign (``FOR UPDATE``).
_PUBLICATION_LIMITS = (
    "SET TRANSACTION ISOLATION LEVEL READ COMMITTED, READ WRITE",
    "SET LOCAL statement_timeout = '60s'",
    "SET LOCAL lock_timeout = '5s'",
)


def _engine(role: str, password: str, database: str = "themis_research_test") -> Engine:
    url = URL.create(
        "postgresql+psycopg",
        username=role,
        password=password,
        host="research-db",
        database=database,
    )
    return create_engine(url, hide_parameters=True, poolclass=NullPool)


def operator_engine(password: str, database: str = "themis_research_test") -> Engine:
    """ADR-0033: the operator of a real profile connects to the database of that profile."""
    return _engine("research_operator", password, database)


@dataclass(frozen=True)
class Publication:
    """One entry of the immutable publication registry (r0004, MNE-11)."""

    snapshot: str
    position: int
    document_fingerprint: str


class SnapshotFreezer:
    """research_operator: one freeze per call, in its own transaction."""

    def __init__(self, engine: Engine) -> None:
        self._engine = engine

    @classmethod
    def disposable(cls, password: str) -> SnapshotFreezer:
        return cls(_engine("research_operator", password))

    def close(self) -> None:
        self._engine.dispose()

    def freeze(self, campaign: str, code: str) -> int:
        try:
            with self._engine.begin() as connection:
                verify_database_identity(connection, "research_operator")
                return int(
                    connection.execute(
                        text("SELECT snapshot.freeze(:campaign, :code)"),
                        {"campaign": campaign, "code": code},
                    ).scalar_one()
                )
        except SQLAlchemyError:
            raise ResearchStorageError("Falló el congelamiento de la instantánea") from None


class SnapshotReader:
    """research_analyst: SELECT on the snapshot schema only (RNF-17)."""

    def __init__(self, engine: Engine) -> None:
        self._engine = engine

    @classmethod
    def disposable(cls, password: str) -> SnapshotReader:
        return cls(_engine("research_analyst", password))

    def close(self) -> None:
        self._engine.dispose()

    def load(self, code: str) -> Snapshot:
        return self.load_with_campaign(code)[0]

    def load_with_campaign(self, code: str) -> tuple[Snapshot, tuple[Publication, ...]]:
        """The snapshot and the registered publications of its campaign, in their order,
        read in the same transaction (MNE-11: the registry, not the operator, says what was
        published; every publication is audited together with this one)."""
        try:
            with self._engine.connect() as connection, connection.begin():
                for statement in _ANALYST_LIMITS:
                    connection.exec_driver_sql(statement)
                # The revision is checked by the startup gate that precedes this command; the
                # analyst cannot read ``ops`` (each snapshot also records its revision by CHECK).
                verify_database_identity(connection, "research_analyst")
                snapshot = read_snapshot(connection, code)
                return snapshot, campaign_publications(connection, snapshot.campaign)
        except SQLAlchemyError:
            raise ResearchStorageError("Falló la lectura de la instantánea") from None

    def record_publication(
        self, code: str, document: str, markdown: str, previous: tuple[str, ...]
    ) -> int:
        """Register a verified publication; the database refuses it unless ``previous`` is
        exactly the registered publications of the campaign, in order. The only write of
        research_analyst: its sessions are read-only by default (defense in depth), so this
        one transaction is opened read-write explicitly; the role can only execute
        ``snapshot.record_publication``."""
        try:
            with self._engine.begin() as connection:
                for statement in _PUBLICATION_LIMITS:
                    connection.exec_driver_sql(statement)
                verify_database_identity(connection, "research_analyst")
                return int(
                    connection.execute(
                        text("SELECT snapshot.record_publication(:code, :doc, :md, :previous)"),
                        {"code": code, "doc": document, "md": markdown, "previous": list(previous)},
                    ).scalar_one()
                )
        except SQLAlchemyError:
            raise ResearchStorageError("Falló el registro de la publicación") from None

    def load_many(self, codes: tuple[str, ...]) -> tuple[Snapshot, ...]:
        try:
            with self._engine.connect() as connection, connection.begin():
                for statement in _ANALYST_LIMITS:
                    connection.exec_driver_sql(statement)
                verify_database_identity(connection, "research_analyst")
                return tuple(read_snapshot(connection, code) for code in codes)
        except SQLAlchemyError:
            raise ResearchStorageError("Falló la lectura de la instantánea") from None


def campaign_publications(connection: Connection, campaign: str) -> tuple[Publication, ...]:
    return tuple(
        Publication(row.snapshot, int(row.position), str(row.document_fingerprint))
        for row in connection.execute(
            text("""
            SELECT snapshot, position, document_fingerprint FROM snapshot.publications
            WHERE campaign = :campaign ORDER BY position
            """),
            {"campaign": campaign},
        )
    )


def read_snapshot(connection: Connection, code: str) -> Snapshot:
    header = connection.execute(
        text("""
        SELECT code, campaign, campaign_status, campaign_opens_on::text,
               campaign_deadline_on::text, frozen_on::text, row_count, dataset_kind
        FROM snapshot.snapshots WHERE code = :code
        """),
        {"code": code},
    ).one_or_none()
    if header is None:
        raise ValueError("Instantánea inexistente")
    versions = tuple(
        VersionRef(row.code, row.kind, row.algorithm, row.fingerprint, bytes(row.canonical_payload))
        for row in connection.execute(
            text("""
            SELECT code, kind, algorithm, fingerprint, canonical_payload
            FROM snapshot.versions WHERE snapshot = :code ORDER BY code
            """),
            {"code": code},
        )
    )
    rows = tuple(
        SnapshotRow(
            bytes(row.sort_key).hex(),
            row.instrument_version,
            row.consent_text_version,
            dict(row.answers),
        )
        for row in connection.execute(
            text("""
            SELECT sort_key, instrument_version, consent_text_version, answers
            FROM snapshot.rows WHERE snapshot = :code ORDER BY sort_key
            """),
            {"code": code},
        )
    )
    if len(rows) != header.row_count:
        raise ValueError("Instantánea incompleta")
    counters = tuple(
        CounterValue(row.code, row.instrument_version, row.channel, int(row.value))
        for row in connection.execute(
            text("""
            SELECT code, instrument_version, channel, value
            FROM snapshot.counters WHERE snapshot = :code
            ORDER BY code, instrument_version NULLS FIRST, channel NULLS FIRST
            """),
            {"code": code},
        )
    )
    return Snapshot(
        header.code,
        header.campaign,
        header.campaign_status,
        header.campaign_opens_on,
        header.campaign_deadline_on,
        header.frozen_on,
        versions,
        rows,
        counters,
        header.dataset_kind,
    )
