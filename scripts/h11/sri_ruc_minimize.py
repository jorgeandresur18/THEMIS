"""HER-11 minimiser of the SRI RUC catastro, outside THEMIS (ADR-0028 D28-04; ADR-0029 D29-04).

Two local commands, standard library only, no network:

    python -I -B scripts/h11/sri_ruc_minimize.py profile --act ID --input FILE
        [--encoding utf-8|cp1252]
    python -I -B scripts/h11/sri_ruc_minimize.py minimize --act ID --input FILE [FILE ...]
        --output FILE --vocabulary CONFIG

``profile`` is the aggregated format check: it reports the delimiter that makes the header match
the official dictionary (DD-08-2022-V01), whether the encoding decodes, row and malformed-row
counts, the values of the type and status columns only when they look like category labels and
appear at least ``MIN_COUNT`` times, character-class masks of the CIIU code and length
histograms. It never prints a name, an identifier, a row or a path.

``minimize`` keeps the six columns of ``SRI-RUC-CONTRACT-2`` and writes one delivery from one or
more provincial files. The type column is read before any
other: a natural-person value drops the row, an organisation value keeps it and **any other
value aborts the whole run** without output. The values come from a configuration file that
must be ``enabled``; the one in the repository is a disabled antecedent. The nature of a
taxpayer is never deduced from its RUC. The output is written to a temporary file and renamed
only on success.

Input and output must be outside the repository and outside synchronised folders. The input may
be the published ZIP (one CSV member, read without extracting it) or the CSV itself.
Exit status: 0 done, 2 rejected, 3 refused (closed code on standard error, never a value).
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import os
import re
import sys
import zipfile
from collections import Counter
from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from hashlib import sha256
from pathlib import Path
from typing import IO, Any

# DD-08-2022-V01, in dictionary order; must equal themis.hermes.ued.sri_ruc.RAW_COLUMNS.
RAW_COLUMNS: tuple[str, ...] = (
    "NUMERO_RUC",
    "RAZON_SOCIAL",
    "PROVINCIA_JURISDICCION",
    "ESTADO_CONTRIBUYENTE",
    "CLASE_CONTRIBUYENTE",
    "FECHA_INICIO_ACTIVIDADES",
    "FECHA_ACTUALIZACION",
    "FECHA_SUSPENSION_DEFINITIVA",
    "FECHA_REINICIO_ACTIVIDADES",
    "OBLIGADO",
    "TIPO_CONTRIBUYENTE",
    "NUMERO_ESTABLECIMIENTO",
    "NOMBRE_FANTASIA_COMERCIAL",
    "ESTADO_ESTABLECIMIENTO",
    "DESCRIPCION_PROVINCIA_EST",
    "DESCRIPCION_CANTON_EST",
    "DESCRIPCION_PARROQUIA_EST",
    "CODIGO_CIIU",
    "ACTIVIDAD_ECONOMICA",
    "AGENTE_RETENCION",
    "ESPECIAL",
)
# Must equal themis.hermes.ued.sri_ruc.KEPT_COLUMNS (the delivery contract).
KEPT_COLUMNS: tuple[str, ...] = (
    "NUMERO_RUC",
    "RAZON_SOCIAL",
    "TIPO_CONTRIBUYENTE",
    "ESTADO_CONTRIBUYENTE",
    "CODIGO_CIIU",
    "NOMBRE_FANTASIA_COMERCIAL",
)
TYPE = "TIPO_CONTRIBUYENTE"
CATEGORY_COLUMNS = (
    "TIPO_CONTRIBUYENTE",
    "ESTADO_CONTRIBUYENTE",
    "CLASE_CONTRIBUYENTE",
    "ESTADO_ESTABLECIMIENTO",
)
DELIMITERS = {"comma": ",", "pipe": "|", "semicolon": ";", "tab": "\t"}
ENCODINGS = ("utf-8", "cp1252")
VOCABULARY_FORMAT = "H11-SRI-RUC-VOCABULARY v1"
ACT = re.compile(r"[A-Z0-9][A-Z0-9.-]{1,31}")
# A value is shown only if it looks like a category label and is frequent enough.
LABEL = re.compile(r"[A-ZÁÉÍÓÚÑ0-9][A-ZÁÉÍÓÚÑ0-9 ]{0,29}")
# A CIIU mask keeps only character classes: «A» letter, «9» digit, «.» and «-».
MASK = re.compile(r"[A9.-]{1,16}")
MIN_COUNT = 10
MAX_VALUES = 25
MAX_MASKS = 10
MAX_MEMBER_BYTES = 2 * 1024**3
MAX_RATIO = 200
REPOSITORY = Path(__file__).resolve().parents[2]
SYNCED_MARKERS = ("onedrive", "google drive", "googledrive", "mi unidad", "my drive", "dropbox")
SYNCED_VARIABLES = ("OneDrive", "OneDriveConsumer", "OneDriveCommercial")


class Refused(Exception):
    """Closed code; never a value or a path."""

    def __init__(self, code: str, status: int = 2) -> None:
        super().__init__(code)
        self.code = code
        self.status = status


def _guard(path: Path) -> Path:
    """Custody: outside the repository and outside known synchronised folders."""
    resolved = path.resolve()
    if resolved.is_relative_to(REPOSITORY):
        raise Refused("inside_repository", 3)
    lowered = str(resolved).lower()
    synced = [os.environ.get(name) for name in SYNCED_VARIABLES]
    if any(marker in lowered for marker in SYNCED_MARKERS) or any(
        root and resolved.is_relative_to(Path(root).resolve()) for root in synced
    ):
        raise Refused("synchronised_folder", 3)
    return resolved


def _digest(path: Path) -> tuple[str, int]:
    digest = sha256()
    size = 0
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
            size += len(block)
    return digest.hexdigest(), size


@contextmanager
def _open_binary(path: Path) -> Iterator[IO[bytes]]:
    """The CSV, or the only CSV member of the published ZIP, without extracting it."""
    if not path.is_file():
        raise Refused("unreadable")
    if zipfile.is_zipfile(path):
        with zipfile.ZipFile(path) as archive:
            members = [item for item in archive.infolist() if not item.is_dir()]
            if len(members) != 1 or not members[0].filename.lower().endswith(".csv"):
                raise Refused("zip_members")
            member = members[0]
            if member.file_size > MAX_MEMBER_BYTES or (
                member.compress_size and member.file_size / member.compress_size > MAX_RATIO
            ):
                raise Refused("zip_size")
            with archive.open(member) as handle:
                yield handle
    else:
        with path.open("rb") as handle:
            yield handle


# 025-H: the file published by the SRI on 2026-08-07 (Los Ríos) names column 3
# CODIGO_JURISDICCION instead of PROVINCIA_JURISDICCION. It is a discarded column; the other 20
# keep their names and positions. Only these two exact headers are accepted.
HEADERS: dict[str, tuple[str, ...]] = {
    "DD-08-2022-V01": RAW_COLUMNS,
    "SRI-2026-08": (*RAW_COLUMNS[:2], "CODIGO_JURISDICCION", *RAW_COLUMNS[3:]),
}
HEADERS_SEEN: list[str] = []  # headers recognised in this run, reported in the summary


def _header(line: str) -> tuple[str, str]:
    """Delimiter and known header whose split gives exactly its columns (column names only)."""
    text = line.removeprefix("﻿").rstrip("\r\n")
    for name, delimiter in DELIMITERS.items():
        columns = tuple(column.strip().strip('"').strip() for column in text.split(delimiter))
        for header, expected in HEADERS.items():
            if columns == expected:
                return name, header
    raise Refused("header")


@contextmanager
def _rows(path: Path, encoding: str) -> Iterator[tuple[str, Iterator[list[str]]]]:
    with _open_binary(path) as raw:
        text = io.TextIOWrapper(raw, encoding=encoding, errors="strict", newline="")
        try:
            first = text.readline()
        except UnicodeDecodeError:
            raise Refused("encoding") from None
        delimiter, header = _header(first)
        HEADERS_SEEN.append(header)
        reader = csv.reader(text, delimiter=DELIMITERS[delimiter], strict=True)

        def iterate() -> Iterator[list[str]]:
            try:
                for fields in reader:
                    if fields:
                        yield fields
            except UnicodeDecodeError:
                raise Refused("encoding") from None
            except csv.Error:
                raise Refused("csv_syntax") from None

        yield delimiter, iterate()


def _mask(value: str) -> str:
    return re.sub(r"[0-9]", "9", re.sub(r"[A-Za-z]", "A", value))[:16]


def _shown(counter: Counter[str], limit: int, pattern: re.Pattern[str] = LABEL) -> dict[str, Any]:
    """Frequent values that match ``pattern``; everything else only as hidden totals."""
    shown = {
        value: count
        for value, count in counter.most_common()
        if count >= MIN_COUNT and pattern.fullmatch(value)
    }
    listed = dict(list(shown.items())[:limit])
    hidden = {value: count for value, count in counter.items() if value not in listed}
    return {
        "values": listed,
        "hidden_distinct": len(hidden),
        "hidden_rows": sum(hidden.values()),
    }


def profile(path: Path, encoding: str) -> dict[str, Any]:
    source = _guard(path)
    digest, size = _digest(source)
    index = {column: position for position, column in enumerate(RAW_COLUMNS)}
    categories: dict[str, Counter[str]] = {column: Counter() for column in CATEGORY_COLUMNS}
    masks: Counter[str] = Counter()
    id_lengths: Counter[int] = Counter()
    id_digits_only = 0
    long_names = 0
    max_name = 0
    rows = malformed = 0
    with _rows(source, encoding) as (delimiter, iterator):
        for fields in iterator:
            rows += 1
            if len(fields) != len(RAW_COLUMNS):
                malformed += 1
                continue
            for column in CATEGORY_COLUMNS:
                categories[column][fields[index[column]].strip()] += 1
            masks[_mask(fields[index["CODIGO_CIIU"]].strip())] += 1
            identifier = fields[index["NUMERO_RUC"]].strip()
            id_lengths[len(identifier)] += 1
            id_digits_only += identifier.isdigit()
            name = len(fields[index["RAZON_SOCIAL"]].strip())
            max_name = max(max_name, name)
            long_names += name > 300
    if rows == 0:
        raise Refused("empty")
    return {
        "command": "profile",
        "input_sha256": digest,
        "input_bytes": size,
        "encoding": encoding,
        "delimiter": delimiter,
        "header": HEADERS_SEEN[-1],
        "rows": rows,
        "malformed_rows": malformed,
        "categories": {
            column: _shown(counter, MAX_VALUES) for column, counter in categories.items()
        },
        "ciiu_masks": _shown(masks, MAX_MASKS, MASK),
        "identifier_lengths": {str(k): v for k, v in sorted(id_lengths.items())},
        "identifier_digits_only": id_digits_only,
        "name_max_length": max_name,
        "names_over_300": long_names,
    }


def load_vocabulary(path: Path) -> dict[str, Any]:
    try:
        config = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        raise Refused("vocabulary_unreadable") from None
    if not isinstance(config, dict):
        raise Refused("vocabulary_invalid")
    natural = config.get("natural_person_values")
    organization = config.get("organization_values")
    if (
        config.get("format") != VOCABULARY_FORMAT
        or not isinstance(natural, list)
        or not isinstance(organization, list)
        or not all(isinstance(value, str) and value.strip() for value in natural + organization)
    ):
        raise Refused("vocabulary_invalid")
    if config.get("enabled") is not True:
        raise Refused("vocabulary_disabled")
    if (
        not natural
        or not organization
        or set(natural) & set(organization)
        or config.get("encoding") not in ENCODINGS
        or config.get("delimiter") not in DELIMITERS
        or not str(config.get("reference", "")).strip()
    ):
        raise Refused("vocabulary_incomplete")
    return config


def minimize(paths: Path | Sequence[Path], output: Path, vocabulary: Path) -> dict[str, Any]:
    """One minimised delivery from one or more provincial files (025-G), all or nothing.

    Writing every province into one delivery lets the importer consolidate a RUC whose
    establishments appear in several provincial files.
    """
    sources = [_guard(path) for path in ([paths] if isinstance(paths, Path) else paths)]
    if len(set(sources)) != len(sources):
        raise Refused("duplicate_input")
    target = _guard(output)
    config = load_vocabulary(vocabulary)
    if target.exists():
        raise Refused("target_exists", 3)
    natural = frozenset(config["natural_person_values"])
    organization = frozenset(config["organization_values"])
    index = {column: position for position, column in enumerate(RAW_COLUMNS)}
    kept = [index[column] for column in KEPT_COLUMNS]
    inputs = [dict(zip(("sha256", "bytes"), _digest(source), strict=True)) for source in sources]
    partial = target.with_name(target.name + ".partial")
    if partial.exists():
        raise Refused("target_exists", 3)
    rows = dropped = 0
    written: Counter[str] = Counter()
    try:
        with partial.open("x", encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle, lineterminator="\n")
            writer.writerow(KEPT_COLUMNS)
            for source in sources:
                with _rows(source, config["encoding"]) as (delimiter, iterator):
                    if delimiter != config["delimiter"]:
                        raise Refused("delimiter")
                    for fields in iterator:
                        rows += 1
                        if len(fields) != len(RAW_COLUMNS):
                            raise Refused("malformed_row")
                        # The type is read first; nothing else of a natural person is touched.
                        kind = fields[index[TYPE]].strip()
                        if kind in natural:
                            dropped += 1
                            continue
                        if kind not in organization:
                            raise Refused("unknown_type")
                        writer.writerow([fields[position].strip() for position in kept])
                        written[kind] += 1
        if rows == 0 or not written:
            raise Refused("no_organisations")
        partial.rename(target)
    except BaseException:
        partial.unlink(missing_ok=True)
        raise
    out_digest, out_size = _digest(target)
    return {
        "command": "minimize",
        "inputs": inputs,
        "headers": sorted(set(HEADERS_SEEN)),
        "input_sha256": inputs[0]["sha256"] if len(inputs) == 1 else None,
        "input_bytes": sum(item["bytes"] for item in inputs),
        "vocabulary_reference": config["reference"],
        "rows_read": rows,
        "natural_person_rows_dropped": dropped,
        "organisation_rows_written": sum(written.values()),
        "organisation_rows_by_type": dict(sorted(written.items())),
        "output_sha256": out_digest,
        "output_bytes": out_size,
        "output_columns": list(KEPT_COLUMNS),
    }


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="sri_ruc_minimize.py")
    commands = parser.add_subparsers(dest="command", required=True)
    check = commands.add_parser("profile", help="aggregated format check, no values shown")
    check.add_argument("--act", required=True, help="identifier of the authorising act")
    check.add_argument("--input", type=Path, required=True)
    check.add_argument("--encoding", choices=ENCODINGS, default="utf-8")
    run = commands.add_parser("minimize", help="write the minimised delivery")
    run.add_argument("--act", required=True, help="identifier of the authorising act")
    run.add_argument("--input", type=Path, required=True, nargs="+", help="one or more ZIP or CSV")
    run.add_argument("--output", type=Path, required=True)
    run.add_argument("--vocabulary", type=Path, required=True)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    arguments = _parser().parse_args(argv)
    try:
        if not ACT.fullmatch(arguments.act):
            raise Refused("act")
        if arguments.command == "profile":
            summary = profile(arguments.input, arguments.encoding)
        else:
            summary = minimize(arguments.input, arguments.output, arguments.vocabulary)
    except Refused as error:
        print(f"refused: {error.code}", file=sys.stderr)
        return error.status
    except OSError:
        print("refused: io_error", file=sys.stderr)
        return 3
    print(json.dumps({"act": arguments.act, **summary}, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
