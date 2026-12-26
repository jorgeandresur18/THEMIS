"""Build the external DPA 2026 territorial catalogue of S1 v0.2 (029, ADR-0031).

Reads the official INEC workbook ``cdpa2026.xlsx`` (sheets PROVINCIAS and CANTONES) with the
standard library only and writes one canonical JSON with provinces and cantons, nothing finer
(TC-09: no parishes, addresses or coordinates). Codes are kept as text, exactly as in the source
(territorial spec §9.6); the parent comes from the code (TC-12); the 90 units are special, never
selectable and without a region (§9.2); the region of each regular province follows §9.3.

INEC's reuse conditions for the DPA are not declared (spec §1), so the output stays OUTSIDE the
repository, in the custody folder, and is served the same way as the H11 snapshot. The
repository keeps only its SHA-256 (``DPA_CATALOG_SHA256``).

Usage: python -I build_dpa_catalog.py <cdpa2026.xlsx> <output folder>
"""

from __future__ import annotations

import hashlib
import json
import sys
import unicodedata
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

CATALOG = "SYN-CAT-DPA2026"
FORMAT = "THEMIS-DPA v1"
SOURCE_SHA256 = "0d0ae33a0a0023ed44abcaa6b38a1c173fbda423e368a8f12bedda59d65d8f3a"
ATTRIBUTION = (
    "INSTITUTO NACIONAL DE ESTADÍSTICA Y CENSOS (INEC); «División Político-Administrativa 2026»;"
    " cdpa2026.xlsx; Quito, Ecuador. Regiones naturales: INEC, Boletín Censo 2022."
)
# Spec §9.3 (Boletín Censo 2022): Costa 7, Sierra 10, Amazonía 6, Insular 1.
REGIONS = {
    "R1": (
        "EL ORO",
        "ESMERALDAS",
        "GUAYAS",
        "LOS RIOS",
        "MANABI",
        "SANTA ELENA",
        "SANTO DOMINGO DE LOS TSACHILAS",
    ),
    "R2": (
        "AZUAY",
        "BOLIVAR",
        "CANAR",
        "CARCHI",
        "CHIMBORAZO",
        "COTOPAXI",
        "IMBABURA",
        "LOJA",
        "PICHINCHA",
        "TUNGURAHUA",
    ),
    "R3": ("MORONA SANTIAGO", "NAPO", "ORELLANA", "PASTAZA", "SUCUMBIOS", "ZAMORA CHINCHIPE"),
    "R4": ("GALAPAGOS",),
}
SPECIAL_PROVINCE = "90"
_NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
_REL = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"


def _norm(text: str) -> str:
    marks = unicodedata.normalize("NFD", text)
    return " ".join("".join(c for c in marks if not unicodedata.combining(c)).upper().split())


def _sheets(book: zipfile.ZipFile) -> dict[str, list[list[str]]]:
    shared = [
        "".join(t.text or "" for t in si.iter(f"{_NS}t"))
        for si in ET.fromstring(book.read("xl/sharedStrings.xml")).iter(f"{_NS}si")
    ]
    rels = ET.fromstring(book.read("xl/_rels/workbook.xml.rels"))
    target = {r.get("Id"): r.get("Target") for r in rels}
    out: dict[str, list[list[str]]] = {}
    for sheet in ET.fromstring(book.read("xl/workbook.xml")).iter(f"{_NS}sheet"):
        path = "xl/" + str(target[sheet.get(_REL)]).lstrip("/").removeprefix("xl/")
        rows = []
        for row in ET.fromstring(book.read(path)).iter(f"{_NS}row"):
            values = []
            for cell in row.iter(f"{_NS}c"):
                v = cell.find(f"{_NS}v")
                kind = cell.get("t")
                if kind == "inlineStr":
                    values.append("".join(t.text or "" for t in cell.iter(f"{_NS}t")))
                elif v is None:
                    values.append("")
                else:
                    values.append(shared[int(v.text or "0")] if kind == "s" else (v.text or ""))
            if any(x.strip() for x in values):
                rows.append([x.strip() for x in values])
        out[str(sheet.get("name"))] = rows
    return out


def _table(rows: list[list[str]], columns: tuple[str, ...]) -> list[dict[str, str]]:
    header = rows[0]
    index = [header.index(c) for c in columns]
    # The source closes CANTONES with a literal note (Sinaí-Cuchaentza, spec §9.2): it is a
    # remark, not a unit, and it is never used to reassign anything (TC-13).
    data = [row for row in rows[1:] if not row[0].startswith("NOTA:")]
    return [{c: row[i] for c, i in zip(columns, index, strict=True)} for row in data]


def build(xlsx: Path) -> bytes:
    raw = xlsx.read_bytes()
    if hashlib.sha256(raw).hexdigest() != SOURCE_SHA256:
        raise SystemExit("cdpa2026.xlsx no coincide con la huella registrada en MNE-06")
    with zipfile.ZipFile(xlsx) as book:
        sheets = _sheets(book)
    provinces = _table(sheets["PROVINCIAS"], ("DPA_PROVIN", "DPA_DESPRO"))
    cantons = _table(sheets["CANTONES"], ("DPA_PROVIN", "DPA_CANTON", "DPA_DESCAN"))
    region_of = {name: region for region, names in REGIONS.items() for name in names}
    units: list[dict[str, object]] = []
    seen: set[str] = set()
    for p in provinces:
        code, name = p["DPA_PROVIN"], p["DPA_DESPRO"]
        if len(code) != 2 or not code.isdigit() or code in seen:
            raise SystemExit("TC-01/TC-02: código provincial no válido")
        seen.add(code)
        special = code == SPECIAL_PROVINCE
        region = None if special else region_of.get(_norm(name))
        if not special and region is None:
            raise SystemExit("TC-07: provincia sin región")
        units.append(
            {
                "code": code,
                "level": "special" if special else "province",
                "name": name,
                "parent": None,
                "region": region,
                "selectable": not special,
                "type": "special" if special else "regular",
            }
        )
    regular = {u["code"] for u in units if u["type"] == "regular"}
    for c in cantons:
        code, name, parent = c["DPA_CANTON"], c["DPA_DESCAN"], c["DPA_PROVIN"]
        if len(code) != 4 or not code.isdigit() or code in seen or code[:2] != parent:
            raise SystemExit("TC-01/TC-02/TC-12: código cantonal no válido")
        seen.add(code)
        special = parent == SPECIAL_PROVINCE
        if not special and parent not in regular:
            raise SystemExit("TC-03: cantón huérfano")
        units.append(
            {
                "code": code,
                "level": "special" if special else "canton",
                "name": name,
                "parent": parent,
                "region": None,
                "selectable": not special,
                "type": "special" if special else "regular",
            }
        )
    counts = {r: sum(1 for u in units if u["region"] == r) for r in REGIONS}
    n_cantons = sum(1 for u in units if u["level"] == "canton")
    if len(regular) != 24 or n_cantons != 222 or counts != {"R1": 7, "R2": 10, "R3": 6, "R4": 1}:
        raise SystemExit(f"Recuentos distintos de la especificación: {len(regular)}, {n_cantons}")
    if any(not any(u["parent"] == p for u in units) for p in regular):
        raise SystemExit("TC-04: provincia sin cantones")
    document = {
        "attribution": ATTRIBUTION,
        "catalog": CATALOG,
        "format": FORMAT,
        "source": {"file": "cdpa2026.xlsx", "sha256": SOURCE_SHA256},
        "units": sorted(units, key=lambda u: str(u["code"])),
    }
    return json.dumps(document, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def main() -> None:
    payload = build(Path(sys.argv[1]))
    target = Path(sys.argv[2]) / f"{CATALOG}.json"
    target.write_bytes(payload)
    specials = payload.count(b'"type":"special"')
    print(f"{target.name} bytes={len(payload)} special={specials}")
    print(f"sha256={hashlib.sha256(payload).hexdigest()}")


if __name__ == "__main__":
    main()
