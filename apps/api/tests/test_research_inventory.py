from __future__ import annotations

import unittest
from pathlib import Path

from themis.research.domain.instrument import (
    INSTRUMENT_VERSION,
    PINNED_FINGERPRINT,
    S1_INSTRUMENT_VERSION,
    S1_PINNED_FINGERPRINT,
    S1_V02_INSTRUMENT_VERSION,
    S1_V02_PINNED_FINGERPRINT,
    S1_V03_INSTRUMENT_VERSION,
    S1_V03_PINNED_FINGERPRINT,
    S1_V04_INSTRUMENT_VERSION,
    S1_V04_PINNED_FINGERPRINT,
    V01_FINGERPRINT,
)
from themis.research.domain.inventory import HISTORICAL_INSTRUMENT, retired_scientific_codes
from themis.research.lifecycle.inventory_manifest import load_inventory_manifest


class ScientificInventoryTest(unittest.TestCase):
    def test_complete_inventory_keeps_both_oracle_fingerprints(self) -> None:
        manifest = Path(__file__).resolve().parents[3] / "docs/HERMES-RESEARCH-ANCHORS.json"
        pinned, artifacts = load_inventory_manifest(manifest)
        self.assertEqual(len(artifacts), 16)  # 029: DPA and S1 v0.2; 030: S1 v0.3; 035: S1 v0.4
        self.assertEqual(pinned[HISTORICAL_INSTRUMENT][1], V01_FINGERPRINT)
        self.assertEqual(pinned[INSTRUMENT_VERSION][1], PINNED_FINGERPRINT)
        self.assertEqual(pinned[S1_INSTRUMENT_VERSION][1], S1_PINNED_FINGERPRINT)  # HER-10b
        self.assertEqual(pinned[S1_V02_INSTRUMENT_VERSION][1], S1_V02_PINNED_FINGERPRINT)
        self.assertEqual(pinned[S1_V03_INSTRUMENT_VERSION][1], S1_V03_PINNED_FINGERPRINT)
        self.assertEqual(pinned[S1_V04_INSTRUMENT_VERSION][1], S1_V04_PINNED_FINGERPRINT)
        self.assertEqual(
            [(item.code, item.retired) for item in artifacts if item.kind == "instrument"],
            [
                (HISTORICAL_INSTRUMENT, True),
                (INSTRUMENT_VERSION, False),
                (S1_INSTRUMENT_VERSION, False),
                (S1_V02_INSTRUMENT_VERSION, False),
                (S1_V03_INSTRUMENT_VERSION, False),
                (S1_V04_INSTRUMENT_VERSION, False),
            ],
        )
        self.assertEqual({item[2] for item in retired_scientific_codes()}, {INSTRUMENT_VERSION})
