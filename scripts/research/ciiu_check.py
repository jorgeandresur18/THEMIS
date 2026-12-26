"""Check the Q4 search terms against the INEC CIIU 4.1 V2 file (027, decision B-7).

The responsable downloads the file by hand (AGENTS.md §4.6: no automated portal access) and
keeps it outside the repository. This script, standard library only:

1. verifies the size and SHA-256 against the copy recorded in MNE-06 and stops if they differ
   (another edition is a new source: record it before using it);
2. reads the first sheet of the workbook and maps every code to its CIIU section and to the
   V03 activity group of the data dictionary §11.2;
3. for every term of ``ACTIVITY_SEARCH_TERMS`` (apps/web/app/research-prototype/search.ts),
   reports in which groups it appears in the official descriptions.

It writes one CSV in ``--out`` (outside the repository) and prints counts only. The
descriptions of a public classification are not personal data, but the file stays local as the
other MNE-06 sources do. Run with ``python -I``.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import re
import sys
import unicodedata
import zipfile
from pathlib import Path
from xml.etree import ElementTree

REFERENCE_SHA256 = "F5E6C7DDB03DDE33ADEB05537783277A3F9366FE8B0F4DDE4E71A85FFA2B582C"
REFERENCE_SIZE = 224_665
NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
REPO = Path(__file__).resolve().parents[2]
SEARCH_TS = REPO / "apps/web/app/research-prototype/search.ts"

# ISIC Rev. 4 divisions by section (CIIU 4.1 keeps them).
_DIVISIONS = {
    "A": range(1, 4),
    "B": range(5, 10),
    "C": range(10, 34),
    "D": range(35, 36),
    "E": range(36, 40),
    "F": range(41, 44),
    "G": range(45, 48),
    "H": range(49, 54),
    "I": range(55, 57),
    "J": range(58, 64),
    "K": range(64, 67),
    "L": range(68, 69),
    "M": range(69, 76),
    "N": range(77, 83),
    "O": range(84, 85),
    "P": range(85, 86),
    "Q": range(86, 89),
    "R": range(90, 94),
    "S": range(94, 97),
    "T": range(97, 99),
    "U": range(99, 100),
}
# Data dictionary §11.2: V03 groups by CIIU section.
GROUP_OF_SECTION = {
    "A": "act_g01",
    "B": "act_g02",
    "C": "act_g02",
    "D": "act_g02",
    "E": "act_g02",
    "F": "act_g03",
    "G": "act_g04",
    "H": "act_g05",
    "J": "act_g05",
    "I": "act_g06",
    "K": "act_g07",
    "L": "act_g07",
    "M": "act_g07",
    "N": "act_g07",
    "O": "act_g08",
    "P": "act_g09",
    "Q": "act_g10",
    "T": "act_g11",
    "R": "act_g12",
    "S": "act_g12",
    "U": "act_g12",
}
_CODE = re.compile(r"^([A-U])?\s*(\d{2})?[\d.]*$")


def normalize(text: str) -> str:
    plain = unicodedata.normalize("NFD", text.lower())
    return " ".join("".join(c for c in plain if unicodedata.category(c) != "Mn").split())


def section_of(code: str) -> str | None:
    match = _CODE.fullmatch(code.strip().upper())
    if not match or not (match.group(1) or match.group(2)):
        return None
    if match.group(2):
        division = int(match.group(2))
        for section, divisions in _DIVISIONS.items():
            if division in divisions:
                return section
        return None
    return match.group(1)


def rows(path: Path) -> list[list[str]]:
    with zipfile.ZipFile(path) as book:
        shared: list[str] = []
        if "xl/sharedStrings.xml" in book.namelist():
            root = ElementTree.fromstring(book.read("xl/sharedStrings.xml"))
            for item in root.findall("m:si", NS):
                shared.append("".join(t.text or "" for t in item.iter(f"{{{NS['m']}}}t")))
        sheets = [n for n in book.namelist() if re.fullmatch(r"xl/worksheets/sheet\d+\.xml", n)]
        sheet = sorted(sheets)[0]
        root = ElementTree.fromstring(book.read(sheet))
    table = []
    for row in root.iter(f"{{{NS['m']}}}row"):
        cells = []
        for cell in row.findall("m:c", NS):
            value = cell.find("m:v", NS)
            inline = cell.find("m:is", NS)
            if cell.get("t") == "s" and value is not None and value.text:
                cells.append(shared[int(value.text)])
            elif inline is not None:
                cells.append("".join(t.text or "" for t in inline.iter(f"{{{NS['m']}}}t")))
            else:
                cells.append(value.text if value is not None and value.text else "")
        table.append([c.strip() for c in cells])
    return table


def search_terms() -> dict[str, list[str]]:
    source = SEARCH_TS.read_text(encoding="utf-8")
    block = source[source.index("ACTIVITY_SEARCH_TERMS") :]
    block = block[: block.index("};")]
    return {
        group: re.findall(r'"([^"]+)"', terms)
        for group, terms in re.findall(r"(act_g\d{2}): \[([^\]]*)\]", block)
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("xlsx", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.out.resolve().is_relative_to(REPO):
        parser.error("--out debe quedar fuera del repositorio")
    data = args.xlsx.read_bytes()
    digest = hashlib.sha256(data).hexdigest().upper()
    print(f"archivo: bytes={len(data)} sha256={digest}")
    if (len(data), digest) != (REFERENCE_SIZE, REFERENCE_SHA256):
        print("DISTINTO de la copia de MNE-06: registrar la nueva edición antes de usarla")
        return 2
    descriptions: dict[str, list[str]] = {g: [] for g in sorted(set(GROUP_OF_SECTION.values()))}
    unmapped = 0
    for row in rows(args.xlsx):
        texts = [c for c in row if c]
        if len(texts) < 2:
            continue
        section = section_of(texts[0])
        if section is None:
            unmapped += 1
            continue
        descriptions[GROUP_OF_SECTION[section]].append(normalize(max(texts[1:], key=len)))
    print("descripciones por grupo: " + " ".join(f"{g}={len(d)}" for g, d in descriptions.items()))
    print(f"filas sin código reconocido: {unmapped}")
    args.out.mkdir(parents=True, exist_ok=True)
    target = args.out / "ciiu-terminos-q4.csv"
    own_missing = ambiguous = 0
    with target.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["grupo", "termino", "en_su_grupo", "otros_grupos"])
        for group, terms in search_terms().items():
            for term in terms:
                needle = normalize(term)
                hits = {g: sum(needle in d for d in ds) for g, ds in descriptions.items()}
                others = [f"{g}:{n}" for g, n in hits.items() if n and g != group]
                own_missing += hits[group] == 0
                ambiguous += bool(others)
                writer.writerow([group, term, hits[group], " ".join(others)])
    print(f"términos sin aparición en su grupo: {own_missing}; con aparición en otros: {ambiguous}")
    print(f"informe: {target.name} en --out")
    return 0


if __name__ == "__main__":
    sys.exit(main())
