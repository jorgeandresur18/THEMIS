"""Simulated P2 and P3 providers against local loopback services only (HER-09; design §13.3).

The only module of the package allowed to use the network, and only through ``http.client`` to
``127.0.0.1``: the host is fixed in code, never taken from the descriptor, and the descriptor's
origin must match :data:`SIMULATED_ORIGIN`. Redirects are refused, sizes are bounded before and
after decompression, and every failure is a closed :class:`ProviderError` code without values.
P3 only sends canonical synthetic identifiers already in the directory, in operator-started
batches with a minimum interval; it never sends search text. Both reuse the common contract
mapping, so the same content gives the same canonical records as P1 (AC28-29).
"""

from __future__ import annotations

import csv
import http.client
import io
import json
import time
import zlib
from collections.abc import Callable, Iterable
from datetime import date
from hashlib import sha256

from themis.hermes.ued.canonical import SYNTHETIC_ID
from themis.hermes.ued.contract import ContractViolation
from themis.hermes.ued.file_provider import FileProvider, Mapper
from themis.hermes.ued.provider import (
    PUBLISHED_VERSION,
    SIMULATED_ORIGIN,
    AcquireRequest,
    Delivery,
    Descriptor,
    DistributionRequest,
    Mode,
    ProviderError,
    ServiceBatchRequest,
)

LOOPBACK = "127.0.0.1"
CSV_TYPES = frozenset({"text/csv"})
GZIP_TYPES = frozenset({"application/gzip"})
MAX_IDENTIFIERS = 1_000_000


def _target(descriptor: Descriptor, expected: Mode) -> tuple[int, str]:
    match = SIMULATED_ORIGIN.fullmatch(descriptor.origin or "")
    if descriptor.mode is not expected or match is None:
        raise ProviderError("origin")
    return int(match.group(1)), match.group(2) or "/"


class _Loopback:
    """One request to the local simulator; bounded body, no redirects, closed error codes."""

    def __init__(self, port: int, timeout: float) -> None:
        self.port = port
        self.timeout = timeout

    def call(
        self, method: str, path: str, limit: int, body: bytes | None = None
    ) -> tuple[int, str, bytes]:
        failure: str | None = None
        status, kind, content = 0, "", b""
        connection = http.client.HTTPConnection(LOOPBACK, self.port, timeout=self.timeout)
        try:
            headers = {"Content-Type": "application/json"} if body is not None else {}
            connection.request(method, path, body=body, headers=headers)
            response = connection.getresponse()
            status = response.status
            kind = (response.getheader("Content-Type") or "").split(";")[0].strip().lower()
            declared = response.getheader("Content-Length")
            if declared is not None and (not declared.isdigit() or int(declared) > limit):
                failure = "too_large"
            else:
                content = response.read(limit + 1)
                if len(content) > limit:
                    failure = "too_large"
                elif declared is not None and len(content) != int(declared):
                    failure = "incomplete"  # connection closed before the declared length
        except TimeoutError:
            failure = "timeout"
        except (http.client.HTTPException, OSError):
            failure = "incomplete"
        finally:
            connection.close()
        if failure is not None:
            raise ProviderError(failure)
        if 300 <= status < 400:
            raise ProviderError("redirect")
        return status, kind, content


def _version(published_version: str) -> None:
    if not PUBLISHED_VERSION.fullmatch(published_version):
        raise ProviderError("published_version")


class DistributionProvider(FileProvider):
    """P2: whole distribution from the declared loopback address, with its published hash."""

    def __init__(
        self,
        descriptor: Descriptor,
        mapper: Mapper,
        *,
        timeout: float = 5.0,
        expansion_limit: int | None = None,
    ) -> None:
        super().__init__(descriptor, mapper)
        self.timeout = timeout
        self.expansion_limit = expansion_limit or descriptor.contract.max_bytes

    def acquire(self, request: AcquireRequest) -> Delivery:
        if not isinstance(request, DistributionRequest):
            raise ProviderError("request_kind")
        _version(request.published_version)
        descriptor = self.describe()
        port, path = _target(descriptor, Mode.DISTRIBUTION)
        client = _Loopback(port, self.timeout)
        limit = descriptor.contract.max_bytes
        status, kind, raw = client.call("GET", path, limit)
        if status != 200:
            raise ProviderError("status")
        if kind in GZIP_TYPES:
            content = self._expand(raw)
        elif kind in CSV_TYPES:
            content = raw
        else:
            raise ProviderError("content_type")
        published, _, digest = client.call("GET", f"{path}.sha256", 256)
        if published == 200:
            if digest.decode("ascii", "replace").split()[:1] != [sha256(raw).hexdigest()]:
                raise ProviderError("published_hash")
        elif published != 404:
            raise ProviderError("status")
        return _delivery(descriptor, content, request.published_version, request.obtained_on)

    def _expand(self, raw: bytes) -> bytes:
        failure: str | None = None
        expanded = b""
        try:
            inflater = zlib.decompressobj(16 + zlib.MAX_WBITS)
            expanded = inflater.decompress(raw, self.expansion_limit + 1)
            if len(expanded) > self.expansion_limit or inflater.unconsumed_tail:
                failure = "expansion_limit"
            elif not inflater.eof:
                failure = "incomplete"
        except zlib.error:
            failure = "compression"
        if failure is not None:
            raise ProviderError(failure)
        return expanded


class ServiceProvider(FileProvider):
    """P3: batches of directory identifiers, with a size and frequency limit."""

    def __init__(
        self,
        descriptor: Descriptor,
        mapper: Mapper,
        *,
        id_column: str,
        batch_size: int = 100,
        min_interval: float = 1.0,
        timeout: float = 5.0,
        clock: Callable[[], float] = time.monotonic,
        sleep: Callable[[float], None] = time.sleep,
    ) -> None:
        super().__init__(descriptor, mapper)
        if (
            not 1 <= batch_size <= 1000
            or min_interval < 0
            or id_column not in (descriptor.contract.admitted)
        ):
            raise ValueError("invalid service provider")
        self.id_column = id_column
        self.batch_size = batch_size
        self.min_interval = min_interval
        self.timeout = timeout
        self.clock = clock
        self.sleep = sleep
        self.batches_sent = 0

    def acquire(self, request: AcquireRequest) -> Delivery:
        if not isinstance(request, ServiceBatchRequest):
            raise ProviderError("request_kind")
        _version(request.published_version)
        identifiers = request.identifiers
        # Only canonical identifiers of the directory: free text never reaches the service.
        if (
            not identifiers
            or len(identifiers) > MAX_IDENTIFIERS
            or len(set(identifiers)) != len(identifiers)
            or not all(SYNTHETIC_ID.fullmatch(item) for item in identifiers)
        ):
            raise ProviderError("identifiers")
        descriptor = self.describe()
        port, path = _target(descriptor, Mode.SERVICE)
        client = _Loopback(port, self.timeout)
        limit = descriptor.contract.max_bytes
        header: bytes | None = None
        lines: list[bytes] = []
        size = 0
        last: float | None = None
        for start in range(0, len(identifiers), self.batch_size):
            batch = identifiers[start : start + self.batch_size]
            if last is not None:
                wait = self.min_interval - (self.clock() - last)
                if wait > 0:
                    self.sleep(wait)
            last = self.clock()
            body = json.dumps({"ids": list(batch)}).encode()
            status, kind, content = client.call("POST", path, limit, body)
            self.batches_sent += 1
            if status != 200:
                raise ProviderError("status")
            if kind not in CSV_TYPES:
                raise ProviderError("content_type")
            first, _, rest = content.partition(b"\n")
            if header is None:
                header = first
            elif first != header:
                raise ProviderError("inconsistent_batches")
            batch_lines = [line for line in rest.split(b"\n") if line]
            if not self._only_requested(first, batch_lines, set(batch)):
                raise ProviderError("unrequested_row")
            size += len(content)
            if size > limit:
                raise ContractViolation("too_large")
            lines.extend(batch_lines)
        assert header is not None
        content = b"\n".join([header, *lines]) + b"\n"
        return _delivery(descriptor, content, request.published_version, request.obtained_on)

    def _only_requested(self, header: bytes, lines: Iterable[bytes], batch: set[str]) -> bool:
        """Every returned row belongs to the batch: the service cannot add organisations."""
        text = b"\n".join([header, *lines]).decode("utf-8", "replace")
        try:
            rows = list(csv.reader(io.StringIO(text, newline="")))
        except csv.Error:
            return False
        columns = [column.strip() for column in rows[0]]
        if self.id_column not in columns:
            return False
        position = columns.index(self.id_column)
        return all(
            len(fields) > position and fields[position].strip() in batch for fields in rows[1:]
        )


def _delivery(descriptor: Descriptor, content: bytes, version: str, obtained_on: date) -> Delivery:
    return Delivery(
        source_code=descriptor.source_code,
        content=content,
        sha256=sha256(content).hexdigest(),
        published_version=version,
        obtained_on=obtained_on,
        origin=descriptor.origin or "",
    )
