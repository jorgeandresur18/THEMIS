from __future__ import annotations

import json
import tempfile
import unittest
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from types import SimpleNamespace
from typing import Any, cast

from sqlalchemy import Engine

from themis.research.domain.instrument import (
    FP_V1,
    FP_V2,
    INSTRUMENT_VERSION,
    ITEMS,
    instrument_from_payload,
)
from themis.research.domain.inventory import Artifact, scientific_inventory
from themis.research.lifecycle.inventory_manifest import load_inventory_manifest
from themis.research.storage.versions import AnchoredVersions

ROOT = Path(__file__).resolve().parents[3]
ANCHORS = ROOT / "docs/HERMES-RESEARCH-ANCHORS.json"
TEST_ANCHORS = ROOT / "scripts/research/fixtures/syn-test-anchors.json"
TEST_INVENTORY = ROOT / "scripts/research/fixtures/syn-test-instrument.json"
TEST_CODE = "SYN-INSTR-x-resume"


class FakeEngine:
    """Serves rows of ``instrument.approved_versions`` from a dict, counting queries."""

    def __init__(self, rows: dict[str, Artifact]) -> None:
        self.rows = rows
        self.queries = 0

    @contextmanager
    def connect(self) -> Iterator[Any]:
        def execute(_: object, params: dict[str, str]) -> Any:
            self.queries += 1
            a = self.rows.get(params["code"])
            row = (
                None
                if a is None
                else SimpleNamespace(
                    code=a.code,
                    kind=a.kind,
                    algorithm=a.algorithm,
                    canonical_payload=a.payload,
                    fingerprint=a.digest,
                    dictionary_code=a.dictionary,
                    catalog_code=a.catalog,
                )
            )
            return SimpleNamespace(one_or_none=lambda: row)

        yield SimpleNamespace(execute=execute)


def full_inventory() -> tuple[dict[str, tuple[str, str]], tuple[Artifact, ...]]:
    return load_inventory_manifest(
        ANCHORS, test_anchors=TEST_ANCHORS, test_inventory=TEST_INVENTORY
    )


def resolver(rows: dict[str, Artifact], pinned: dict[str, tuple[str, str]]) -> AnchoredVersions:
    return AnchoredVersions(cast(Engine, FakeEngine(rows)), pinned)


class PayloadTest(unittest.TestCase):
    def test_scientific_payloads_round_trip(self) -> None:
        for artifact in scientific_inventory():
            if artifact.kind == "instrument":
                parsed = instrument_from_payload(artifact.payload, algorithm=artifact.algorithm)
                self.assertEqual(parsed.version, artifact.code)
        current = instrument_from_payload(
            next(a for a in scientific_inventory() if a.code == INSTRUMENT_VERSION).payload,
            algorithm=FP_V2,
        )
        self.assertEqual(current.items, ITEMS)

    def test_non_canonical_or_foreign_payload_is_refused(self) -> None:
        payload = next(a for a in scientific_inventory() if a.code == INSTRUMENT_VERSION).payload
        data = json.loads(payload)
        for bad in (
            payload + b" ",
            json.dumps(data, sort_keys=True).encode(),  # non-compact separators
            json.dumps({**data, "extra": 1}, sort_keys=True, separators=(",", ":")).encode(),
            b"[]",
        ):
            with self.subTest(bad=bad[:20]), self.assertRaises(ValueError):
                instrument_from_payload(bad, algorithm=FP_V2)
        with self.assertRaises(ValueError):  # FP-1 payload has no dictionary key
            instrument_from_payload(payload, algorithm=FP_V1)


class TestInventoryTest(unittest.TestCase):
    def test_second_instrument_is_pinned_independently(self) -> None:
        pinned, artifacts = full_inventory()
        # 16 pinned (029: DPA, S1 v0.2; 030: S1 v0.3; 035: S1 v0.4) + 1 test instrument.
        self.assertEqual(len(artifacts), 17)
        self.assertEqual(pinned[TEST_CODE][0], FP_V2)
        test = artifacts[-1]
        self.assertEqual((test.code, test.retired), (TEST_CODE, False))
        self.assertNotEqual(test.digest, pinned[INSTRUMENT_VERSION][1])

    def test_test_extension_cannot_weaken_the_inventory(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = json.loads(TEST_ANCHORS.read_text())
            definition = json.loads(TEST_INVENTORY.read_text())
            cases = {
                "altered anchor": (
                    {TEST_CODE: {**base[TEST_CODE], "sha256": "0" * 64}},
                    definition,
                ),
                "outside namespace": (
                    {"SYN-INSTR-S0-v0.9": base[TEST_CODE]},
                    [{**definition[0], "code": "SYN-INSTR-S0-v0.9"}],
                ),
                "overrides scientific": ({**base, INSTRUMENT_VERSION: base[TEST_CODE]}, definition),
                "draft reference": (base, [{**definition[0], "consents": ["SYN-CONSENT-x"]}]),
                "altered definition": (
                    base,
                    [{**definition[0], "items": definition[0]["items"][1:]}],
                ),
            }
            for name, (anchors, inventory) in cases.items():
                a, i = Path(tmp, f"{name}-a.json"), Path(tmp, f"{name}-i.json")
                a.write_text(json.dumps(anchors))
                i.write_text(json.dumps(inventory))
                with self.subTest(name), self.assertRaises(ValueError):
                    load_inventory_manifest(ANCHORS, test_anchors=a, test_inventory=i)
        with self.assertRaises(ValueError):
            load_inventory_manifest(ANCHORS, test_anchors=TEST_ANCHORS)


class ResolverTest(unittest.TestCase):
    def setUp(self) -> None:
        self.pinned, artifacts = full_inventory()
        self.rows = {a.code: a for a in artifacts if a.kind == "instrument" and not a.retired}

    def test_approved_and_anchored_versions_resolve_with_their_own_items(self) -> None:
        versions = resolver(self.rows, self.pinned)
        current = versions.resolve(INSTRUMENT_VERSION)
        second = versions.resolve(TEST_CODE)
        assert current is not None and second is not None
        self.assertNotIn("hybrid_site", current.items["V17"].codes)
        self.assertIn("hybrid_site", second.items["V17"].codes)
        self.assertEqual(second.entry.fingerprint, self.pinned[TEST_CODE][1])

    def test_unanchored_unknown_retired_or_draft_versions_do_not_resolve(self) -> None:
        scientific_only = {k: v for k, v in self.pinned.items() if k != TEST_CODE}
        engine = FakeEngine(self.rows)
        versions = AnchoredVersions(cast(Engine, engine), scientific_only)
        self.assertIsNone(versions.resolve(TEST_CODE))  # approved but not anchored
        self.assertIsNone(versions.resolve("SYN-INSTR-unknown"))
        self.assertIsNone(versions.resolve(None))
        self.assertIsNone(versions.resolve("algorithm:SYN-FP-2"))
        self.assertEqual(engine.queries, 0)
        # Pinned but absent from approved_versions: retired (v0.1) or never approved.
        self.assertIsNone(resolver(self.rows, self.pinned).resolve("SYN-INSTR-S0-v0.1"))
        self.assertIsNone(resolver({}, self.pinned).resolve(TEST_CODE))

    def test_stored_content_must_match_the_pinned_anchor(self) -> None:
        stored = self.rows[TEST_CODE]
        for name, row in {
            "payload": Artifact(
                stored.code,
                "instrument",
                FP_V2,
                stored.payload + b" ",
                stored.dictionary,
                stored.catalog,
                stored.consents,
            ),
            "algorithm": Artifact(
                stored.code,
                "instrument",
                FP_V1,
                stored.payload,
                stored.dictionary,
                stored.catalog,
                stored.consents,
            ),
            "kind": Artifact(stored.code, "dictionary", FP_V2, stored.payload),
            "reference": Artifact(
                stored.code,
                "instrument",
                FP_V2,
                stored.payload,
                "SYN-DICT-v0.1",
                stored.catalog,
                stored.consents,
            ),
        }.items():
            with self.subTest(name):
                self.assertIsNone(resolver({TEST_CODE: row}, self.pinned).resolve(TEST_CODE))
