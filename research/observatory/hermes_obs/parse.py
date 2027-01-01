"""Utilidades de lectura: decodificación, números con separadores locales y normalización."""

from __future__ import annotations

import csv
import hashlib
import io
import re
import unicodedata
from collections.abc import Iterator
from decimal import Decimal, InvalidOperation
from pathlib import Path

from .validate import decode_text

MONTHS_ABBR = {
    "ene": 1,
    "feb": 2,
    "mar": 3,
    "abr": 4,
    "may": 5,
    "jun": 6,
    "jul": 7,
    "ago": 8,
    "sep": 9,
    "sept": 9,
    "oct": 10,
    "nov": 11,
    "dic": 12,
}


def fold(text: str) -> str:
    """Minúsculas sin tildes y con espacios simples, para buscar y comparar."""
    norm = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode().lower()
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9]+", " ", norm)).strip()


def read_text(path: Path) -> str:
    return decode_text(path.read_bytes())


def csv_rows(text: str, delimiter: str) -> list[list[str]]:
    return list(csv.reader(io.StringIO(text), delimiter=delimiter))


def csv_dicts(path: Path) -> Iterator[dict[str, str]]:
    """Lee un CSV grande en flujo, con UTF-8 si es válido y si no Windows-1252."""
    encoding = "utf-8-sig"
    with path.open("rb") as f:
        try:
            for block in iter(lambda: f.read(1 << 22), b""):
                block.decode("utf-8")
        except UnicodeDecodeError:
            encoding = "cp1252"
    with path.open(encoding=encoding, errors="replace", newline="") as f:
        yield from csv.DictReader(f)


def header_signature(columns: list[str]) -> str:
    joined = "\x1f".join(c.strip().lower() for c in columns)
    return hashlib.sha256(joined.encode()).hexdigest()[:16]


def number(raw: str, style: str) -> Decimal | None:
    """Convierte un número publicado; ``None`` si está vacío o no es numérico (nunca cero).

    ``style``:
    - ``es``: punto de miles y coma decimal (``1.234,5``), tabulados INEC e IESS.
    - ``en``: coma de miles y punto decimal (``1,234.5``), REESS.
    - ``plain``: punto decimal sin miles (``1234.56``), SCVS.
    - ``auto``: decide por la posición de los separadores (tabulados con formatos mezclados).
    """
    s = raw.strip().replace(" ", "").replace(" ", "").replace("$", "").rstrip("%")
    if s in ("", "-", "--", ".", ",", "nd", "n/d", "NA", "N/A", "*"):
        return None
    if style == "auto":
        if "," in s and "." in s:
            style = "es" if s.rfind(",") > s.rfind(".") else "en"
        elif "," in s:
            style = "es" if re.fullmatch(r"-?\d{1,3}(,\d{3})+", s) is None else "en"
        else:
            style = "plain" if re.fullmatch(r"-?\d{1,3}(\.\d{3})+", s) is None else "es"
    if style == "es":
        s = s.replace(".", "").replace(",", ".")
    elif style == "en":
        s = s.replace(",", "")
    try:
        return Decimal(s)  # los porcentajes se conservan en puntos porcentuales (41,3 % → 41.3)
    except InvalidOperation:
        return None


def month_label(label: str) -> str | None:
    """``nov-26``, ``ene.-09`` o ``mar15`` → ``2026-11``; ``None`` si no es un mes."""
    m = re.fullmatch(r"\s*([a-záéíóú]{3,4})\.?-?\s*(\d{2}|\d{4})\s*", label.lower())
    if not m:
        return None
    key = unicodedata.normalize("NFKD", m.group(1)).encode("ascii", "ignore").decode()
    month = MONTHS_ABBR.get(key)
    if month is None:
        return None
    year = int(m.group(2))
    year = year + 2000 if year < 100 else year
    return f"{year:04d}-{month:02d}"
