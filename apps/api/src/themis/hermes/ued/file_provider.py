"""P1 provider: a synthetic file obtained legitimately by the operator (design §13.1)."""

from __future__ import annotations

import os
import stat
from collections.abc import Callable, Iterator
from hashlib import sha256
from pathlib import Path

from themis.hermes.ued.canonical import CanonicalError, CanonicalRecord, Reason, Rejection
from themis.hermes.ued.contract import ContractViolation, Row, read_rows
from themis.hermes.ued.provider import (
    PUBLISHED_VERSION,
    AcquireRequest,
    Delivery,
    Descriptor,
    FileRequest,
    Mapped,
    ProviderError,
)

Mapper = Callable[[Row], CanonicalRecord | Rejection]


class FileProvider:
    """Reads one local file; maps each admitted row through a source-specific mapper."""

    def __init__(self, descriptor: Descriptor, mapper: Mapper) -> None:
        self._descriptor = descriptor
        self._mapper = mapper

    def describe(self) -> Descriptor:
        return self._descriptor

    def acquire(self, request: AcquireRequest) -> Delivery:
        if not isinstance(request, FileRequest):
            raise ProviderError("request_kind")
        if not PUBLISHED_VERSION.fullmatch(request.published_version):
            raise ProviderError("published_version")
        content = self._read(request.path)
        return Delivery(
            source_code=self._descriptor.source_code,
            content=content,
            sha256=sha256(content).hexdigest(),
            published_version=request.published_version,
            obtained_on=request.obtained_on,
            # The local path may contain personal folder names: it is never recorded.
            origin="operator_file",
        )

    def _read(self, path: Path) -> bytes:
        """Regular files only, read up to the contract limit plus one byte (O-4).

        A FIFO or a device reports size 0 and could be read without bound: it is refused before
        opening, and the open handle is checked again. Errors carry no path.
        """
        limit = self._descriptor.contract.max_bytes
        content: bytes | None = None
        failure = "unreadable"
        try:
            if stat.S_ISREG(path.stat().st_mode):
                with path.open("rb") as handle:
                    if stat.S_ISREG(os.fstat(handle.fileno()).st_mode):
                        content = handle.read(limit + 1)
                    else:
                        failure = "not_regular_file"
            else:
                failure = "not_regular_file"
        except OSError:
            content = None
        if content is None:
            raise ProviderError(failure)
        if len(content) > limit:
            raise ContractViolation("too_large")
        return content

    def map(self, delivery: Delivery) -> Iterator[Mapped]:
        for row in read_rows(self._descriptor.contract, delivery.content):
            if row is None:
                yield Rejection(Reason.MALFORMED_ROW)
                continue
            try:
                yield self._mapper(row)
            except CanonicalError as error:
                yield Rejection(error.reason)
