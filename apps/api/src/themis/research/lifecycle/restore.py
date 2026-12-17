"""Preverificación del volcado lógico y del diario antes de restaurar en aislamiento."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from pathlib import Path
from typing import BinaryIO, Protocol

from .journal import GENESIS, InvalidJournal, JournalEntry, verify_journal


@dataclass(frozen=True)
class BackupManifest:
    environment: str
    dump_digest: str
    journal_sequence: int
    journal_digest: str


class InvalidBackup(ValueError):
    """El respaldo no reúne las condiciones para comenzar la restauración."""


def verify_restore_inputs(
    dump: Path, journal: Path, manifest: BackupManifest, *, environment: str
) -> tuple[JournalEntry, ...]:
    """Devuelve el diario completo verificado; no efectúa ni habilita la reapertura."""
    try:
        with dump.open("rb") as source:
            return _verify_source(source, journal, manifest, environment=environment)
    except OSError:
        raise InvalidBackup("Volcado ausente o ilegible") from None


def _verify_source(
    source: BinaryIO, journal: Path, manifest: BackupManifest, *, environment: str
) -> tuple[JournalEntry, ...]:
    if not environment or manifest.environment != environment:
        raise InvalidBackup("Entorno de respaldo incompatible")
    try:
        dump_digest = hashlib.file_digest(source, "sha256").hexdigest()
        if dump_digest != manifest.dump_digest:
            raise InvalidBackup("Huella del volcado incompatible")
        with journal.open("rb") as source:
            entries = verify_journal(source, environment=environment)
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
    try:
        with dump.open("rb") as source:
            entries = _verify_source(source, journal, manifest, environment=environment)
            head = entries[-1].digest if entries else GENESIS
            if expected_journal_head is not None and head != expected_journal_head:
                raise InvalidBackup("La cabeza del diario no coincide con la custodia")
            source.seek(0)
            target.restore_dump(source)
            source.seek(0)
            if hashlib.file_digest(source, "sha256").hexdigest() != manifest.dump_digest:
                raise InvalidBackup("El volcado cambió durante la restauración aislada")
    except OSError:
        raise InvalidBackup("Volcado ausente o ilegible") from None

    withdrawals = tuple(entry.response_digest for entry in entries if entry.state == "intent")
    for digest in withdrawals:
        target.replay_withdrawal(digest)
    if any(target.contains_response(digest) for digest in withdrawals):
        raise InvalidBackup("El destino restaurado conserva una respuesta retirada")
    if verify_restore_inputs(dump, journal, manifest, environment=environment) != entries:
        raise InvalidBackup("El diario cambió durante la restauración aislada")
    target.record_verified(manifest, head)
