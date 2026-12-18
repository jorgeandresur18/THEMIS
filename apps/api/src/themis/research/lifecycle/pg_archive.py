"""Logical backup and replay using the PostgreSQL 17 clients in the test containers."""

from __future__ import annotations

import contextlib
import hashlib
import io
import json
import os
import re
import subprocess
from collections.abc import Sequence
from dataclasses import asdict, dataclass, field
from typing import BinaryIO
from uuid import uuid4

from ..domain.schema import SCHEMA_REVISION
from .journal import GENESIS, InvalidJournal, JournalEntry, verify_journal
from .restore import BackupManifest, InvalidBackup, restore_from_evidence

_DUMP_DB = "themis_research_test"
_RESTORE_DB = "themis_research_restore"
_HEX = re.compile(r"[0-9a-f]{64}")
_RUN_CLIENT = (
    'case "$1" in backup) PGPASSWORD=$RESEARCH_DB_BACKUP_PASSWORD;; '
    "migrator) PGPASSWORD=$RESEARCH_DB_MIGRATOR_PASSWORD;; *) exit 2;; esac; "
    'export PGPASSWORD; shift; exec "$@"'
)
# Default ACLs are cluster provisioning (init-research.sh sets them identically on every
# scientific cluster) and research_owner cannot replay the migrator's entry, so only the
# DEFAULT ACL entries are left out of the TOC; every other privilege is restored.
_RESTORE_CLIENT = (
    "PGPASSWORD=$RESEARCH_DB_MIGRATOR_PASSWORD; export PGPASSWORD; "
    "work=$(mktemp -d); trap 'rm -rf \"$work\"' EXIT; "
    'cat > "$work/dump"; '
    'pg_restore --list "$work/dump" > "$work/toc"; '
    'grep -v "^[0-9][0-9]*; [0-9][0-9]* [0-9][0-9]* DEFAULT ACL " "$work/toc" > "$work/list"; '
    "pg_restore --host=127.0.0.1 --no-password --username=research_migrator "
    f"--dbname={_RESTORE_DB} --single-transaction --exit-on-error --no-owner "
    '--role=research_owner --use-list="$work/list" "$work/dump"'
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
        *compose,
        "exec",
        "-T",
        service,
        "sh",
        "-ec",
        _RUN_CLIENT,
        "research-client",
        role,
        program,
        "--host=127.0.0.1",
        "--no-password",
        f"--username=research_{role}",
        f"--dbname={database}",
        *options,
    ]
    try:
        result = subprocess.run(
            command,
            stdin=source if source is not None else subprocess.DEVNULL,
            stdout=output if output is not None else subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            check=True,
        )
    except (OSError, subprocess.CalledProcessError):
        raise InvalidBackup("Falló una operación del cliente PostgreSQL científico") from None
    return result.stdout.decode("ascii").strip() if output is None else ""


# --- Evidence volumes (scripts/research/compose.archive.yaml) -----------------------------
# The journal lives only in research-lifecycle-data and dumps/manifests only in
# research-backup. Both are reached through one-shot helpers without network (the backup
# client only reaches research-db); a missing volume, journal or file fails closed.
# O-1 (HER-05 stage E1): the external volume names are parameters. The defaults are the
# HER-04 names, so existing evidence keeps working; a reproduction uses its own names and
# never touches evidence it did not create.
LIFECYCLE_VOLUME = "themis-research-lifecycle-data"
BACKUP_VOLUME = "themis-research-backup"
_VOLUME_NAME = re.compile(r"themis-research-[a-z0-9-]{1,60}", re.ASCII)
_RUN_LABEL = re.compile(r"[a-z0-9][a-z0-9-]{0,39}", re.ASCII)


@dataclass(frozen=True)
class EvidenceVolumes:
    """Names of the two external evidence volumes, passed to Compose as variables."""

    lifecycle: str = LIFECYCLE_VOLUME
    backup: str = BACKUP_VOLUME

    def __post_init__(self) -> None:
        if (
            not _VOLUME_NAME.fullmatch(self.lifecycle)
            or not _VOLUME_NAME.fullmatch(self.backup)
            or self.lifecycle == self.backup
        ):
            raise InvalidBackup("Nombres de evidencia científica no válidos")

    def environment(self) -> dict[str, str]:
        return {
            **os.environ,
            "RESEARCH_LIFECYCLE_VOLUME": self.lifecycle,
            "RESEARCH_BACKUP_VOLUME": self.backup,
        }


DEFAULT_EVIDENCE = EvidenceVolumes()
BACKUP_NAME = re.compile(r"SYN-BACKUP-[0-9a-f]{32}")
_JOURNAL = "/var/lib/research-lifecycle/journal.jsonl"
_BACKUPS = "/var/lib/research-backup"
_READ_JOURNAL = f"test -f {_JOURNAL}; cat {_JOURNAL}"
_INIT_JOURNAL = f"set -C; : > {_JOURNAL}; sync"
_APPEND_JOURNAL = f'[ "$(wc -c < {_JOURNAL})" -eq "$1" ]; printf "%s\\n" "$2" >> {_JOURNAL}; sync'
_READ_FILE = f'test -f "{_BACKUPS}/$1"; cat "{_BACKUPS}/$1"'
_WRITE_FILE = f'set -C; cat > "{_BACKUPS}/$1"; sync'
_REMOVE_FILE = f'rm -f "{_BACKUPS}/$1"'
_IDENTITY = f"""SELECT current_database() = 'themis_research_test'
    AND session_user = 'research_backup'
    AND current_setting('server_version_num')::int / 10000 = 17
    AND EXISTS (SELECT FROM ops.alembic_version WHERE version_num = '{SCHEMA_REVISION}')"""
_DUMP = (
    f'f="{_BACKUPS}/$1.dump"; '
    'psql_args="-XAtq -v ON_ERROR_STOP=1 -h research-db -U research_backup '
    '-d themis_research_test"; '
    '[ "$(psql $psql_args -c "$2")" = t ]; '
    "set -C; "
    "if ! pg_dump -h research-db -U research_backup -d themis_research_test --format=custom "
    '> "$f"; then rm -f "$f"; exit 1; fi; sync'
)


def _helper(
    compose: Sequence[str],
    service: str,
    script: str,
    *args: str,
    data: bytes | None = None,
    volumes: EvidenceVolumes = DEFAULT_EVIDENCE,
) -> bytes:
    command = [
        *compose,
        "--profile",
        "archive",
        "run",
        "--rm",
        "--no-deps",
        "-T",
        service,
        script,
        "evidence",
        *args,
    ]
    try:
        result = subprocess.run(
            command,
            input=data if data is not None else b"",
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            check=True,
            env=volumes.environment(),
        )
    except (OSError, subprocess.CalledProcessError):
        raise OSError("Evidencia científica ausente o inaccesible") from None
    return result.stdout


def _backup_name(name: str) -> str:
    if not BACKUP_NAME.fullmatch(name):
        raise InvalidBackup("Identificador de respaldo no válido")
    return name


@dataclass(frozen=True)
class VolumeEvidence:
    """Dump of one backup and the journal, read again from their volumes on each call."""

    compose: tuple[str, ...]
    name: str
    volumes: EvidenceVolumes = field(default=DEFAULT_EVIDENCE)

    def read_dump(self) -> bytes:
        dump = _helper(
            self.compose,
            "research-backup-store",
            _READ_FILE,
            f"{self.name}.dump",
            volumes=self.volumes,
        )
        if not dump:
            raise OSError("Volcado vacío")
        return dump

    def read_journal(self) -> bytes:
        return _helper(self.compose, "research-lifecycle", _READ_JOURNAL, volumes=self.volumes)


def _journal(
    compose: Sequence[str], environment: str, volumes: EvidenceVolumes
) -> tuple[bytes, tuple[JournalEntry, ...]]:
    try:
        raw = _helper(compose, "research-lifecycle", _READ_JOURNAL, volumes=volumes)
        return raw, verify_journal(io.BytesIO(raw), environment=environment)
    except (OSError, InvalidJournal):
        raise InvalidBackup("Diario científico no verificable") from None


def _head(entries: tuple[JournalEntry, ...]) -> tuple[int, str]:
    return len(entries), entries[-1].digest if entries else GENESIS


def initialize_evidence(
    compose: Sequence[str],
    *,
    volumes: EvidenceVolumes = DEFAULT_EVIDENCE,
    run_label: str | None = None,
) -> None:
    """Create both evidence volumes and an empty journal; refuse if either already exists.

    ``run_label`` tags the volumes of one reproduction, so that its own cleanup can prove it
    only removes what that run created (O-1).
    """
    if run_label is not None and not _RUN_LABEL.fullmatch(run_label):
        raise InvalidBackup("Etiqueta de ejecución no válida")
    for volume in (volumes.lifecycle, volumes.backup):
        if (
            subprocess.run(
                ["docker", "volume", "inspect", volume],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                check=False,
            ).returncode
            == 0
        ):
            raise InvalidBackup("La evidencia científica ya existe; no se reinicializa")
    labels = ["--label", "themis.domain=research"]
    if run_label is not None:
        labels += ["--label", f"themis.evidence.run={run_label}"]
    try:
        for volume, purpose in ((volumes.lifecycle, "journal"), (volumes.backup, "backup")):
            subprocess.run(
                [
                    "docker",
                    "volume",
                    "create",
                    *labels,
                    "--label",
                    f"themis.purpose={purpose}",
                    volume,
                ],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                check=True,
            )
        _helper(compose, "research-lifecycle", _INIT_JOURNAL, volumes=volumes)
    except (OSError, subprocess.CalledProcessError):
        raise InvalidBackup("No se pudo inicializar la evidencia científica") from None


def append_test_intent(
    compose: Sequence[str],
    *,
    environment: str,
    response_digest: str,
    volumes: EvidenceVolumes = DEFAULT_EVIDENCE,
) -> tuple[int, str]:
    """Test-only injection of a synthetic intent (ADR-0021 §8.4); withdrawal is MNE-11."""
    raw, entries = _journal(compose, environment, volumes)
    sequence, previous = _head(entries)
    entry = JournalEntry(
        sequence + 1, previous, environment, "withdrawal", _hex(response_digest), "intent"
    )
    try:
        _helper(
            compose,
            "research-lifecycle",
            _APPEND_JOURNAL,
            str(len(raw)),
            entry.encode().decode(),
            volumes=volumes,
        )
    except OSError:
        raise InvalidBackup("No se pudo registrar la intención sintética") from None
    return entry.sequence, entry.digest


def write_logical_backup(
    compose: Sequence[str], *, environment: str, volumes: EvidenceVolumes = DEFAULT_EVIDENCE
) -> tuple[str, BackupManifest]:
    """Dump into research-backup; publish the manifest only if the journal stayed stable."""
    _, entries = _journal(compose, environment, volumes)
    boundary = _head(entries)
    name = f"SYN-BACKUP-{uuid4().hex}"
    try:
        _helper(compose, "research-backup-client", _DUMP, name, _IDENTITY, volumes=volumes)
        dump = VolumeEvidence(tuple(compose), name, volumes).read_dump()
        if _head(_journal(compose, environment, volumes)[1]) != boundary:
            raise InvalidBackup("Diario modificado durante el respaldo")
        manifest = BackupManifest(
            environment, hashlib.sha256(dump).hexdigest(), boundary[0], boundary[1]
        )
        _helper(
            compose,
            "research-backup-store",
            _WRITE_FILE,
            f"{name}.manifest.json",
            data=json.dumps(asdict(manifest), sort_keys=True).encode("ascii") + b"\n",
            volumes=volumes,
        )
    except BaseException:
        with contextlib.suppress(OSError):
            _helper(compose, "research-backup-store", _REMOVE_FILE, f"{name}.dump", volumes=volumes)
        raise
    return name, manifest


def read_backup_manifest(
    compose: Sequence[str], name: str, *, volumes: EvidenceVolumes = DEFAULT_EVIDENCE
) -> BackupManifest:
    try:
        data = json.loads(
            _helper(
                compose,
                "research-backup-store",
                _READ_FILE,
                f"{_backup_name(name)}.manifest.json",
                volumes=volumes,
            )
        )
        # HER-05: schema_revision is mandatory, so r0001 manifests (stage E1) are refused here
        # before any restore, and E1 refuses r0002 manifests for the extra key (N23-08).
        if not isinstance(data, dict) or data.keys() != {
            "environment",
            "dump_digest",
            "journal_sequence",
            "journal_digest",
            "schema_revision",
        }:
            raise ValueError
        manifest = BackupManifest(**data)
        if (
            not isinstance(manifest.environment, str)
            or type(manifest.journal_sequence) is not int
            or not isinstance(manifest.dump_digest, str)
            or not isinstance(manifest.journal_digest, str)
            or manifest.schema_revision != SCHEMA_REVISION
        ):
            raise ValueError
        _hex(manifest.dump_digest)
        _hex(manifest.journal_digest)
    except (OSError, ValueError, TypeError):
        raise InvalidBackup("Manifiesto de respaldo ausente o inválido") from None
    return manifest


class PostgresRestoreTarget:
    """Only restores to the dedicated cluster where research_app cannot connect."""

    def __init__(self, compose: Sequence[str]) -> None:
        self._compose = tuple(compose)

    def _sql(self, statement: str) -> str:
        return _client(
            self._compose,
            _RESTORE_DB,
            "migrator",
            "psql",
            "-XAtq",
            "-v",
            "ON_ERROR_STOP=1",
            "-c",
            statement,
        )

    def _require_closed(self, *, empty: bool = False) -> None:
        condition = "AND to_regnamespace('ops') IS NULL" if empty else ""
        if (
            self._sql(f"""
            SELECT current_database() = 'themis_research_restore'
                AND current_setting('cluster_name') = 'themis_research_restore'
                AND session_user = 'research_migrator'
                AND current_setting('server_version_num')::int / 10000 = 17
                AND pg_get_userbyid(datdba) = 'research_owner'
                AND NOT has_database_privilege('research_app', datname, 'CONNECT')
                AND NOT has_database_privilege('research_operator', datname, 'CONNECT')
                AND NOT has_database_privilege('research_approver', datname, 'CONNECT')
                AND NOT has_database_privilege('research_analyst', datname, 'CONNECT')
                AND NOT has_database_privilege('research_importer', datname, 'CONNECT')
                {condition}
            FROM pg_database WHERE datname = current_database()
        """)
            != "t"
        ):
            raise InvalidBackup("El destino no es el clúster aislado requerido")

    def restore_dump(self, source: BinaryIO) -> None:
        self._require_closed(empty=True)
        command = [
            *self._compose,
            "exec",
            "-T",
            "research-restore-db",
            "sh",
            "-ec",
            _RESTORE_CLIENT,
            "research-restore",
        ]
        try:
            # Bytes, not a file object: the dump may come from memory (volume evidence).
            subprocess.run(
                command,
                input=source.read(),
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                check=True,
            )
        except (OSError, subprocess.CalledProcessError):
            raise InvalidBackup("Falló una operación del cliente PostgreSQL científico") from None
        self._require_closed()
        if self._sql("SELECT version_num FROM ops.alembic_version") != SCHEMA_REVISION:
            raise InvalidBackup("El volcado restaurado no corresponde a la revisión científica")
        # The provisioned default privileges must still withhold EXECUTE from PUBLIC.
        if (
            self._sql("""
            SELECT count(*) = 2 AND bool_and(NOT EXISTS (
                       SELECT FROM aclexplode(d.defaclacl) AS a WHERE a.grantee = 0))
            FROM pg_default_acl AS d
            WHERE d.defaclobjtype = 'f' AND d.defaclnamespace = 0
              AND pg_get_userbyid(d.defaclrole) IN ('research_owner', 'research_migrator')
        """)
            != "t"
        ):
            raise InvalidBackup("Privilegios por defecto del destino incompatibles")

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
    source: Sequence[str],
    target: Sequence[str],
    name: str,
    *,
    environment: str,
    expected_journal_head: str,
    volumes: EvidenceVolumes = DEFAULT_EVIDENCE,
) -> None:
    """Restore a backup from research-backup, replaying research-lifecycle-data; stay offline.

    The expected current head comes from independent custody, never from the journal itself.
    """
    head = _hex(expected_journal_head)
    manifest = read_backup_manifest(source, name, volumes=volumes)
    restore_from_evidence(
        PostgresRestoreTarget(target),
        VolumeEvidence(tuple(source), _backup_name(name), volumes),
        manifest,
        environment=environment,
        expected_journal_head=head,
    )


def _hex(value: str) -> str:
    if not _HEX.fullmatch(value):
        raise InvalidBackup("Huella científica no válida")
    return value
