"""Preverificación del volcado lógico y del diario antes de restaurar en aislamiento."""

from __future__ import annotations

import hashlib
import io
from dataclasses import dataclass
from pathlib import Path
from typing import BinaryIO, Protocol

from ..domain.schema import SCHEMA_REVISION
from .journal import GENESIS, InvalidJournal, JournalEntry, verify_journal


@dataclass(frozen=True)
class BackupManifest:
    environment: str
    dump_digest: str
    journal_sequence: int
    journal_digest: str
    # HER-05 (ADR-0023 §11, N23-08): the schema revision of the dump, checked before any
    # restore, so a backup is only restorable by the code of its own revision and an
    # incompatible one leaves the target untouched. r0001 manifests lack it (stage E1 reads them).
    schema_revision: str = SCHEMA_REVISION


class InvalidBackup(ValueError):
    """El respaldo no reúne las condiciones para comenzar la restauración."""


class RestoreEvidence(Protocol):
    """Origen del volcado y del diario. Cada lectura vuelve a la fuente custodiada.

    Una evidencia ausente o ilegible debe producir ``OSError`` (fallo cerrado).
    """

    def read_dump(self) -> bytes: ...

    def read_journal(self) -> bytes: ...


@dataclass(frozen=True)
class FileEvidence:
    """Evidencia en archivos locales (pruebas unitarias y herramientas de diagnóstico)."""

    dump: Path
    journal: Path

    def read_dump(self) -> bytes:
        return self.dump.read_bytes()

    def read_journal(self) -> bytes:
        return self.journal.read_bytes()


def verify_restore_inputs(
    dump: Path, journal: Path, manifest: BackupManifest, *, environment: str
) -> tuple[JournalEntry, ...]:
    """Devuelve el diario completo verificado; no efectúa ni habilita la reapertura."""
    return verify_evidence(FileEvidence(dump, journal), manifest, environment=environment)


def verify_evidence(
    evidence: RestoreEvidence, manifest: BackupManifest, *, environment: str
) -> tuple[JournalEntry, ...]:
    try:
        dump = evidence.read_dump()
    except OSError:
        raise InvalidBackup("Volcado ausente o ilegible") from None
    return _verify_source(dump, evidence, manifest, environment=environment)


def _verify_source(
    dump: bytes, evidence: RestoreEvidence, manifest: BackupManifest, *, environment: str
) -> tuple[JournalEntry, ...]:
    if not environment or manifest.environment != environment:
        raise InvalidBackup("Entorno de respaldo incompatible")
    if manifest.schema_revision != SCHEMA_REVISION:
        raise InvalidBackup("Revisión científica del respaldo incompatible")
    try:
        if hashlib.sha256(dump).hexdigest() != manifest.dump_digest:
            raise InvalidBackup("Huella del volcado incompatible")
        entries = verify_journal(io.BytesIO(evidence.read_journal()), environment=environment)
    except (OSError, InvalidJournal):
        raise InvalidBackup("Volcado o diario ausente, ilegible o inválido") from None

    boundary = manifest.journal_sequence
    if type(boundary) is not int or not 0 <= boundary <= len(entries):
        raise InvalidBackup("La secuencia del respaldo no existe en el diario")
    boundary_digest = entries[boundary - 1].digest if boundary else GENESIS
    if boundary_digest != manifest.journal_digest:
        raise InvalidBackup("El anclaje del diario no coincide")
    return entries


class IsolatedRestoreTarget(Protocol):
    """Contrato de un destino desechable no habilitado para servir."""

    def restore_dump(self, source: BinaryIO) -> None: ...

    def replay_withdrawal(self, response_digest: str) -> None:
        """Aplica una intención de forma idempotente, también si sigue pendiente."""
        ...

    def contains_response(self, response_digest: str) -> bool: ...

    def record_verified(self, manifest: BackupManifest, journal_head: str) -> None: ...


def restore_isolated(
    target: IsolatedRestoreTarget,
    dump: Path,
    journal: Path,
    manifest: BackupManifest,
    *,
    environment: str,
    expected_journal_head: str | None = None,
) -> None:
    """Restaura con insumos estabilizados y un destino aislado que no sirve tráfico."""
    restore_from_evidence(
        target,
        FileEvidence(dump, journal),
        manifest,
        environment=environment,
        expected_journal_head=expected_journal_head,
    )


def restore_from_evidence(
    target: IsolatedRestoreTarget,
    evidence: RestoreEvidence,
    manifest: BackupManifest,
    *,
    environment: str,
    expected_journal_head: str | None = None,
) -> None:
    """Como ``restore_isolated``, con la evidencia leída de su almacenamiento custodiado."""
    try:
        dump = evidence.read_dump()
    except OSError:
        raise InvalidBackup("Volcado ausente o ilegible") from None
    entries = _verify_source(dump, evidence, manifest, environment=environment)
    head = entries[-1].digest if entries else GENESIS
    if expected_journal_head is not None and head != expected_journal_head:
        raise InvalidBackup("La cabeza del diario no coincide con la custodia")
    source = io.BytesIO(dump)
    target.restore_dump(source)
    if hashlib.sha256(source.getvalue()).hexdigest() != manifest.dump_digest:
        raise InvalidBackup("El volcado cambió durante la restauración aislada")

    withdrawals = tuple(entry.response_digest for entry in entries if entry.state == "intent")
    for digest in withdrawals:
        target.replay_withdrawal(digest)
    if any(target.contains_response(digest) for digest in withdrawals):
        raise InvalidBackup("El destino restaurado conserva una respuesta retirada")
    # Re-read both from custody: neither may have changed while the target was restored.
    if verify_evidence(evidence, manifest, environment=environment) != entries:
        raise InvalidBackup("El diario cambió durante la restauración aislada")
    target.record_verified(manifest, head)
