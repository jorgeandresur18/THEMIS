"""Mandatory import sequence of ADR-0023 §5.3, and the simulation of §5.6.

Only ``decide`` (admission.admit_batch) counts, transitions or writes. The status and
capacity checks run under the same campaign lock, in the same transaction, and never count.
The CSV is not split when the status check rejects (DC4-06), and response values are not
interpreted when the capacity check rejects (DC4-09).
"""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from contextlib import AbstractContextManager
from dataclasses import dataclass
from typing import Protocol

from ..domain.withdrawal_codes import code_digest
from .manifest import BatchManifest, ManifestRejected, read_manifest, verify_file
from .parser import ParsedBatch, RowError, StructureRejected, parse_structure
from .report import ImportReport
from .validation import ContentVerdict, VersionSpec, usable, validate_content


@dataclass(frozen=True)
class Decision:
    result: str
    admitted_rows: int | None = None
    duplicate_rows: int | None = None
    coded_digests: frozenset[str] = frozenset()  # MNE-11: withdrawal digests registered


class BatchTransaction(Protocol):
    def status(self, manifest: BatchManifest) -> str: ...

    def capacity(self, manifest: BatchManifest, k02_digests: Sequence[bytes]) -> str: ...

    def decide(
        self,
        manifest: BatchManifest,
        rows: Sequence[Mapping[str, object]] | None,
        *,
        structure_ok: bool | None,
        content_ok: bool | None,
    ) -> Decision: ...


class BatchStorage(Protocol):
    def transaction(self, *, dry_run: bool) -> AbstractContextManager[BatchTransaction]: ...


class VersionResolver(Protocol):
    def resolve(self, code: str | None) -> VersionSpec | None: ...


class RetryRequired(RuntimeError):
    """The decision found the campaign in a state the call did not account for (NC-09)."""


class CodesMismatch(RuntimeError):
    """The database registered withdrawal codes the import cannot deliver (rolled back)."""


Parser = Callable[[bytes, BatchManifest, Sequence[str]], ParsedBatch]
Validator = Callable[[ParsedBatch, BatchManifest, VersionSpec], ContentVerdict]
Deliver = Callable[[tuple[tuple[int, str], ...]], None]


def _keys_only(digests: Sequence[bytes]) -> list[dict[str, object]]:
    return [{"k02_digest": digest.hex()} for digest in digests]


def import_batch(
    storage: BatchStorage,
    versions: VersionResolver,
    *,
    campaign: str,
    manifest_bytes: bytes,
    data: bytes,
    dry_run: bool = False,
    parse: Parser = parse_structure,
    validate: Validator = validate_content,
    deliver: Deliver = lambda codes: None,
) -> ImportReport:
    """``deliver`` receives the withdrawal codes of the admitted rows inside the transaction,
    before its commit (MNE-11); an exception there rolls the whole import back."""
    try:
        manifest = read_manifest(manifest_bytes, campaign=campaign)
        verify_file(manifest, data)  # N0
    except ManifestRejected:
        return ImportReport("manifest_rejected", dry_run=dry_run)
    try:
        return _run(storage, versions, manifest, data, dry_run, parse, validate, deliver)
    except RetryRequired:
        return ImportReport("retry_required", dry_run=dry_run)


def _run(
    storage: BatchStorage,
    versions: VersionResolver,
    manifest: BatchManifest,
    data: bytes,
    dry_run: bool,
    parse: Parser,
    validate: Validator,
    deliver: Deliver,
) -> ImportReport:
    with storage.transaction(dry_run=dry_run) as tx:

        def decide(
            rows: Sequence[Mapping[str, object]] | None,
            structure_ok: bool | None,
            content_ok: bool | None,
            errors: tuple[RowError, ...] = (),
            codes: tuple[tuple[int, str], ...] = (),
        ) -> ImportReport:
            decision = tx.decide(manifest, rows, structure_ok=structure_ok, content_ok=content_ok)
            if decision.result == "retry_required":
                raise RetryRequired()  # leaves the transaction rolled back
            registered = tuple(
                (position, code)
                for position, code in codes
                if code_digest(code).hex() in decision.coded_digests
            )
            if decision.result == "admitted" and len({code for _, code in registered}) != len(
                decision.coded_digests
            ):
                # Every registered code must be deliverable; otherwise roll back (nothing kept).
                raise CodesMismatch("Códigos de retiro registrados sin correspondencia")
            if registered and not dry_run:
                # Before the commit: if the codes cannot be delivered, nothing is admitted.
                deliver(registered)
            return ImportReport(
                decision.result,
                errors if decision.result == "invalid" else (),
                decision.admitted_rows,
                decision.duplicate_rows,
                withdrawal_codes=registered,
            )

        status = tx.status(manifest)  # N0, under the campaign lock
        if status != "proceed":
            if status == "already_admitted" or dry_run:
                return ImportReport(status, dry_run=dry_run)
            return decide(None, None, None)  # L2 to L6 or E-01/E-04: the CSV is not opened

        version = versions.resolve(manifest.instrument_version)
        try:
            if version is None or not usable(version):
                raise StructureRejected(RowError("E-01"))
            parsed = parse(data, manifest, tuple(version.items))  # N1
            digests = parsed.k02_digests()  # N2; a non-ASCII K02 has no digest (E-08)
        except StructureRejected as rejected:
            if dry_run:
                return ImportReport("invalid", (rejected.error,), dry_run=True)
            return decide(None, False, None, (rejected.error,))

        capacity = tx.capacity(manifest, digests)
        if capacity != "fits":
            if dry_run:
                return ImportReport(capacity, dry_run=True)
            if capacity == "capacity":
                return decide(_keys_only(digests), True, None)  # values are never read
            return decide(None, None, None)  # e.g. the deadline passed meanwhile (LIM-01)

        verdict = validate(parsed, manifest, version)  # N3
        if dry_run:
            return ImportReport(
                "admitted" if verdict.ok else "invalid", verdict.errors, dry_run=True
            )
        if verdict.ok:
            return decide(verdict.rows, True, True, codes=verdict.codes)
        return decide(_keys_only(digests), True, False, verdict.errors)
