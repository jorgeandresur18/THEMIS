"""Build the external CIUO 08 occupation catalogue of S1 v0.3 (030, ADR-0032).

Reads INEC's CIUO 08 workbook (``ciuo.xlsx``: columns CODIGO, DESCRIPCION and NIVEL; levels 1,
2, 3, 4, 6 and 8) with the standard library only, after checking its SHA-256, and writes one
canonical JSON with:

- the 43 sub-major groups (level 2), which are the only codes the instrument stores (V21);
- every official title of levels 2 to 8 with the sub-major group it belongs to, so that a person
  can search «programador» or «enfermera» without knowing any code.

A title is never stored or sent: the browser sends only the group code. Nothing is added to the
classification; the search help in the web (gender and plural forms, a few documented synonyms)
only widens the results and the person always chooses a visible official title.

INEC's reuse conditions for this file are not declared, so the output stays OUTSIDE the
repository, in the custody folder, like the DPA catalogue (029). The repository keeps only its
SHA-256. Run with ``python -I``.

Usage: python -I build_ciuo_catalog.py <ciuo.xlsx> <output folder>
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

CATALOG = "SYN-CAT-CIUO08"
FORMAT = "THEMIS-CIUO v1"
SOURCE_SHA256 = "fbfa1deeb067c336a8747881d8f112289f307d1bd02495bce833f8e6e5b28b00"
SOURCE_SIZE = 361_661
ATTRIBUTION = (
    "INSTITUTO NACIONAL DE ESTADÍSTICA Y CENSOS (INEC); «Clasificación Internacional Uniforme de"
    " Ocupaciones, CIUO 08», adaptación para Ecuador; Quito, Ecuador."
)
_NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
_CODE = re.compile(r"\d{1,4}(\.\d{2}){0,2}")
# The search examples of the form must find at least one official title each (030 §3).
EXAMPLES = (
    "ingeniero de software",
    "programador",
    "marketing",
    "diseñador gráfico",
    "médico",
    "enfermero",
    "vendedor",
    "profesor",
    "conductor",
    "obrero",
    "técnico",
)


def read_rows(path: Path) -> list[tuple[str, str, str]]:
    with zipfile.ZipFile(path) as book:
        shared = [
            "".join(t.text or "" for t in item.iter(f"{_NS}t"))
            for item in ET.fromstring(book.read("xl/sharedStrings.xml")).iter(f"{_NS}si")
        ]
        sheet = ET.fromstring(book.read("xl/worksheets/sheet1.xml"))
    rows = []
    for row in sheet.iter(f"{_NS}row"):
        cells: dict[str, str] = {}
        for cell in row.iter(f"{_NS}c"):
            value = cell.find(f"{_NS}v")
            text = "" if value is None or value.text is None else value.text
            if cell.get("t") == "s" and text:
                text = shared[int(text)]
            cells[re.sub(r"\d", "", cell.get("r", ""))] = text.strip()
        rows.append((cells.get("A", ""), cells.get("B", ""), cells.get("C", "")))
    return rows


def sentence(text: str) -> str:
    """Official titles in capitals become sentence case; mixed-case titles are kept as they are."""
    text = " ".join(text.split())
    if text != text.upper():
        return text
    lower = text.lower()
    return lower[:1].upper() + lower[1:]


def normalize(text: str) -> str:
    plain = unicodedata.normalize("NFD", text.lower())
    plain = "".join(c for c in plain if unicodedata.category(c) != "Mn")
    return " ".join(re.sub(r"[^a-z0-9]+", " ", plain).split())


def build(path: Path) -> tuple[dict[str, object], dict[str, object]]:
    data = path.read_bytes()
    if (len(data), hashlib.sha256(data).hexdigest()) != (SOURCE_SIZE, SOURCE_SHA256):
        raise SystemExit("ciuo.xlsx distinto del registrado en 030: registre la nueva edición")
    rows = read_rows(path)
    if rows[0] != ("CODIGO", "DESCRIPCION", "NIVEL"):
        raise SystemExit("cabecera inesperada")
    groups: dict[str, str] = {}
    titles: dict[tuple[str, str], str] = {}
    skipped = 0
    for code, text, level in rows[1:]:
        if not code and not text:
            continue
        if not _CODE.fullmatch(code) or level not in {"1", "2", "3", "4", "6", "8"} or not text:
            skipped += 1
            continue
        if level == "1":
            continue  # a major group spans several stored groups
        group = code[:2]
        name = sentence(text)
        if level == "2":
            groups[group] = name
        titles.setdefault((normalize(name), group), name)
    unknown = sorted({g for _, g in titles} - set(groups))
    if len(groups) != 43 or unknown:
        raise SystemExit(f"estructura inesperada: {len(groups)} grupos; sin grupo: {unknown}")
    entries = sorted(((name, group) for (_, group), name in titles.items()), key=lambda e: e[0])
    document: dict[str, object] = {
        "format": FORMAT,
        "catalog": CATALOG,
        "attribution": ATTRIBUTION,
        "source": {"file": path.name, "sha256": SOURCE_SHA256},
        "groups": [{"code": g, "name": groups[g]} for g in sorted(groups)],
        "titles": [[name, group] for name, group in entries],
    }
    hits = {}
    for example in EXAMPLES:
        tokens = normalize(example).split()
        hits[example] = sum(all(t in normalize(name) for t in tokens) for name, _ in entries)
    report: dict[str, object] = {
        "groups": len(groups),
        "titles": len(entries),
        "skipped_rows": skipped,
        "example_hits": hits,
    }
    if not all(hits.values()):
        raise SystemExit(f"ejemplos sin título oficial: {hits}")
    return document, report


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__.strip().splitlines()[-1])
        return 2
    document, report = build(Path(sys.argv[1]))
    body = json.dumps(document, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    target = Path(sys.argv[2]) / f"{CATALOG}.json"
    target.write_bytes(body.encode("utf-8"))
    print(json.dumps(report, ensure_ascii=False, sort_keys=True))
    digest = hashlib.sha256(body.encode("utf-8")).hexdigest()
    print(f"{target.name}: bytes={target.stat().st_size} sha256={digest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
