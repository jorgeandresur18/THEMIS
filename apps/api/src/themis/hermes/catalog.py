import csv
import io
import unicodedata
from collections import Counter
from dataclasses import dataclass
from datetime import date
from hashlib import sha256

from sqlalchemy import Connection

from themis.dike.directory import catalog_rows

SOURCE_CODE = "SYN-DIRECTORY"
SOURCE_NAME = "Catálogo local de sociedades sintéticas"
MAX_BYTES = 20 * 1024 * 1024
MAX_ROWS = 1000
FIELDS = (
    "tax_id_kind",
    "tax_id",
    "legal_name",
    "taxpayer_type",
    "tax_status",
    "sector_code",
    "province",
    "source_updated_at",
)


@dataclass(frozen=True)
class RowError:
    row_number: int
    field: str
    error_code: str


@dataclass(frozen=True)
class Validation:
    total: int
    accepted: list[int]
    errors: list[RowError]
    structurally_valid: bool = True


def manifest(db: Connection, reference: date) -> dict[str, tuple[int, tuple[str, ...]]]:
    return {
        row["tax_id"]: (
            row["catalog_number"],
            (
                "synthetic",
                row["tax_id"],
                row["legal_name"],
                "company",
                row["tax_status"] or "",
                row["sector_code"],
                row["province"],
                reference.isoformat(),
            ),
        )
        for row in catalog_rows(db)
    }


def manifest_digest(entries: dict[str, tuple[int, tuple[str, ...]]]) -> str:
    buffer = io.StringIO(newline="")
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(FIELDS)
    writer.writerows(entries[key][1] for key in sorted(entries))
    return sha256(buffer.getvalue().encode("utf-8")).hexdigest()


def normalize(row: list[str]) -> list[str]:
    values = [unicodedata.normalize("NFC", value.strip()) for value in row]
    for index in (0, 3, 4, 5):
        values[index] = values[index].lower()
    values[1] = values[1].upper()
    return values


def validate(data: bytes, expected: dict[str, tuple[int, tuple[str, ...]]]) -> Validation:
    def invalid(code: str) -> Validation:
        return Validation(0, [], [RowError(0, "file", code)], False)

    try:
        raw = data.decode("utf-8-sig", errors="strict")
    except UnicodeDecodeError:
        return invalid("invalid_encoding")
    if "\x00" in raw:
        return invalid("invalid_csv")
    try:
        reader = csv.reader(io.StringIO(raw, newline=""), strict=True)
        if tuple(next(reader, [])) != FIELDS:
            return invalid("invalid_header")
        rows: list[list[str]] = []
        for row in reader:
            if len(rows) == MAX_ROWS:
                return invalid("too_many_rows")
            if len(row) > len(FIELDS):
                return invalid("row_shape")
            rows.append(normalize(row) if len(row) == len(FIELDS) else row)
    except csv.Error:
        return invalid("invalid_csv")

    counts = Counter(
        unicodedata.normalize("NFC", row[1].strip()).upper() for row in rows if len(row) > 1
    )
    accepted: list[int] = []
    errors: list[RowError] = []
    for number, row in enumerate(rows, start=2):
        if len(row) != len(FIELDS):
            errors.append(RowError(number, "file", "row_shape"))
        elif counts[row[1]] > 1:
            errors.append(RowError(number, "tax_id", "duplicate_identifier"))
        elif row[1] not in expected:
            errors.append(RowError(number, "tax_id", "unknown_identifier"))
        else:
            catalog_number, canonical = expected[row[1]]
            differing = [
                RowError(number, name, "manifest_mismatch")
                for name, value, original in zip(FIELDS, row, canonical, strict=True)
                if value != original
            ]
            if differing:
                errors.extend(differing)
            else:
                accepted.append(catalog_number)
    if not accepted and not errors:
        errors.append(RowError(0, "file", "no_valid_rows"))
    return Validation(len(rows), accepted, errors)
