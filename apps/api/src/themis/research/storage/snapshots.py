"""SQLAlchemy Core adapter of frozen snapshots (MNE-09, ADR-0024, r0003).

Two separate credentials, never both in one process: ``research_operator`` freezes a paused
or closed campaign through ``snapshot.freeze``; ``research_analyst`` reads a frozen snapshot
in a read-only transaction. Rows are read in the order of their salted key, never by
``ctid`` or ``xmin`` (AC-25). Failures are reported without parameters or server text.
"""

from __future__ import annotations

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


def _engine(role: str, password: str) -> Engine:
    url = URL.create(
        "postgresql+psycopg",
        username=role,
        password=password,
        host="research-db",
        database="themis_research_test",
    )
    return create_engine(url, hide_parameters=True, poolclass=NullPool)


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

    def load_with_campaign(self, code: str) -> tuple[Snapshot, tuple[str, ...]]:
        """The snapshot and the codes of every other snapshot of its campaign, read in the
        same transaction (MNE-10: successive publications are audited together)."""
        try:
            with self._engine.connect() as connection, connection.begin():
                for statement in _ANALYST_LIMITS:
                    connection.exec_driver_sql(statement)
                # The revision is checked by the startup gate that precedes this command; the
                # analyst cannot read ``ops`` (each snapshot also records r0003 by CHECK).
                verify_database_identity(connection, "research_analyst")
                snapshot = read_snapshot(connection, code)
                return snapshot, campaign_snapshots(connection, snapshot.campaign, code)
        except SQLAlchemyError:
            raise ResearchStorageError("Falló la lectura de la instantánea") from None

    def load_many(self, codes: tuple[str, ...]) -> tuple[Snapshot, ...]:
        try:
            with self._engine.connect() as connection, connection.begin():
                for statement in _ANALYST_LIMITS:
                    connection.exec_driver_sql(statement)
                verify_database_identity(connection, "research_analyst")
                return tuple(read_snapshot(connection, code) for code in codes)
        except SQLAlchemyError:
            raise ResearchStorageError("Falló la lectura de la instantánea") from None


def campaign_snapshots(connection: Connection, campaign: str, excluded: str) -> tuple[str, ...]:
    return tuple(
        row.code
        for row in connection.execute(
            text("""
            SELECT code FROM snapshot.snapshots
            WHERE campaign = :campaign AND code <> :code ORDER BY frozen_on, row_count, code
            """),
            {"campaign": campaign, "code": excluded},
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
