"""Catálogo territorial SINTÉTICO (SYN-CAT-v1 y SYN-CAT-v2) y sus reglas.

Fuente: MNEMOSYNE-TERRITORIAL-CATALOG-SPEC-v0.1.md §§2-5 y 8. Datos ficticios: no
corresponden a unidades reales. 029 (ADR-0031): ``catalog_from_dpa`` lee además el catálogo
oficial DPA 2026 desde su archivo externo de custodia (nunca desde el repositorio).
"""

from __future__ import annotations

import json
import unicodedata
from dataclasses import dataclass, field

from .instrument import MULTI_PROVINCE, SPECIAL_OR_UNDETERMINED

REGION_MULTI = "region_multi"
REGION_UNKNOWN = "region_unknown"


class CatalogError(ValueError):
    """Rechazo de una versión de catálogo (TC-xx)."""


@dataclass(frozen=True)
class Unit:
    unit_code: str
    official_name: str
    level: str  # province | canton | special
    parent_code: str | None
    unit_type: str  # regular | special
    selectable: bool


@dataclass(frozen=True)
class Alias:
    catalog_version: str
    alias_name: str
    canton_code: str
    alias_source: str


@dataclass
class Catalog:
    catalog_version: str
    units: list[Unit]
    region_mapping: dict[str, str]
    aliases: list[Alias] = field(default_factory=list)
    discrepancies: list[str] = field(default_factory=list)

    # --- consultas ---
    def unit(self, code: str) -> Unit | None:
        return next((u for u in self.units if u.unit_code == code), None)

    def is_regular_province(self, code: object) -> bool:
        u = self.unit(code) if isinstance(code, str) else None
        return bool(u and u.level == "province" and u.unit_type == "regular" and u.selectable)

    def cantons_of(self, province: str) -> list[Unit]:
        return [
            u
            for u in self.units
            if u.level == "canton" and u.parent_code == province and u.selectable
        ]

    def is_canton_of(self, canton: object, province: object) -> bool:
        if not isinstance(canton, str) or not isinstance(province, str):
            return False
        u = self.unit(canton)
        return bool(
            u
            and u.level == "canton"
            and u.unit_type == "regular"
            and u.selectable
            and u.parent_code == province
        )

    def is_special(self, code: object) -> bool:
        u = self.unit(code) if isinstance(code, str) else None
        return bool(u and u.level == "special")


def parent_from_code(code: str) -> str | None:
    """TC-12: el padre se deriva del código (prefijo), nunca del nombre."""
    if code.startswith("SYN-P") and "-C" in code:
        return code.rsplit("-C", 1)[0]
    if len(code) == 4 and code.isascii() and code.isdigit():  # DPA 2026 canton (spec §9.6)
        return code[:2]
    return None


DPA_FORMAT = "THEMIS-DPA v1"
_DPA_UNIT_KEYS = frozenset({"code", "level", "name", "parent", "region", "selectable", "type"})


def catalog_from_dpa(payload: bytes, version: str) -> Catalog:
    """The official DPA 2026 catalogue from its external file (029, ADR-0031).

    The caller has already checked the file's pinned SHA-256. Provinces and cantons only; the 90
    units are special (spec §9.2). Any unexpected shape or rule failure raises ``CatalogError``.
    """
    try:
        document = json.loads(payload.decode("utf-8"))
    except (UnicodeError, ValueError, RecursionError):
        raise CatalogError("catálogo DPA ilegible") from None
    if (
        not isinstance(document, dict)
        or document.get("format") != DPA_FORMAT
        or document.get("catalog") != version
        or not isinstance(document.get("units"), list)
    ):
        raise CatalogError("catálogo DPA no reconocido")
    units: list[Unit] = []
    regions: dict[str, str] = {}
    for raw in document["units"]:
        if not isinstance(raw, dict) or raw.keys() != _DPA_UNIT_KEYS:
            raise CatalogError("unidad DPA no admitida")
        validate_unit_row(raw)
        code, name, level, parent = raw["code"], raw["name"], raw["level"], raw["parent"]
        if (
            not isinstance(code, str)
            or not isinstance(name, str)
            or level not in ("province", "canton", "special")
            or raw["type"] != ("special" if level == "special" else "regular")
            or raw["selectable"] is not (level != "special")
            or not (parent is None or isinstance(parent, str))
        ):
            raise CatalogError("unidad DPA no admitida")
        units.append(Unit(code, name, level, parent, raw["type"], raw["selectable"]))
        if level == "province":
            if raw["region"] not in ("R1", "R2", "R3", "R4"):
                raise CatalogError("TC-07: provincia DPA sin región")
            regions[code] = raw["region"]
        elif raw["region"] is not None:
            raise CatalogError("TC-06: región en una unidad que no es provincia")
    catalog = Catalog(version, units, regions)
    validate_catalog(catalog)
    return catalog


def _units_v1() -> list[Unit]:
    return [
        Unit("SYN-P01", "PROVINCIA SINTÉTICA A", "province", None, "regular", True),
        Unit("SYN-P01-C01", "CANTÓN SINTÉTICA A1", "canton", "SYN-P01", "regular", True),
        Unit("SYN-P01-C02", "CANTÓN SINTÉTICA A2", "canton", "SYN-P01", "regular", True),
        Unit("SYN-P01-C03", "CANTÓN SINTÉTICA A3", "canton", "SYN-P01", "regular", True),
        Unit("SYN-P02", "PROVINCIA SINTÉTICA B", "province", None, "regular", True),
        Unit("SYN-P02-C01", "CANTÓN SINTÉTICA B1", "canton", "SYN-P02", "regular", True),
        Unit("SYN-P05", "PROVINCIA SINTÉTICA E", "province", None, "regular", True),
        Unit("SYN-P05-C01", "CANTÓN SINTÉTICA E1", "canton", "SYN-P05", "regular", True),
        Unit("SYN-ZND-01", "ZONA SINTÉTICA NO DELIMITADA", "special", None, "special", False),
    ]


def _aliases(version: str) -> list[Alias]:
    src = "SINTÉTICA, cabecera cantonal de ejemplo"
    return [
        Alias(version, "LOCALIDAD SINTÉTICA A1", "SYN-P01-C01", src),
        Alias(version, "LOCALIDAD SINTÉTICA A2", "SYN-P01-C02", src),
        Alias(version, "LOCALIDAD SINTÉTICA B1", "SYN-P02-C01", src),
    ]


def syn_cat_v1() -> Catalog:
    return Catalog(
        "SYN-CAT-v1",
        _units_v1(),
        {"SYN-P01": "SYN-R1", "SYN-P02": "SYN-R2", "SYN-P05": "SYN-R4"},
        _aliases("SYN-CAT-v1"),
    )


def syn_cat_v2() -> Catalog:
    """v2: SYN-P01-C02 se fusiona en SYN-P01-C01 (merge)."""
    units = [u for u in _units_v1() if u.unit_code != "SYN-P01-C02"]
    aliases = [a for a in _aliases("SYN-CAT-v2") if a.canton_code != "SYN-P01-C02"]
    return Catalog(
        "SYN-CAT-v2",
        units,
        {"SYN-P01": "SYN-R1", "SYN-P02": "SYN-R2", "SYN-P05": "SYN-R4"},
        aliases,
    )


# Correspondencias entre versiones (§2.4): se aplican en el análisis, nunca reescriben.
CORRESPONDENCES: dict[tuple[str, str], dict[str, str]] = {
    ("SYN-CAT-v1", "SYN-CAT-v2"): {"SYN-P01-C02": "SYN-P01-C01"},
}


def map_for_analysis(code: str, from_version: str, to_version: str) -> str:
    """TC-10: devuelve el código de análisis sin modificar la respuesta original."""
    return CORRESPONDENCES.get((from_version, to_version), {}).get(code, code)


_FORBIDDEN_UNIT_FIELDS = ("address", "parish", "coordinates", "lat", "lon")
ALIAS_COLUMNS = ("catalog_version", "alias_name", "canton_code", "alias_source")


def validate_catalog(cat: Catalog) -> None:
    """Aplica TC-01 a TC-07, TC-12 y TC-13 sobre una versión. Lanza CatalogError."""
    seen: set[str] = set()
    for u in cat.units:
        if not isinstance(u.unit_code, str) or not u.unit_code.strip():
            raise CatalogError("TC-01: código no textual")
        if u.unit_code in seen:
            raise CatalogError(f"TC-02: código duplicado {u.unit_code}")
        seen.add(u.unit_code)
    provinces = {u.unit_code for u in cat.units if u.level == "province"}
    for u in cat.units:
        if u.level == "canton":
            if u.parent_code not in provinces:
                raise CatalogError(f"TC-03: cantón huérfano {u.unit_code}")
            if parent_from_code(u.unit_code) != u.parent_code:
                raise CatalogError(f"TC-12: padre no derivado del código en {u.unit_code}")
        if u.level == "special":
            if u.selectable:
                raise CatalogError(f"TC-06: unidad especial seleccionable {u.unit_code}")
            if u.parent_code in provinces:
                raise CatalogError(f"TC-06/TC-13: unidad especial con padre regular {u.unit_code}")
            if u.unit_code in cat.region_mapping:
                raise CatalogError(f"TC-06: unidad especial con región {u.unit_code}")
    for p in provinces:
        if p not in cat.region_mapping:
            raise CatalogError(f"TC-07: provincia sin región {p}")
        if not any(u.parent_code == p for u in cat.units if u.level == "canton"):
            raise CatalogError(f"TC-04: provincia sin cantones {p}")


def validate_alias_projection(rows: list[dict[str, str]], cat: Catalog) -> None:
    """TC-11: la proyección de alias solo tiene cuatro columnas y cantones regulares."""
    for row in rows:
        if tuple(sorted(row)) != tuple(sorted(ALIAS_COLUMNS)):
            raise CatalogError("TC-11: columnas no admitidas en la proyección de alias")
        u = cat.unit(row["canton_code"])
        if not u or u.level != "canton" or u.unit_type != "regular":
            raise CatalogError("TC-11: alias de una unidad no regular")


def validate_unit_row(row: dict[str, str]) -> None:
    """TC-09: ninguna dirección, parroquia ni coordenada en el catálogo."""
    for key in row:
        if any(f in key.lower() for f in _FORBIDDEN_UNIT_FIELDS):
            raise CatalogError(f"TC-09: campo prohibido {key}")


def normalize(text: str) -> str:
    """Normalización solo para buscar: mayúsculas, tildes y espacios (§2.6)."""
    decomposed = unicodedata.normalize("NFD", text)
    no_marks = "".join(c for c in decomposed if not unicodedata.combining(c))
    return " ".join(no_marks.upper().split())


def search_cantons(cat: Catalog, province: str, query: str) -> list[str]:
    """Ayuda de búsqueda de Q3: solo cantones regulares de la provincia elegida.

    Devuelve códigos de cantón. La consulta y el alias nunca se almacenan.
    """
    if not cat.is_regular_province(province):
        return []
    q = normalize(query)
    if not q:
        return []
    found: list[str] = []
    for u in cat.cantons_of(province):
        if q in normalize(u.official_name):
            found.append(u.unit_code)
    for a in cat.aliases:
        if a.canton_code in found or not cat.is_canton_of(a.canton_code, province):
            continue
        if q in normalize(a.alias_name):
            found.append(a.canton_code)
    return sorted(found)


def derive_region(cat: Catalog, v02: object) -> str:
    """Derivación de V01 (especificación §4). Sin región por defecto."""
    if v02 == MULTI_PROVINCE:
        return REGION_MULTI
    if v02 == SPECIAL_OR_UNDETERMINED:
        return REGION_UNKNOWN
    if isinstance(v02, str) and cat.is_regular_province(v02):
        return cat.region_mapping[v02]
    if cat.is_special(v02):
        raise CatalogError("RL-04 (h): unidad especial en V02")
    return REGION_UNKNOWN


def structural_equivalences(cat: Catalog) -> list[tuple[str, str]]:
    """§5: región con una sola provincia; provincia con un solo cantón."""
    pairs: list[tuple[str, str]] = []
    regions: dict[str, list[str]] = {}
    for prov, reg in cat.region_mapping.items():
        regions.setdefault(reg, []).append(prov)
    for reg, provs in sorted(regions.items()):
        if len(provs) == 1:
            pairs.append((reg, provs[0]))
    for u in cat.units:
        if u.level == "province":
            cantons = [c for c in cat.units if c.level == "canton" and c.parent_code == u.unit_code]
            if len(cantons) == 1:
                pairs.append((u.unit_code, cantons[0].unit_code))
    return pairs


def equivalence_classes(pairs: list[tuple[str, str]]) -> list[frozenset[str]]:
    """Cierre transitivo: niveles equivalentes forman una sola celda geográfica."""
    parent: dict[str, str] = {}

    def find(x: str) -> str:
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for a, b in pairs:
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra
    groups: dict[str, set[str]] = {}
    for x in list(parent):
        groups.setdefault(find(x), set()).add(x)
    return sorted((frozenset(g) for g in groups.values()), key=lambda g: sorted(g))


def register_source_discrepancy(cat: Catalog, unit: str, sources: list[str]) -> None:
    """TC-13: se registra la discrepancia con su procedencia literal; no se reasigna nada."""
    cat.discrepancies.append(f"{unit}: " + " | ".join(sources))
