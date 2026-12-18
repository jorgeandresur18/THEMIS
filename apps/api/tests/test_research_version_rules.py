"""R-AC19-01: per-version validation never falls back to S0 v0.2 (024-C.16.1).

V13 codes and exclusivity come from the approved and anchored version; versions whose
presentation, skip, territorial or multiple-choice structure the validator cannot represent
are refused explicitly (resolver, validator and startup inventory). Synthetic data only.
"""

from __future__ import annotations

import hashlib
import json
import tempfile
import unittest
from collections.abc import Callable, Mapping
from dataclasses import replace
from pathlib import Path

from test_research_submissions import RecordingStorage
from test_research_versions import ANCHORS, TEST_ANCHORS, TEST_INVENTORY, full_inventory, resolver

from themis.research.domain.catalog import syn_cat_v1
from themis.research.domain.instrument import (
    CATALOG_VERSION,
    CONSENT_VERSION,
    DICTIONARY_VERSION,
    FP_V2,
    INSTRUMENT_VERSION,
    ITEM_BY_VAR,
    ITEMS,
    SE,
    Item,
    canonical_instrument_payload,
    default_registry,
)
from themis.research.domain.inventory import Artifact
from themis.research.domain.rules import (
    Rejection,
    UnsupportedInstrument,
    require_supported_items,
    validate_record,
)
from themis.research.lifecycle.inventory_manifest import load_inventory_manifest
from themis.research.storage.submissions import submit

Mutation = Callable[[Item], Item | None]
CATALOG = syn_cat_v1()


def codes(variable: str, new: tuple[str, ...]) -> Mutation:
    return lambda i: replace(i, codes=new) if i.variable == variable else i


def flag(variable: str, **changes: object) -> Mutation:
    return lambda i: replace(i, **changes) if i.variable == variable else i  # type: ignore[arg-type]


def drop(variable: str) -> Mutation:
    return lambda i: None if i.variable == variable else i


V13 = ITEM_BY_VAR["V13"].codes
WITHOUT_CODE = codes("V13", tuple(c for c in V13 if c != "other_unexplained"))
WITH_CODE = codes("V13", (*V13[:-1], "shared_cost", V13[-1]))
WITHOUT_NONE = codes("V13", tuple(c for c in V13 if c != "none"))


def items_of(mutation: Mutation, extra: tuple[Item, ...] = ()) -> tuple[Item, ...]:
    return (*(m for m in (mutation(i) for i in ITEMS) if m is not None), *extra)


def artifact(code: str, items: tuple[Item, ...]) -> Artifact:
    payload = canonical_instrument_payload(
        items, version=code, catalog=CATALOG_VERSION, dictionary=DICTIONARY_VERSION, algorithm=FP_V2
    )
    return Artifact(
        code, "instrument", FP_V2, payload, DICTIONARY_VERSION, CATALOG_VERSION, (CONSENT_VERSION,)
    )


def answers(items: tuple[Item, ...] | Mapping[str, Item], **values: object) -> dict[str, object]:
    variables = items.keys() if isinstance(items, Mapping) else [i.variable for i in items]
    row: dict[str, object] = dict.fromkeys(variables, "AB")
    row.update(V16=SE, V06b=SE, V06c=SE)
    row.update(values)
    return row


# Structures the validator cannot represent; each must be refused, never degraded.
UNSUPPORTED: dict[str, Mutation] = {
    "multiple choice outside V13": flag("V04", multi=True),
    "V13 as single choice": flag("V13", multi=False),
    "territorial flag outside V02/V16": flag("V10", territorial=True),
    "V02 without territorial semantics": flag("V02", territorial=False),
    "V02 special code changed": codes("V02", ("multi_province", "SYN-special")),
    "V16 with listed codes": codes("V16", ("canton_x",)),
    "skip state on a non-skip variable": flag("V10", states=frozenset({"NS", "AB", SE})),
    "skip target without skip state": flag("V06b", states=frozenset({"NS", "PNR", "OM", "AB"})),
    "V17 code referenced by V16 removed": codes("V17", ("SYN-site", "remote", "itinerant")),
    "V17 code referenced by RL-04 (f) removed": codes(
        "V17", ("fixed_site", "remote", "no_fixed_site")
    ),
    "V06a code referenced by V06b/V06c removed": codes("V06a", ("si", "no")),
    "skip target removed": drop("V06c"),
    "presentation source removed": drop("V17"),
    "retired code reused": codes("V14_01", ("included", "receives")),
    "reserved state as code": codes("V04", ("other", "NS")),
    "repeated code": codes("V03", ("act_g01", "act_g01")),
}


class V13VersionTest(unittest.TestCase):
    """Direct validator checks with the items of each synthetic version."""

    def check(self, items: tuple[Item, ...], value: object) -> str | None:
        spec = {i.variable: i for i in items}
        code = "SYN-INSTR-x-probe"
        registry = {code: replace(default_registry()[INSTRUMENT_VERSION], instrument_version=code)}
        row = {
            **answers(spec, V13=value),
            "M01a": code,
            "M01b": CONSENT_VERSION,
            "K01": "SYN-K01",
            "K02": "SYN-K02",
        }
        try:
            validate_record(row, CATALOG, registry, items=spec)
        except Rejection as error:
            return error.rule
        return None

    def test_removed_code_is_not_admitted(self) -> None:
        items = items_of(WITHOUT_CODE)
        self.assertEqual(self.check(items, ["other_unexplained"]), "RL-04 (a)")
        self.assertEqual(self.check(items, ["ss_contribution", "other_unexplained"]), "RL-04 (a)")
        self.assertIsNone(self.check(items, ["ss_contribution", "other_explained"]))
        self.assertIsNone(self.check(items, ["none"]))

    def test_added_code_is_admitted_with_its_constraints(self) -> None:
        items = items_of(WITH_CODE)
        self.assertIsNone(self.check(items, ["shared_cost"]))
        self.assertIsNone(self.check(items, ["shared_cost", "ss_contribution"]))
        self.assertEqual(self.check(items, ["shared_cost", "none"]), "RL-04 (d)")
        self.assertEqual(self.check(items, ["shared_cost", "AB"]), "RL-04 (d)")
        self.assertEqual(self.check(items, ["shared_cost", "shared_cost"]), "RL-04 (d)")
        # S0 v0.2 does not list it: the new code depends only on the version that lists it.
        self.assertEqual(self.check(ITEMS, ["shared_cost"]), "RL-04 (a)")

    def test_exclusive_code_applies_only_if_the_version_lists_it(self) -> None:
        items = items_of(WITHOUT_NONE)
        self.assertEqual(self.check(items, ["none"]), "RL-04 (a)")
        self.assertEqual(self.check(items, ["none", "ss_contribution"]), "RL-04 (a)")
        self.assertIsNone(self.check(items, ["ss_contribution", "other_unexplained"]))
        self.assertEqual(self.check(items, ["AB", "ss_contribution"]), "RL-04 (d)")

    def test_s0_v02_items_reproduce_the_default_validation(self) -> None:
        """The per-version path with S0 v0.2 items equals the historical (oracle) path."""
        registry = default_registry()
        for value in (
            ["ss_contribution"],
            ["ss_contribution", "other_explained", "other_unexplained"],
            ["none"],
            ["none", "ss_contribution"],
            ["AB"],
            ["AB", "none"],
            ["shared_cost"],
            [],
            "none",
            "AB",
            "NA",
            ["ss_contribution", "ss_contribution"],
            [1],
        ):
            row = {
                **answers(ITEMS, V13=value),
                "M01a": INSTRUMENT_VERSION,
                "M01b": CONSENT_VERSION,
                "K01": "SYN-K01",
                "K02": "SYN-K02",
            }
            outcomes: list[str | None] = []
            for spec in (None, ITEM_BY_VAR):
                try:
                    validate_record(row, CATALOG, registry, items=spec)
                    outcomes.append(None)
                except Rejection as error:
                    outcomes.append(error.rule)
            with self.subTest(value=value):
                self.assertEqual(outcomes[0], outcomes[1])


class MappingCoherenceTest(unittest.TestCase):
    """O-B (HER-04 closure §7): the items mapping must be keyed by each item's variable."""

    def row(self, spec: Mapping[str, Item]) -> dict[str, object]:
        return {
            **answers(ITEMS),
            "M01a": INSTRUMENT_VERSION,
            "M01b": CONSENT_VERSION,
            "K01": "SYN-K01",
            "K02": "SYN-K02",
        }

    def test_mismatched_keys_are_refused(self) -> None:
        swapped = dict(ITEM_BY_VAR)
        swapped["V10"], swapped["V11"] = ITEM_BY_VAR["V11"], ITEM_BY_VAR["V10"]
        renamed = {("V99" if k == "V09" else k): v for k, v in ITEM_BY_VAR.items()}
        for spec in (swapped, renamed):
            with self.assertRaises(Rejection) as raised:
                validate_record(self.row(spec), CATALOG, default_registry(), items=spec)
            self.assertEqual(raised.exception.rule, "RL-03")

    def test_coherent_mapping_still_validates(self) -> None:
        spec = dict(ITEM_BY_VAR)
        validate_record(self.row(spec), CATALOG, default_registry(), items=spec)


class SupportedStructureTest(unittest.TestCase):
    def test_representable_versions_are_supported(self) -> None:
        extra = (Item("Q99", "V99", ("a", "b"), frozenset({"NS", "AB"})),)
        for name, items in {
            "S0 v0.2": ITEMS,
            "V13 code removed": items_of(WITHOUT_CODE),
            "V13 code added": items_of(WITH_CODE),
            "V13 without exclusive code": items_of(WITHOUT_NONE),
            "V17 code added": items_of(codes("V17", (*ITEM_BY_VAR["V17"].codes, "hybrid_site"))),
            "ordinary code removed": items_of(codes("V04", ITEM_BY_VAR["V04"].codes[:-1])),
            "ordinary variable added": items_of(lambda i: i, extra),
            "ordinary variable removed": items_of(drop("V09")),
        }.items():
            with self.subTest(name):
                require_supported_items(items)

    def test_unrepresentable_versions_are_refused_by_the_validator(self) -> None:
        for name, mutation in UNSUPPORTED.items():
            items = items_of(mutation)
            with self.subTest(name):
                with self.assertRaises(UnsupportedInstrument):
                    require_supported_items(items)
                spec = {i.variable: i for i in items}
                row = {
                    **answers(spec),
                    "M01a": INSTRUMENT_VERSION,
                    "M01b": CONSENT_VERSION,
                    "K01": "SYN-K01",
                    "K02": "SYN-K02",
                }
                with self.assertRaises(Rejection) as raised:
                    validate_record(row, CATALOG, default_registry(), items=spec)
                self.assertEqual(raised.exception.rule, "RL-03")


class ResolutionAndAdmissionTest(unittest.TestCase):
    """Through the resolver and submit(), as the operational path will use them."""

    def setUp(self) -> None:
        pinned, artifacts = full_inventory()
        self.rows = {a.code: a for a in artifacts if a.kind == "instrument" and not a.retired}
        self.pinned = dict(pinned)
        self.storage = RecordingStorage()
        for code, items in {
            "SYN-INSTR-x-v13-drop": items_of(WITHOUT_CODE),
            "SYN-INSTR-x-v13-add": items_of(WITH_CODE),
            **{f"SYN-INSTR-x-u{n}": items_of(m) for n, m in enumerate(UNSUPPORTED.values())},
        }.items():
            row = artifact(code, items)
            self.rows[code] = row
            self.pinned[code] = (FP_V2, row.digest)
        self.versions = resolver(self.rows, self.pinned)

    def send(self, version: str, row: dict[str, object]) -> tuple[str, object]:
        submit(
            self.storage,
            versions=self.versions,
            campaign="SYN-CAMP-test",
            k02="SYN-K02-test",
            consent_affirmed=True,
            consent_version=CONSENT_VERSION,
            instrument_version=version,
            answers=row,
        )
        route, _, stored = self.storage.calls[-1]
        return route, stored

    def test_removed_and_added_codes_follow_the_anchored_version(self) -> None:
        drop_spec = self.versions.resolve("SYN-INSTR-x-v13-drop")
        add_spec = self.versions.resolve("SYN-INSTR-x-v13-add")
        assert drop_spec is not None and add_spec is not None
        removed = answers(drop_spec.items, V13=["other_unexplained"])
        self.assertEqual(self.send("SYN-INSTR-x-v13-drop", removed), ("reject_invalid", None))
        kept = answers(drop_spec.items, V13=["ss_contribution"])
        self.assertEqual(self.send("SYN-INSTR-x-v13-drop", kept), ("admit", kept))
        added = answers(add_spec.items, V13=["shared_cost", "ss_contribution"])
        self.assertEqual(self.send("SYN-INSTR-x-v13-add", added), ("admit", added))
        exclusive = answers(add_spec.items, V13=["shared_cost", "none"])
        self.assertEqual(self.send("SYN-INSTR-x-v13-add", exclusive), ("reject_invalid", None))
        # The same answers under S0 v0.2 keep S0 v0.2's own codes.
        self.assertEqual(self.send(INSTRUMENT_VERSION, added), ("reject_invalid", None))
        self.assertEqual(self.send(INSTRUMENT_VERSION, removed), ("admit", removed))

    def test_unrepresentable_versions_are_never_validated(self) -> None:
        for n, name in enumerate(UNSUPPORTED):
            code = f"SYN-INSTR-x-u{n}"
            with self.subTest(name):
                self.assertIsNone(self.versions.resolve(code))
                self.assertEqual(self.send(code, answers(ITEMS)), ("admit", None))


class StartupInventoryTest(unittest.TestCase):
    def test_gate_inventory_refuses_an_unrepresentable_test_instrument(self) -> None:
        definition = json.loads(TEST_INVENTORY.read_text())[0]
        with tempfile.TemporaryDirectory() as tmp:
            for n, (name, mutation) in enumerate(
                {"supported control": WITH_CODE, **UNSUPPORTED}.items()
            ):
                code = f"SYN-INSTR-x-g{n}"
                items = items_of(mutation)
                row = {
                    **definition,
                    "code": code,
                    "items": [
                        [
                            i.item_id,
                            i.variable,
                            list(i.codes),
                            sorted(i.states),
                            i.territorial,
                            i.multi,
                        ]
                        for i in items
                    ],
                }
                payload = artifact(code, items).payload
                anchors = {
                    code: {"algorithm": FP_V2, "sha256": hashlib.sha256(payload).hexdigest()}
                }
                a, i = Path(tmp, f"{n}-a.json"), Path(tmp, f"{n}-i.json")
                a.write_text(json.dumps(anchors))
                i.write_text(json.dumps([row]))
                with self.subTest(name):
                    if n == 0:
                        pinned, _ = load_inventory_manifest(
                            ANCHORS, test_anchors=a, test_inventory=i
                        )
                        self.assertIn(code, pinned)
                    else:
                        with self.assertRaises(UnsupportedInstrument):
                            load_inventory_manifest(ANCHORS, test_anchors=a, test_inventory=i)
        # The pinned scientific inventory and the AC-19 fixture remain supported.
        load_inventory_manifest(ANCHORS)
        load_inventory_manifest(ANCHORS, test_anchors=TEST_ANCHORS, test_inventory=TEST_INVENTORY)


if __name__ == "__main__":
    unittest.main()
