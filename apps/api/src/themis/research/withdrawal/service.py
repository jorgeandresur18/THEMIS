"""Processing of requested withdrawals: journal first, database second (ADR-0021 §8.3).

1. Reconcile: every intent of the journal without its ``applied`` entry is applied again
   (idempotent in the database) and then marked applied.
2. For every withdrawal requested in the database: record the intent and synchronise it,
   delete in one database transaction (response, code, CNT-10, sequence), mark it applied.

A step that fails leaves a pending intent that the next run reconciles; while a withdrawal is
requested and not applied, its campaign cannot be frozen. Nothing here sees K01: the journal
and the database exchange only sha256(K01).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal, Protocol

from ..lifecycle.journal import InvalidJournal, JournalEntry

ApplyResult = Literal["applied", "already_applied", "absent"]


class WithdrawalDatabase(Protocol):
    def pending(self) -> tuple[str, ...]: ...

    def apply(self, response_digest: str, sequence: int) -> ApplyResult: ...


class Journal(Protocol):
    def entries(self) -> tuple[JournalEntry, ...]: ...

    def append(self, response_digest: str, state: Literal["intent", "applied"]) -> JournalEntry: ...


@dataclass(frozen=True)
class ProcessReport:
    reconciled: int
    applied: int
    absent: int


def open_intents(entries: tuple[JournalEntry, ...]) -> tuple[JournalEntry, ...]:
    done = {e.response_digest for e in entries if e.state == "applied"}
    return tuple(e for e in entries if e.state == "intent" and e.response_digest not in done)


def process(database: WithdrawalDatabase, journal: Journal) -> ProcessReport:
    reconciled = applied = absent = 0

    def run(digest: str, sequence: int) -> None:
        nonlocal applied, absent
        result = database.apply(digest, sequence)
        if result == "absent":
            absent += 1
        elif result == "applied":
            applied += 1
        journal.append(digest, "applied")

    entries = journal.entries()
    for entry in open_intents(entries):
        run(entry.response_digest, entry.sequence)
        reconciled += 1
    journaled = {e.response_digest for e in journal.entries()}
    for digest in database.pending():
        if digest in journaled:
            # A requested withdrawal whose response the journal already removed once: the
            # database and the journal disagree (e.g. an unverified restore). Fail closed.
            raise InvalidJournal("Retiro pendiente ya registrado en el diario")
        intent = journal.append(digest, "intent")
        run(digest, intent.sequence)
    return ProcessReport(reconciled, applied, absent)
