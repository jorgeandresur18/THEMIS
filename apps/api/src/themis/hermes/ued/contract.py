"""Closed column contracts (ADR-0028 D28-04, Proposed).

Every known column is either admitted or discarded. A discarded column is dropped right after
the CSV line is split, before any processing; its values never reach a record, a count or a log.
An unknown column rejects the whole delivery, because it means the source changed.
"""

from __future__ import annotations

import csv
import io
from collections.abc import Iterator
from dataclasses import dataclass

Row = dict[str, str]


class ContractViolation(Exception):
    """Whole-delivery rejection with a closed code; never carries a value."""

    CODES = frozenset({"too_large", "encoding", "empty", "header", "too_many_rows", "csv_syntax"})

    def __init__(self, code: str) -> None:
        if code not in self.CODES:
            raise ValueError("unknown contract violation code")
        super().__init__(code)
        self.code = code


@dataclass(frozen=True)
class Contract:
    source_code: str
    version: str
    admitted: tuple[str, ...]
    required: tuple[str, ...]
    discarded: tuple[str, ...]
    max_bytes: int = 20 * 1024 * 1024
    max_rows: int = 200_000

    def __post_init__(self) -> None:
        if not set(self.required) <= set(self.admitted) or set(self.admitted) & set(self.discarded):
            raise ValueError("inconsistent contract")


def read_rows(contract: Contract, content: bytes) -> Iterator[Row | None]:
    """Admitted columns of each data row, or ``None`` for a row with the wrong field count."""
    if len(content) > contract.max_bytes:
        raise ContractViolation("too_large")
    try:
        text = content.decode("utf-8")
    except UnicodeDecodeError:
        raise ContractViolation("encoding") from None
    text = text.removeprefix("﻿")
    if "\x00" in text:
        raise ContractViolation("encoding")
    reader = csv.reader(io.StringIO(text, newline=""), strict=True)
    try:
        header = next(reader)
    except StopIteration:
        raise ContractViolation("empty") from None
    except csv.Error:
        raise ContractViolation("csv_syntax") from None
    columns = [column.strip() for column in header]
    known = set(contract.admitted) | set(contract.discarded)
    if (
        len(set(columns)) != len(columns)
        or not set(columns) <= known
        or not set(contract.required) <= set(columns)
    ):
        raise ContractViolation("header")
    keep = [(index, column) for index, column in enumerate(columns) if column in contract.admitted]
    count = 0
    try:
        for fields in reader:
            if not fields:
                continue
            count += 1
            if count > contract.max_rows:
                raise ContractViolation("too_many_rows")
            if len(fields) != len(columns):
                yield None
                continue
            yield {column: fields[index] for index, column in keep}
    except csv.Error:
        raise ContractViolation("csv_syntax") from None
