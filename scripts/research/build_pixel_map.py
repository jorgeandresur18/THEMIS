"""Build the 8-bit territorial map of S1 v0.3 from INEC's official polygons (030, ADR-0032).

Inputs, all in the custody folder and never in the repository:

- ``DPA_2020_INEC_PRO_A.geojson`` and ``DPA_2020_INEC_CAN_A.geojson``: INEC's DPA 2020 province
  and canton polygons (FeatureServer ``Hosted/DPA_2020``, EPSG:32717), downloaded once with the
  owner's express authorisation (030) and recorded in ``PROCEDENCIA.json``;
- ``SYN-CAT-DPA2026.json``: the DPA 2026 catalogue of the instrument (029), which decides the
  codes. A geometry never adds a unit: every code must exist in the catalogue.

The output ``SYN-MAP-DPA2026.json`` (format ``THEMIS-PIXMAP v1``) holds only coarse grids of
cells, each one the code of the unit that covers its centre (scanline, even-odd rule): one grid
for mainland Ecuador, one inset for Galápagos and one per province with its cantons. A province
whose canton geometries do not match the 2026 catalogue exactly (for example a canton created
after 2020) gets no canton grid: the form keeps the search list for it. No coordinates leave this
script; the grids cannot be georeferenced back.

INEC's cartographic policies allow free public communication and derived works with attribution
but forbid distributing the source, so the grids stay in the custody folder and the web reads
them as it reads the DPA catalogue. Standard library only. Run with ``python -I``.

Usage: python -I build_pixel_map.py <custody folder> [output folder]
"""

from __future__ import annotations

import hashlib
import json
import sys
from collections.abc import Iterable, Sequence
from pathlib import Path
from typing import Any

FORMAT = "THEMIS-PIXMAP v1"
CATALOG = "SYN-CAT-DPA2026"
CATALOG_SHA256 = "64f4b6af317e7c13c62b4970a19ee739e58748e3a7b69da0e6b433192d358a9c"
SOURCES = {
    "provinces": (
        "cartografia/DPA_2020_INEC_PRO_A.geojson",
        "a792a0d0aac77e0ad2bf23971526f39556339b13ff9001c5e0c24627acf27040",
        "provincia",
    ),
    "cantons": (
        "cartografia/DPA_2020_INEC_CAN_A.geojson",
        "dba5817af2d51afdb0b8b2ef8231fd6c7abf36da3416630b04b1217b5ed40766",
        "canton",
    ),
}
ATTRIBUTION = (
    "Límites: INSTITUTO NACIONAL DE ESTADÍSTICA Y CENSOS (INEC), cartografía de la División"
    " Político-Administrativa 2020 (capas INEC_PRO_A e INEC_CAN_A), simplificada en celdas."
    " Códigos:"
    " INEC, «División Político-Administrativa 2026». Los mapas no tienen precisión métrica ni"
    " determinan jurisdicciones."
)
GALAPAGOS = "20"
ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789"
EMPTY = "."
NATIONAL_COLUMNS = 72
INSET_COLUMNS = 30
PROVINCE_SIDE = 44
PROVINCE_MAX_SIDE = 112

Ring = list[tuple[float, float]]


def rings_of(geometry: dict[str, Any]) -> list[Ring]:
    kind, coordinates = geometry["type"], geometry["coordinates"]
    polygons = [coordinates] if kind == "Polygon" else coordinates if kind == "MultiPolygon" else []
    return [[(float(p[0]), float(p[1])) for p in ring] for polygon in polygons for ring in polygon]


def bounds(rings: Iterable[Ring]) -> tuple[float, float, float, float]:
    rings = list(rings)
    xs = [x for ring in rings for x, _ in ring]
    ys = [y for ring in rings for _, y in ring]
    return min(xs), min(ys), max(xs), max(ys)


def rasterize(
    shapes: Sequence[tuple[str, list[Ring]]], box: tuple[float, float, float, float], columns: int
) -> tuple[int, int, list[list[str | None]]]:
    """Grid of codes: each cell takes the shape covering its centre (even-odd, scanline)."""
    x0, y0, x1, y1 = box
    cell = (x1 - x0) / columns
    rows = max(1, round((y1 - y0) / cell))
    grid: list[list[str | None]] = [[None] * columns for _ in range(rows)]
    for code, rings in shapes:
        edges = [
            (a, b)
            for ring in rings
            for a, b in zip(ring, ring[1:] + ring[:1], strict=True)
            if a[1] != b[1]
        ]
        for r in range(rows):
            y = y1 - (r + 0.5) * cell
            crossings = sorted(
                ax + (y - ay) * (bx - ax) / (by - ay)
                for (ax, ay), (bx, by) in edges
                if (ay <= y < by) or (by <= y < ay)
            )
            for start, end in zip(crossings[0::2], crossings[1::2], strict=False):
                first = max(0, int((start - x0) / cell - 0.5) + 1)
                last = min(columns - 1, int((end - x0) / cell - 0.5))
                for c in range(first, last + 1):
                    grid[r][c] = code
    return columns, rows, grid


def encode(columns: int, rows: int, grid: list[list[str | None]]) -> dict[str, object]:
    legend = sorted({code for row in grid for code in row if code is not None})
    if len(legend) > len(ALPHABET):
        raise SystemExit("demasiadas unidades para una cuadrícula")
    symbol = {code: ALPHABET[i] for i, code in enumerate(legend)}
    lines = ["".join(EMPTY if c is None else symbol[c] for c in row) for row in grid]
    # Crop empty margins so the grid is as small as the territory it shows.
    keep = [i for i, line in enumerate(lines) if line.strip(EMPTY)]
    lines = lines[keep[0] : keep[-1] + 1]
    left = min(len(line) - len(line.lstrip(EMPTY)) for line in lines if line.strip(EMPTY))
    right = max(len(line.rstrip(EMPTY)) for line in lines)
    lines = [line[left:right] for line in lines]
    return {"width": right - left, "height": len(lines), "legend": legend, "rows": lines}


def read_source(folder: Path, kind: str) -> dict[str, list[Ring]]:
    relative, digest, field = SOURCES[kind]
    data = (folder / relative).read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise SystemExit(f"huella distinta en {relative}: registre la nueva fuente antes de usarla")
    shapes: dict[str, list[Ring]] = {}
    for feature in json.loads(data.decode("utf-8"))["features"]:
        code = str(feature["properties"][field])
        shapes.setdefault(code, []).extend(rings_of(feature["geometry"]))
    return shapes


def build(folder: Path) -> tuple[dict[str, Any], dict[str, Any]]:
    catalog_bytes = (folder / "servir" / f"{CATALOG}.json").read_bytes()
    if hashlib.sha256(catalog_bytes).hexdigest() != CATALOG_SHA256:
        raise SystemExit("el catálogo DPA 2026 no coincide con su huella")
    units = json.loads(catalog_bytes.decode("utf-8"))["units"]
    provinces = {u["code"] for u in units if u["level"] == "province"}
    cantons: dict[str, set[str]] = {}
    for u in units:
        if u["level"] == "canton":
            cantons.setdefault(u["parent"], set()).add(u["code"])
    province_shapes = read_source(folder, "provinces")
    canton_shapes = read_source(folder, "cantons")
    # Only codes of the 2026 catalogue are drawn; anything else (the unassigned island of the 2020
    # layer, for example) is left empty, never invented as a unit.
    ignored = sorted(set(province_shapes) - provinces) + sorted(
        c for c in canton_shapes if c[:2] not in cantons or c not in cantons[c[:2]]
    )
    missing_provinces = sorted(provinces - set(province_shapes))
    mainland = [
        (c, r) for c, r in sorted(province_shapes.items()) if c in provinces and c != GALAPAGOS
    ]
    national = rasterize(
        mainland, bounds(ring for _, rs in mainland for ring in rs), NATIONAL_COLUMNS
    )
    islands = [(GALAPAGOS, province_shapes[GALAPAGOS])] if GALAPAGOS in province_shapes else []
    inset = rasterize(islands, bounds(islands[0][1]), INSET_COLUMNS) if islands else None
    drawn = {c for row in national[2] for c in row if c} | ({GALAPAGOS} if inset else set())
    by_province: dict[str, object] = {}
    without_map: dict[str, list[str]] = {}
    for province in sorted(provinces):
        expected = cantons.get(province, set())
        shapes = [(c, canton_shapes[c]) for c in sorted(expected) if c in canton_shapes]
        absent = sorted(expected - {c for c, _ in shapes})
        if absent or not shapes:
            without_map[province] = absent
            continue
        x0, y0, x1, y1 = bounds(ring for _, rs in shapes for ring in rs)
        side = PROVINCE_SIDE
        while True:
            columns = max(8, round(side * (x1 - x0) / max(x1 - x0, y1 - y0)))
            grid = rasterize(shapes, (x0, y0, x1, y1), columns)
            if expected <= {c for row in grid[2] for c in row if c} or side >= PROVINCE_MAX_SIDE:
                break
            side += 8
        if not expected <= {c for row in grid[2] for c in row if c}:
            without_map[province] = sorted(expected - {c for row in grid[2] for c in row if c})
            continue
        by_province[province] = encode(*grid)
    document: dict[str, Any] = {
        "format": FORMAT,
        "catalog": CATALOG,
        "attribution": ATTRIBUTION,
        "sources": {kind: {"file": f, "sha256": d} for kind, (f, d, _) in SOURCES.items()},
        "national": encode(*national),
        "inset": encode(*inset) if inset else None,
        "provinces": by_province,
        "without_canton_map": without_map,
    }
    report: dict[str, Any] = {
        "provinces_drawn": len(drawn & provinces),
        "provinces_missing": missing_provinces,
        "canton_maps": len(by_province),
        "without_canton_map": without_map,
        "ignored_source_codes": ignored,
    }
    return document, report


def main() -> int:
    if len(sys.argv) not in (2, 3):
        print(__doc__.strip().splitlines()[-1])
        return 2
    folder = Path(sys.argv[1])
    out = Path(sys.argv[2]) if len(sys.argv) == 3 else folder / "servir"
    document, report = build(folder)
    body = json.dumps(document, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    target = out / "SYN-MAP-DPA2026.json"
    target.write_bytes(body.encode("utf-8"))
    print(json.dumps(report, ensure_ascii=False, sort_keys=True))
    digest = hashlib.sha256(body.encode("utf-8")).hexdigest()
    print(f"{target.name}: bytes={target.stat().st_size} sha256={digest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
