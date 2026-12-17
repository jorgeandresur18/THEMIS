"""Preverificación del volcado lógico y del diario antes de restaurar en aislamiento."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from pathlib import Path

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
    if not environment or manifest.environment != environment:
        raise InvalidBackup("Entorno de respaldo incompatible")
    try:
        with dump.open("rb") as source:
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
