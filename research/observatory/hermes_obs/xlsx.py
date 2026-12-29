"""Lector mínimo de hojas XLSX con la biblioteca estándar (sin dependencias nuevas).

Solo lee valores (cadenas compartidas, en línea y números); ignora estilos y fórmulas.
"""

from __future__ import annotations

import re
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
REL = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"


def _col(ref: str) -> int:
    n = 0
    for ch in re.match(r"[A-Z]+", ref).group(0):  # type: ignore[union-attr]
        n = n * 26 + ord(ch) - 64
    return n - 1


def sheets(source: Path | zipfile.ZipFile) -> dict[str, list[list[str]]]:
    z = source if isinstance(source, zipfile.ZipFile) else zipfile.ZipFile(source)
    shared: list[str] = []
    if "xl/sharedStrings.xml" in z.namelist():
        root = ET.fromstring(z.read("xl/sharedStrings.xml"))
        for si in root.findall("m:si", NS):
            shared.append("".join(t.text or "" for t in si.iter(f"{{{NS['m']}}}t")))
    wb = ET.fromstring(z.read("xl/workbook.xml"))
    rels = ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
    target = {r.get("Id"): r.get("Target") for r in rels}
    out: dict[str, list[list[str]]] = {}
    for sh in wb.findall("m:sheets/m:sheet", NS):
        path = str(target[sh.get(REL)]).lstrip("/")
        path = path if path.startswith("xl/") else "xl/" + path
        root = ET.fromstring(z.read(path))
        rows: list[list[str]] = []
        for row in root.iter(f"{{{NS['m']}}}row"):
            cells: list[str] = []
            for c in row.findall("m:c", NS):
                idx = _col(c.get("r", "A1"))
                while len(cells) < idx:
                    cells.append("")
                t = c.get("t")
                v = c.find("m:v", NS)
                if t == "s" and v is not None:
                    cells.append(shared[int(v.text or 0)])
                elif t == "inlineStr":
                    cells.append("".join(x.text or "" for x in c.iter(f"{{{NS['m']}}}t")))
                else:
                    cells.append(v.text or "" if v is not None else "")
            rows.append(cells)
        out[str(sh.get("name"))] = rows
    return out
