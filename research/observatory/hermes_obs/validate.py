"""Validación de archivos descargados: formato esperado, no HTML de error, no truncado."""

from __future__ import annotations

import hashlib
import zipfile
from pathlib import Path

CHUNK = 1 << 20


def sha256_of(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while block := f.read(CHUNK):
            h.update(block)
    return h.hexdigest()


def _looks_html(head: bytes) -> bool:
    text = head.lstrip(b"\xef\xbb\xbf \t\r\n").lower()
    return text.startswith((b"<!doctype", b"<html", b"<?xml", b"<head", b"<body"))


def decode_text(raw: bytes) -> str:
    """UTF-8 (con o sin BOM); si no, Windows-1252, que usan varias fuentes oficiales."""
    try:
        return raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        return raw.decode("cp1252", errors="replace")


def validate(path: Path, kind: str, expected_size: int | None = None) -> tuple[bool, str]:
    """Devuelve (válido, detalle). Nunca lanza por contenido inesperado."""
    try:
        size = path.stat().st_size
    except OSError as exc:
        return False, f"no legible: {exc.__class__.__name__}"
    if size == 0:
        return False, "archivo vacío"
    if expected_size is not None and size != expected_size:
        return False, f"tamaño {size} distinto del anunciado {expected_size} (descarga incompleta)"
    with path.open("rb") as f:
        head = f.read(65536)
    if kind == "html":
        return (b"<html" in head.lower(), "página HTML")
    if kind != "csv" and _looks_html(head):
        return False, "se recibió una página HTML en lugar del archivo"
    if kind == "csv":
        if _looks_html(head):
            return False, "se recibió una página HTML en lugar del CSV"
        lines = decode_text(head).splitlines()
        if len(lines) < 2:
            return False, "CSV sin filas de datos"
        if not any(sep in lines[0] for sep in (",", ";", "|", "\t")):
            return False, "la cabecera no tiene separador reconocible"
        return True, f"CSV; cabecera de {len(lines[0])} caracteres"
    if kind == "pdf":
        if not head.startswith(b"%PDF-"):
            return False, "no empieza por %PDF-"
        with path.open("rb") as f:
            f.seek(max(0, size - 2048))
            tail = f.read()
        if b"%%EOF" not in tail:
            return False, "PDF sin %%EOF final (truncado)"
        return True, "PDF completo"
    if kind == "xls":  # 039-A: libro de Excel 97-2003 (contenedor OLE2); solo se custodia
        if not head.startswith(b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1"):
            return False, "no es un libro XLS (OLE2)"
        return True, "XLS con firma OLE2"
    if kind in ("zip", "xlsx", "ods"):
        if not head.startswith(b"PK\x03\x04"):
            return False, "no es un contenedor ZIP"
        try:
            with zipfile.ZipFile(path) as z:
                names = z.namelist()
                bad = z.testzip()
        except (zipfile.BadZipFile, OSError, NotImplementedError) as exc:
            return False, f"ZIP ilegible: {exc.__class__.__name__}"
        if bad is not None:
            return False, f"CRC incorrecto en {bad}"
        if kind == "xlsx" and "[Content_Types].xml" not in names:
            return False, "XLSX sin [Content_Types].xml"
        if kind == "ods" and "mimetype" not in names:
            return False, "ODS sin mimetype"
        return True, f"{kind.upper()} íntegro; {len(names)} miembros"
    return False, f"tipo desconocido {kind}"
