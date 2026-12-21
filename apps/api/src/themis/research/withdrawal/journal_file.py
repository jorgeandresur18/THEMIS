"""The withdrawal journal as a file of the ``research-lifecycle-data`` volume (ADR-0021 §8.2).

Used by the local withdrawal command, the only writer, in a one-shot service that mounts that
volume and nothing of domain A. Every append runs under an exclusive lock, re-verifies the
whole chain first and is synchronised to disk before returning (the intent must be durable
before any deletion). A missing or broken journal fails closed.
"""

from __future__ import annotations

import io
import os
import sys
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Literal

from ..lifecycle.journal import GENESIS, InvalidJournal, JournalEntry, verify_journal

DEFAULT_PATH = Path("/var/lib/research-lifecycle/journal.jsonl")


@contextmanager
def _locked(fd: int) -> Iterator[None]:
    if sys.platform == "win32":  # unit tests on the host: one process, no lock needed
        yield
        return
    import fcntl

    fcntl.flock(fd, fcntl.LOCK_EX)
    try:
        yield
    finally:
        fcntl.flock(fd, fcntl.LOCK_UN)


def _read(fd: int) -> bytes:
    os.lseek(fd, 0, os.SEEK_SET)
    chunks = []
    while chunk := os.read(fd, 1 << 16):
        chunks.append(chunk)
    return b"".join(chunks)


class FileJournal:
    def __init__(self, path: Path, *, environment: str) -> None:
        if not environment:
            raise InvalidJournal("Falta la identidad del entorno")
        self._path, self._environment = path, environment

    def _open(self) -> int:
        try:
            # Never created here: the journal is initialised with its volume (HER-04).
            return os.open(self._path, os.O_RDWR | os.O_APPEND | getattr(os, "O_BINARY", 0))
        except OSError:
            raise InvalidJournal("Diario de retiro ausente o inaccesible") from None

    def _verified(self, raw: bytes) -> tuple[JournalEntry, ...]:
        return verify_journal(io.BytesIO(raw), environment=self._environment)

    def entries(self) -> tuple[JournalEntry, ...]:
        fd = self._open()
        try:
            with _locked(fd):
                return self._verified(_read(fd))
        finally:
            os.close(fd)

    def append(self, response_digest: str, state: Literal["intent", "applied"]) -> JournalEntry:
        fd = self._open()
        try:
            with _locked(fd):
                raw = _read(fd)
                entries = self._verified(raw)
                previous = entries[-1].digest if entries else GENESIS
                entry = JournalEntry(
                    len(entries) + 1,
                    previous,
                    self._environment,
                    "withdrawal",
                    response_digest,
                    state,
                )
                line = entry.encode() + b"\n"
                # The new chain must verify before it is written (duplicate intent, applied
                # without intent and malformed digests are refused here).
                self._verified(raw + line)
                if os.write(fd, line) != len(line):
                    raise InvalidJournal("Escritura incompleta del diario")
                os.fsync(fd)
                return entry
        except OSError:
            raise InvalidJournal("No se pudo escribir el diario de retiro") from None
        finally:
            os.close(fd)
