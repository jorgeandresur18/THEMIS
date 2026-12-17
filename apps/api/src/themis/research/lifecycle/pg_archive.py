"""Logical backup and replay using the PostgreSQL 17 clients in the test containers."""

from __future__ import annotations

import hashlib
import re
import subprocess
from collections.abc import Sequence
from pathlib import Path
from typing import BinaryIO

from .journal import GENESIS, InvalidJournal, verify_journal
from .restore import BackupManifest, InvalidBackup, restore_isolated

_DUMP_DB = "themis_research_test"
_RESTORE_DB = "themis_research_restore"
_HEX = re.compile(r"[0-9a-f]{64}")
_RUN_CLIENT = (
    'case "$1" in backup) PGPASSWORD=$RESEARCH_DB_BACKUP_PASSWORD;; '
    'migrator) PGPASSWORD=$RESEARCH_DB_MIGRATOR_PASSWORD;; *) exit 2;; esac; '
    'export PGPASSWORD; shift; exec "$@"'
)


def _client(
    compose: Sequence[str],
    database: str,
    role: str,
    program: str,
    *options: str,
    source: BinaryIO | None = None,
    output: BinaryIO | None = None,
) -> str:
    service = "research-restore-db" if database == _RESTORE_DB else "research-db"
    command = [
        *compose, "exec", "-T", service, "sh", "-ec", _RUN_CLIENT, "research-client", role,
        program, "--host=127.0.0.1", "--no-password", f"--username=research_{role}",
        f"--dbname={database}", *options,
    ]
    try:
        result = subprocess.run(
            command, stdin=source if source is not None else subprocess.DEVNULL,
            stdout=output if output is not None else subprocess.PIPE, stderr=subprocess.DEVNULL,
            check=True,
        )
    except (OSError, subprocess.CalledProcessError):
        raise InvalidBackup("Falló una operación del cliente PostgreSQL científico") from None
    return result.stdout.decode("ascii").strip() if output is None else ""


def _journal_head(journal: Path, environment: str) -> tuple[int, str]:
    try:
        with journal.open("rb") as source:
            entries = verify_journal(source, environment=environment)
    except (OSError, InvalidJournal):
        raise InvalidBackup("Diario científico no verificable") from None
    return len(entries), entries[-1].digest if entries else GENESIS


def write_logical_backup(
    compose: Sequence[str], dump: Path, journal: Path, *, environment: str
) -> BackupManifest:
    """Create a new dump; publish its manifest only if the journal stayed stable."""
    boundary, head = _journal_head(journal, environment)
    identity = _client(
        compose, _DUMP_DB, "backup", "psql", "-XAtq", "-v", "ON_ERROR_STOP=1", "-c",
        """SELECT current_database() = 'themis_research_test'
               AND session_user = 'research_backup'
               AND current_setting('server_version_num')::int / 10000 = 17
               AND EXISTS (SELECT FROM ops.alembic_version
                           WHERE version_num = 'r0001_scientific_storage')""",
    )
    if identity != "t":
        raise InvalidBackup("Identidad del origen de respaldo incompatible")
    created = False
    try:
        with dump.open("x+b") as output:
            created = True
            _client(compose, _DUMP_DB, "backup", "pg_dump", "--format=custom", output=output)
            if output.tell() == 0 or _journal_head(journal, environment) != (boundary, head):
                raise InvalidBackup("Volcado vacío o diario modificado durante el respaldo")
            output.seek(0)
            digest = hashlib.file_digest(output, "sha256").hexdigest()
    except BaseException:
        if created:
            dump.unlink(missing_ok=True)
        raise
    return BackupManifest(environment, digest, boundary, head)


class PostgresRestoreTarget:
    """Only restores to the dedicated cluster where research_app cannot connect."""

    def __init__(self, compose: Sequence[str]) -> None:
        self._compose = tuple(compose)

    def _sql(self, statement: str) -> str:
        return _client(
            self._compose, _RESTORE_DB, "migrator", "psql",
            "-XAtq", "-v", "ON_ERROR_STOP=1", "-c", statement,
        )

    def _require_closed(self, *, empty: bool = False) -> None:
        condition = "AND to_regnamespace('ops') IS NULL" if empty else ""
        if self._sql(f"""
            SELECT current_database() = 'themis_research_restore'
                AND current_setting('cluster_name') = 'themis_research_restore'
                AND session_user = 'research_migrator'
                AND current_setting('server_version_num')::int / 10000 = 17
                AND pg_get_userbyid(datdba) = 'research_owner'
                AND NOT has_database_privilege('research_app', datname, 'CONNECT')
                AND NOT has_database_privilege('research_operator', datname, 'CONNECT')
                AND NOT has_database_privilege('research_approver', datname, 'CONNECT')
                AND NOT has_database_privilege('research_analyst', datname, 'CONNECT')
                {condition}
            FROM pg_database WHERE datname = current_database()
        """) != "t":
            raise InvalidBackup("El destino no es el clúster aislado requerido")

    def restore_dump(self, source: BinaryIO) -> None:
        self._require_closed(empty=True)
        _client(
            self._compose, _RESTORE_DB, "migrator", "pg_restore",
            "--single-transaction", "--exit-on-error", "--no-owner", "--role=research_owner",
            source=source,
        )
        self._require_closed()
        if self._sql("SELECT version_num FROM ops.alembic_version") != "r0001_scientific_storage":
            raise InvalidBackup("El volcado restaurado no corresponde a la revisión científica")

    def replay_withdrawal(self, response_digest: str) -> None:
        digest = _hex(response_digest)
        self._sql(f"""
            SET ROLE research_owner;
            WITH removed AS (
                DELETE FROM corpus.responses
                WHERE encode(sha256(convert_to(response_id, 'UTF8')), 'hex') = '{digest}'
                RETURNING campaign, instrument_version
            )
            INSERT INTO admission.counters AS existing (campaign, instrument_version, code, value)
            SELECT campaign, instrument_version, 'CNT-10', count(*)
            FROM removed GROUP BY campaign, instrument_version
            ON CONFLICT (campaign, instrument_version, code, channel) DO UPDATE
            SET value = existing.value + excluded.value;
        """)

    def contains_response(self, response_digest: str) -> bool:
        digest = _hex(response_digest)
        result = self._sql(f"""
            SELECT EXISTS (SELECT FROM corpus.responses
                WHERE encode(sha256(convert_to(response_id, 'UTF8')), 'hex') = '{digest}')
        """)
        if result not in ("t", "f"):
            raise InvalidBackup("Comprobación de retiro no concluyente")
        return result == "t"

    def record_verified(self, manifest: BackupManifest, journal_head: str) -> None:
        self._require_closed()
        dump_digest, head = _hex(manifest.dump_digest), _hex(journal_head)
        self._sql(f"""
            SET ROLE research_owner;
            CREATE TABLE ops.restore_verification (
                dump_digest instrument.sha256_hex NOT NULL,
                journal_head instrument.sha256_hex NOT NULL,
                actor name NOT NULL DEFAULT session_user,
                recorded_at timestamptz NOT NULL DEFAULT clock_timestamp(),
                dataset_kind text NOT NULL DEFAULT 'synthetic' CHECK (dataset_kind = 'synthetic')
            );
            INSERT INTO ops.restore_verification (dump_digest, journal_head)
            VALUES ('{dump_digest}', '{head}');
        """)


def restore_logical_backup(
    compose: Sequence[str], dump: Path, journal: Path, manifest: BackupManifest,
    *, environment: str, expected_journal_head: str,
) -> None:
    """Require the expected current head from independent custody, then stay offline."""
    target = PostgresRestoreTarget(compose)
    restore_isolated(
        target, dump, journal, manifest, environment=environment,
        expected_journal_head=_hex(expected_journal_head),
    )


def _hex(value: str) -> str:
    if not _HEX.fullmatch(value):
        raise InvalidBackup("Huella científica no válida")
    return value
