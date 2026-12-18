"""N1 (structure) and N2 (technical key) of a channel C batch (S0 v0.4 §3.2, §5.3).

N1 decodes and splits the CSV and checks its header and shape without interpreting any cell.
N2 reads only the K02 column. Response values are read only by ``validation`` (N3).
"""

from __future__ import annotations

import csv
import hashlib
import io
from collections.abc import Iterator, Sequence
from dataclasses import dataclass, field

from .manifest import MAX_ROWS, UTF8_BOM, BatchManifest

TECHNICAL_COLUMNS: tuple[str, ...] = ("K02", "M01a", "M01b", "consent_affirmed")


@dataclass(frozen=True)
class RowError:
    """Where and which rule; never the received value or a non-admitted column name."""

    rule: str
    position: int | None = None  # 1-based data row
    column: int | None = None  # 1-based column ordinal


class StructureRejected(ValueError):
    """L7 at N1 (E-02, E-03, E-09) or an unusable version (E-01)."""

    def __init__(self, error: RowError) -> None:
        super().__init__("Estructura del lote no admitida")
        self.error = error


def expected_columns(variables: Sequence[str]) -> tuple[str, ...]:
    return (*TECHNICAL_COLUMNS, *variables)


def k02_digest(key: str) -> bytes:
    """SHA-256 of the ASCII bytes of K02: the same function as storage/submissions.py (T-04).

    One function for both channels keeps cross-channel deduplication exact (PL-CH1). A key
    that is not ASCII has no digest; the caller treats it as E-08.
    """
    return hashlib.sha256(key.encode("ascii")).digest()


@dataclass(frozen=True)
class ParsedBatch:
    header: tuple[str, ...]
    _rows: tuple[tuple[str, ...], ...] = field(repr=False)

    def __len__(self) -> int:
        return len(self._rows)

    def k02_values(self) -> tuple[str, ...]:
        """N2: only the technical key column."""
        index = self.header.index("K02")
        return tuple(row[index] for row in self._rows)

    def k02_digests(self) -> tuple[bytes, ...]:
        """N2 digests. A non-ASCII K02 is E-08 found at N2, decided as a structural L7 refusal."""
        column = self.header.index("K02") + 1
        digests = []
        for position, value in enumerate(self.k02_values(), start=1):
            try:
                digests.append(k02_digest(value))
            except UnicodeEncodeError:
                raise StructureRejected(RowError("E-08", position, column)) from None
        return tuple(digests)

    def records(self) -> Iterator[tuple[int, dict[str, str]]]:
        """N3 access: every column of every row, with its 1-based position."""
        for position, row in enumerate(self._rows, start=1):
            yield position, dict(zip(self.header, row, strict=True))


def _first_difference(found: Sequence[str], expected: Sequence[str]) -> int:
    for ordinal, (a, b) in enumerate(zip(found, expected, strict=False), start=1):
        if a != b:
            return ordinal
    return min(len(found), len(expected)) + 1


def parse_structure(data: bytes, manifest: BatchManifest, variables: Sequence[str]) -> ParsedBatch:
    if data.startswith(UTF8_BOM):
        raise StructureRejected(RowError("E-03"))
    try:
        text = data.decode("utf-8")
        rows = list(csv.reader(io.StringIO(text, newline=""), strict=True))
    except (UnicodeDecodeError, csv.Error):
        raise StructureRejected(RowError("E-03")) from None
    if not rows:
        raise StructureRejected(RowError("E-03"))
    header, body = tuple(rows[0]), rows[1:]
    expected = expected_columns(variables)
    if header != expected:
        raise StructureRejected(RowError("E-02", column=_first_difference(header, expected)))
    if header != manifest.columns:
        raise StructureRejected(
            RowError("E-02", column=_first_difference(header, manifest.columns))
        )
    if len(body) != manifest.rows:
        raise StructureRejected(RowError("E-03"))
    if len(body) > MAX_ROWS:
        raise StructureRejected(RowError("E-09"))
    for position, row in enumerate(body, start=1):
        if len(row) != len(header):
            raise StructureRejected(RowError("E-03", position=position))
    return ParsedBatch(header, tuple(tuple(row) for row in body))
