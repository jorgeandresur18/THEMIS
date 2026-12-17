"""Contrasta el dominio portado de HER-04 con el oráculo intacto de MNE-08."""

from __future__ import annotations

import json
import sys
from collections.abc import Callable, Mapping
from dataclasses import replace
from pathlib import Path
from typing import TYPE_CHECKING

ROOT = Path(__file__).resolve().parents[1]
if not TYPE_CHECKING:
    sys.path[:0] = [str(ROOT / "apps/api/src"), str(ROOT / "research/mnemosyne")]

from mnemosyne_synth import catalog as oracle_catalog
from mnemosyne_synth import instrument as oracle_instrument
from mnemosyne_synth import rules as oracle_rules
from mnemosyne_synth.generator import generate

from themis.research.domain import catalog, instrument, rules
from themis.research.lifecycle.anchors import StoredVersion, verify_anchors


def outcome(
    validate: Callable[[Mapping[str, object]], None],
    row: Mapping[str, object],
) -> str | None:
    try:
        validate(row)
    except (oracle_rules.Rejection, rules.Rejection) as error:
        return error.rule
    return None


def main() -> None:
    reference_catalog = oracle_catalog.syn_cat_v1()
    reference_registry = oracle_instrument.default_registry()
    ported_catalog = catalog.syn_cat_v1()
    ported_registry = instrument.default_registry()
    dataset = generate(20261216, 500, reference_catalog)
    golden = "276e217c224fcaf1b492d7808aca4cd9e437f35876fca198de50f04e0330aa49"
    if len(dataset.records) != 433 or dataset.manifest["records_sha256"] != golden:
        raise ValueError("El lote de referencia no coincide")
    for row in dataset.records:
        rules.validate_record(row, ported_catalog, ported_registry)

    def reference(row: Mapping[str, object]) -> None:
        oracle_rules.validate_record(row, reference_catalog, reference_registry)

    def ported(row: Mapping[str, object]) -> None:
        rules.validate_record(row, ported_catalog, ported_registry)

    changes = (
        {"K02": "no-synthetic-prefix"},
        {"M01a": "SYN-INSTR-S0-v0.1"},
        {"M01b": "SYN-CONS-Z"},
        {"M02": "2026-12-17"},
        {"V14_01": "receives"},
        {"V08": "SYN-unknown-code"},
        {"V13": []},
        {"SYN-extra": "SYN-value"},
    )
    for change in changes:
        mutated = {**dataset.records[0], **change}
        expected = outcome(reference, mutated)
        if expected is None or outcome(ported, mutated) != expected:
            raise ValueError("Una variante mutada no reproduce el veredicto del oráculo")

    manifest = json.loads((ROOT / "docs/HERMES-RESEARCH-ANCHORS.json").read_text(encoding="utf-8"))
    expected_anchors = {
        version: (record["algorithm"], record["sha256"]) for version, record in manifest.items()
    }
    versions = {}
    for version in expected_anchors:
        entry = ported_registry[version]
        items = instrument.ITEMS if not entry.retired else instrument.s0_v01_items()
        dictionary = (
            instrument.DICTIONARY_VERSION if entry.fingerprint_algorithm == instrument.FP_V2 else None
        )
        payload = instrument.canonical_instrument_payload(
            items,
            version=version,
            catalog=entry.catalog_version,
            dictionary=dictionary,
            algorithm=entry.fingerprint_algorithm,
        )
        versions[version] = StoredVersion(entry.fingerprint_algorithm, entry.fingerprint, payload)
    verify_anchors(expected_anchors, versions)

    current = instrument.INSTRUMENT_VERSION
    damaged = {**versions, current: replace(versions[current], canonical_payload=b"SYN-invalid")}
    try:
        verify_anchors(expected_anchors, damaged)
    except ValueError:
        print("HER-04: 433 filas, 8 mutaciones, 2 huellas y 1 alteración detectada")
    else:
        raise ValueError("El anclaje aceptó una carga alterada")


if __name__ == "__main__":
    main()
