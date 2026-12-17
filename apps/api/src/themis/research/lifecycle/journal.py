"""Formato y verificación del diario independiente de investigación."""

from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Iterable
from dataclasses import asdict, dataclass
from typing import Literal

GENESIS = "0" * 64
_DIGEST = re.compile(r"[0-9a-f]{64}")
_FIELDS = frozenset(
    {"sequence", "previous", "environment", "kind", "response_digest", "state"}
)


class InvalidJournal(ValueError):
    """El diario no se puede usar para autorizar la restauración."""


@dataclass(frozen=True)
class JournalEntry:
    sequence: int
    previous: str
    environment: str
    kind: Literal["withdrawal"]
    response_digest: str
    state: Literal["intent", "applied"]

    def encode(self) -> bytes:
        """Serialización canónica: una entrada por línea, sin marcas de tiempo."""
        return json.dumps(asdict(self), sort_keys=True, separators=(",", ":")).encode()

    @property
    def digest(self) -> str:
        return hashlib.sha256(self.encode()).hexdigest()


def _parse(line: bytes) -> JournalEntry:
    try:
        data = json.loads(line)
    except (UnicodeError, ValueError, RecursionError):
        raise InvalidJournal("Entrada ilegible") from None

    if not isinstance(data, dict) or data.keys() != _FIELDS:
        raise InvalidJournal("Campos de entrada no admitidos")
    sequence = data["sequence"]
    previous = data["previous"]
    environment = data["environment"]
    kind = data["kind"]
    response_digest = data["response_digest"]
    state = data["state"]
    if (
        type(sequence) is not int
        or not isinstance(previous, str)
        or not isinstance(environment, str)
        or kind != "withdrawal"
        or not isinstance(response_digest, str)
        or not _DIGEST.fullmatch(response_digest)
        or state not in ("intent", "applied")
    ):
        raise InvalidJournal("Formato de entrada no admitido")

    entry = JournalEntry(sequence, previous, environment, kind, response_digest, state)
    if line != entry.encode() + b"\n":
        raise InvalidJournal("Entrada no canónica o incompleta")
    return entry


def verify_journal(
    lines: Iterable[bytes], *, environment: str
) -> tuple[JournalEntry, ...]:
    """Comprueba todas las entradas bajo el supuesto de restauración aislada."""
    if not environment:
        raise InvalidJournal("Falta la identidad del entorno")

    entries: list[JournalEntry] = []
    pending: set[str] = set()
    applied: set[str] = set()
    previous = GENESIS
    for sequence, line in enumerate(lines, start=1):
        entry = _parse(line)
        if (
            entry.sequence != sequence
            or entry.previous != previous
            or entry.environment != environment
        ):
            raise InvalidJournal("Cadena o entorno incompatibles")
        response = entry.response_digest
        if entry.state == "intent":
            if response in pending or response in applied:
                raise InvalidJournal("Intención duplicada")
            pending.add(response)
        else:
            if response not in pending:
                raise InvalidJournal("Aplicación sin intención pendiente")
            pending.remove(response)
            applied.add(response)
        entries.append(entry)
        previous = entry.digest
    return tuple(entries)
