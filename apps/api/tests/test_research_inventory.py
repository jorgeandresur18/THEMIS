from __future__ import annotations

import unittest
from pathlib import Path

from themis.research.domain.instrument import (
    INSTRUMENT_VERSION,
    PINNED_FINGERPRINT,
    V01_FINGERPRINT,
)
from themis.research.domain.inventory import HISTORICAL_INSTRUMENT, retired_scientific_codes
from themis.research.lifecycle.inventory_manifest import load_inventory_manifest


class ScientificInventoryTest(unittest.TestCase):
    def test_complete_inventory_keeps_both_oracle_fingerprints(self) -> None:
        manifest = Path(__file__).resolve().parents[3] / "docs/HERMES-RESEARCH-ANCHORS.json"
        pinned, artifacts = load_inventory_manifest(manifest)
        self.assertEqual(len(artifacts), 8)
        self.assertEqual(pinned[HISTORICAL_INSTRUMENT][1], V01_FINGERPRINT)
        self.assertEqual(pinned[INSTRUMENT_VERSION][1], PINNED_FINGERPRINT)
        self.assertEqual(
            [(item.code, item.retired) for item in artifacts if item.kind == "instrument"],
            [(HISTORICAL_INSTRUMENT, True), (INSTRUMENT_VERSION, False)],
        )
        self.assertEqual({item[2] for item in retired_scientific_codes()}, {INSTRUMENT_VERSION})
