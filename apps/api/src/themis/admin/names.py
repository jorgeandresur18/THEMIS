"""Names of the catalogue codes for the panel and its microdata export (053, 056, 057).

Read from the custody files mounted read-only (DPA 2026 and CIUO 08). A missing or unexpected
file gives no names: the codes are shown as they are.
"""

from __future__ import annotations

import json
from pathlib import Path

from themis.research.domain.catalog import catalog_from_dpa
from themis.research.microdata.dataset import Names


def _dpa(path: Path | None, level: str) -> dict[str, str]:
    if path is None:
        return {}
    try:
        catalog = catalog_from_dpa(path.read_bytes(), "SYN-CAT-DPA2026")
    except (OSError, ValueError):
        return {}
    return {u.unit_code: u.official_name for u in catalog.units if u.level == level}


def province_names(path: Path | None) -> dict[str, str]:
    """Province names from the DPA 2026 custody file, if mounted; codes otherwise."""
    return _dpa(path, "province")


def canton_names(path: Path | None) -> dict[str, str]:
    """057: canton names of the same file, for the microdata view and dictionary only."""
    return _dpa(path, "canton")


def occupation_names(path: Path | None) -> dict[str, str]:
    """056: names of the CIUO 08 sub-major groups from the custody file (format THEMIS-CIUO v1),
    keyed by the stored code ``ciuo_XX``; an absent or unexpected file gives no names."""
    if path is None:
        return {}
    try:
        doc = json.loads(path.read_bytes())
    except (OSError, ValueError):
        return {}
    if not isinstance(doc, dict) or doc.get("format") != "THEMIS-CIUO v1":
        return {}
    names: dict[str, str] = {}
    for group in doc.get("groups") or ():
        if isinstance(group, dict):
            code, name = group.get("code"), group.get("name")
            if isinstance(code, str) and isinstance(name, str):
                key = code if code.startswith("ciuo_") else f"ciuo_{code}"
                names[key] = f"{key.removeprefix('ciuo_')} · {name}"
    return names


def catalogue_names(dpa: Path | None, ciuo: Path | None) -> Names:
    return Names(province_names(dpa), canton_names(dpa), occupation_names(ciuo))
