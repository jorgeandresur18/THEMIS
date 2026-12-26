"""Read and validate the externally pinned R0/S0 inventory."""

from __future__ import annotations

import json
import re
from pathlib import Path

from ..domain.instrument import FP_V2, Item, canonical_instrument_payload, instrument_from_payload
from ..domain.inventory import Artifact, inventory_for
from ..domain.profile import SYNTHETIC, DatasetProfile
from ..domain.rules import require_supported_items
from .anchors import StoredVersion, verify_anchors

# Test-only instruments (HER-04 resumption checks) live in their own namespace, are defined
# in a separate fixture and pinned in a separate anchor file. They never replace, overlap or
# extend the scientific inventory with anything other than an additional instrument.
TEST_INSTRUMENT_CODE = re.compile(r"SYN-INSTR-x-[a-z0-9-]{1,48}", re.ASCII)


def _read_json(path: Path) -> object:
    return json.loads(path.read_bytes(), object_pairs_hook=_unique_keys)


def _read_anchors(path: Path) -> dict[str, tuple[str, str]]:
    rows = _read_json(path)
    if not isinstance(rows, dict):
        raise ValueError("Se esperaba un inventario por código")
    expected = {}
    for key, row in rows.items():
        if not isinstance(row, dict) or row.keys() != {"algorithm", "sha256"}:
            raise ValueError("Campos de anclaje incompatibles")
        expected[key] = (row["algorithm"], row["sha256"])
    return expected


def _test_artifacts(path: Path, scientific: tuple[Artifact, ...]) -> tuple[Artifact, ...]:
    rows = _read_json(path)
    if not isinstance(rows, list) or not rows:
        raise ValueError("Inventario de prueba incompatible")
    known = {a.code: a for a in scientific if a.kind != "algorithm"}
    artifacts = []
    for row in rows:
        if not isinstance(row, dict) or row.keys() != {
            "code",
            "dictionary",
            "catalog",
            "consents",
            "items",
        }:
            raise ValueError("Campos del instrumento de prueba incompatibles")
        code, dictionary, catalog = row["code"], row["dictionary"], row["catalog"]
        consents, raw_items = row["consents"], row["items"]
        if (
            not isinstance(code, str)
            or not TEST_INSTRUMENT_CODE.fullmatch(code)
            or not isinstance(dictionary, str)
            or getattr(known.get(dictionary), "kind", None) != "dictionary"
            or getattr(known.get(dictionary), "retired", True)
            or not isinstance(catalog, str)
            or getattr(known.get(catalog), "kind", None) != "catalog"
            or not isinstance(consents, list)
            or not consents
            or any(getattr(known.get(c), "kind", None) != "consent" for c in consents)
            or not isinstance(raw_items, list)
        ):
            raise ValueError("Instrumento de prueba fuera de su espacio o con referencias ajenas")
        items = tuple(Item(i[0], i[1], tuple(i[2]), frozenset(i[3]), i[4], i[5]) for i in raw_items)
        payload = canonical_instrument_payload(
            items, version=code, catalog=catalog, dictionary=dictionary, algorithm=FP_V2
        )
        artifacts.append(
            Artifact(code, "instrument", FP_V2, payload, dictionary, catalog, tuple(consents))
        )
    return tuple(artifacts)


def load_inventory_manifest(
    path: Path,
    *,
    test_anchors: Path | None = None,
    test_inventory: Path | None = None,
    profile: DatasetProfile = SYNTHETIC,
) -> tuple[dict[str, tuple[str, str]], tuple[Artifact, ...]]:
    """Return the pinned anchors and the matching inventory.

    Optional test instruments require both their definition and their independent anchors;
    every anchor must match the reproduced payload exactly, as for the scientific inventory.
    """
    if profile.real and test_anchors is not None:
        raise ValueError("Los instrumentos de prueba solo existen en el perfil sintético")
    if (test_anchors is None) != (test_inventory is None):
        raise ValueError("El instrumento de prueba requiere definición y anclajes propios")
    try:
        expected = _read_anchors(path)
        # ADR-0033: each dataset profile has its own inventory and its own anchor file.
        artifacts = inventory_for(profile)
        if test_anchors is not None and test_inventory is not None:
            extra_expected = _read_anchors(test_anchors)
            extra = _test_artifacts(test_inventory, artifacts)
            if expected.keys() & extra_expected.keys() or any(
                not TEST_INSTRUMENT_CODE.fullmatch(key) for key in extra_expected
            ):
                raise ValueError("Anclajes de prueba fuera de su espacio")
            expected = {**expected, **extra_expected}
            artifacts = (*artifacts, *extra)
    except (ValueError, TypeError, IndexError, OSError, RecursionError):
        raise ValueError("Manifiesto de inventario ilegible o inválido") from None
    verify_anchors(
        expected, {a.key: StoredVersion(a.algorithm, a.digest, a.payload) for a in artifacts}
    )
    # R-AC19-01: an active version whose rules the validator cannot represent is refused
    # explicitly here, so the startup gate never opens with it (UnsupportedInstrument).
    for artifact in artifacts:
        if artifact.kind == "instrument" and not artifact.retired:
            parsed = instrument_from_payload(artifact.payload, algorithm=artifact.algorithm)
            require_supported_items(parsed.items)
    return expected, artifacts


def _unique_keys(pairs: list[tuple[str, object]]) -> dict[str, object]:
    values = dict(pairs)
    if len(values) != len(pairs):
        raise ValueError("Claves duplicadas en el inventario")
    return values
