"""Read and validate the externally pinned R0/S0 inventory."""

from __future__ import annotations

import json
from pathlib import Path

from ..domain.inventory import Artifact, scientific_inventory
from .anchors import StoredVersion, verify_anchors


def load_inventory_manifest(path: Path) -> tuple[dict[str, tuple[str, str]], tuple[Artifact, ...]]:
    try:
        rows = json.loads(path.read_bytes(), object_pairs_hook=_unique_keys)
        if not isinstance(rows, dict):
            raise ValueError("Se esperaba un inventario por código")
        expected = {}
        for key, row in rows.items():
            if not isinstance(row, dict) or row.keys() != {"algorithm", "sha256"}:
                raise ValueError("Campos de anclaje incompatibles")
            expected[key] = (row["algorithm"], row["sha256"])
    except (ValueError, OSError, RecursionError):
        raise ValueError("Manifiesto de inventario ilegible o inválido") from None
    artifacts = scientific_inventory()
    verify_anchors(
        expected, {a.key: StoredVersion(a.algorithm, a.digest, a.payload) for a in artifacts}
    )
    return expected, artifacts


def _unique_keys(pairs: list[tuple[str, object]]) -> dict[str, object]:
    values = dict(pairs)
    if len(values) != len(pairs):
        raise ValueError("Claves duplicadas en el inventario")
    return values
