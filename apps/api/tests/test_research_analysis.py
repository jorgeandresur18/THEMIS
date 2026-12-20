"""MNE-09: descriptive analysis with suppression on a frozen synthetic snapshot (ADR-0024).

No database: snapshots are built in memory with synthetic answers. The differential contrast
with the MNE-08 oracles is ``scripts/research/check_analysis.py``.
"""

from __future__ import annotations

import hashlib
import json
import random
import unittest
from dataclasses import replace
from typing import Any

from themis.research.analysis.disclosure import Ledger, LedgerError, determined, suppress
from themis.research.analysis.report import (
    NOT_CALCULABLE,
    SUPPRESSED,
    AnalysisError,
    Report,
    Trace,
    analyse,
    analyse_traced,
)
from themis.research.analysis.snapshot import (
    CounterValue,
    Snapshot,
    SnapshotError,
    SnapshotRow,
    VersionRef,
    fingerprint,
    validate,
)
from themis.research.analysis.tables import RESIDUAL_CODES, Builder, he4_state
from themis.research.domain.catalog import syn_cat_v1
from themis.research.domain.instrument import (
    CONSENT_VERSION,
    INSTRUMENT_VERSION,
    ITEM_BY_VAR,
    Item,
)
from themis.research.domain.inventory import scientific_inventory
from themis.research.domain.rules import (
    IND,
    F,
    UnsupportedInstrument,
    derive,
    require_derivable,
)

CATALOG = syn_cat_v1()


def run(snap: Snapshot) -> Report:
    return analyse(snap, protocol_fingerprint="a" * 64, preregistration_fingerprint="b" * 64)


def synthetic_answers(seed: int, n: int) -> list[dict[str, object]]:
    """Arbitrary (not necessarily RL-valid) answers whose derivations exist."""
    rng = random.Random(seed)
    provinces = sorted(CATALOG.region_mapping)
    cantons = sorted(u.unit_code for u in CATALOG.units if u.level == "canton")
    out: list[dict[str, object]] = []
    while len(out) < n:
        rec: dict[str, object] = {}
        for var, item in ITEM_BY_VAR.items():
            options: list[object] = list(sorted(item.states))
            if item.territorial:
                options += [*(provinces if var == "V02" else cantons), *item.codes]
            elif item.multi:
                options += [[c] for c in item.codes]
            else:
                options += list(item.codes) * 3
            rec[var] = rng.choice(options)
        try:
            derive(rec, CATALOG)
        except (KeyError, ValueError):
            continue
        out.append(rec)
    return out


def versions() -> tuple[VersionRef, ...]:
    return tuple(
        VersionRef(a.code, a.kind, a.algorithm, a.digest, a.payload) for a in scientific_inventory()
    )


def snapshot(answers: list[dict[str, object]], **changes: Any) -> Snapshot:
    rows = tuple(
        SnapshotRow(
            hashlib.sha256(f"salt-{i}".encode()).hexdigest(),
            INSTRUMENT_VERSION,
            CONSENT_VERSION,
            answers[i],
        )
        for i in range(len(answers))
    )
    counters = (
        CounterValue("CNT-01", INSTRUMENT_VERSION, None, len(rows) + 40),
        CounterValue("CNT-01c", INSTRUMENT_VERSION, "CH-01", len(rows) + 40),
        CounterValue("CNT-02", INSTRUMENT_VERSION, None, len(rows) + 25),
        CounterValue("CNT-06", INSTRUMENT_VERSION, None, len(rows) + 2),
        CounterValue("CNT-10", INSTRUMENT_VERSION, None, 2),
        CounterValue("CNT-09", None, None, 4),
    )
    base = Snapshot(
        "SYN-SNAP-test",
        "SYN-CAMP-test",
        "closed",
        "2026-12-01",
        "2026-12-31",
        "2026-12-19",
        versions(),
        rows,
        counters,
    )
    return replace(base, **changes)


def walk(node: object, key: str = "") -> list[tuple[str, object]]:
    if isinstance(node, dict):
        return [pair for k, v in node.items() for pair in walk(v, k)]
    if isinstance(node, list):
        return [pair for v in node for pair in walk(v, key)]
    return [(key, node)]


class DisclosureTest(unittest.TestCase):
    def test_ledger_refuses_inconsistent_cells_and_relations(self) -> None:
        ledger = Ledger()
        ledger.cell("a", 5)
        with self.assertRaises(LedgerError):
            ledger.cell("a", 6)
        ledger.cell("b", 3)
        with self.assertRaises(LedgerError):
            ledger.constrain("a", ["b"])
        with self.assertRaises(LedgerError):
            ledger.constrain("a", ["missing"])

    def test_primary_includes_zero_and_companion_is_the_smallest(self) -> None:
        ledger = Ledger()
        for key, n in (("t", 60), ("p0", 0), ("p1", 20), ("p2", 15), ("p3", 25)):
            ledger.cell(key, n)
        ledger.constrain("t", ["p0", "p1", "p2", "p3"])
        result = suppress(ledger)
        self.assertEqual(result.primary, {"p0"})
        self.assertEqual(result.suppressed, {"p0", "p2"})

    def test_ties_are_broken_by_cell_key(self) -> None:
        ledger = Ledger()
        for key, n in (("t", 45), ("a", 5), ("z", 20), ("m", 20)):
            ledger.cell(key, n)
        ledger.constrain("t", ["a", "z", "m"])
        self.assertEqual(suppress(ledger).suppressed, {"a", "m"})

    def test_companion_propagates_through_shared_cells(self) -> None:
        ledger = Ledger()
        for key, n in (("r1", 30), ("r2", 40), ("a", 5), ("b", 25), ("c", 12), ("d", 28)):
            ledger.cell(key, n)
        ledger.cell("col1", 17)
        ledger.cell("col2", 53)
        ledger.constrain("r1", ["a", "b"])
        ledger.constrain("r2", ["c", "d"])
        ledger.constrain("col1", ["a", "c"])
        ledger.constrain("col2", ["b", "d"])
        result = suppress(ledger)
        self.assertLessEqual({"a", "b", "c", "d"}, result.suppressed)
        self.assertEqual(determined(ledger, result.suppressed), frozenset())

    def test_combination_of_relations_is_detected_and_closed(self) -> None:
        # The case found while building T-03: base 16 and upper bound 11 reveal yes = 5.
        ledger = Ledger()
        for key, n in (("base", 16), ("yes", 5), ("no", 6), ("unk", 5), ("sus", 11), ("up", 11)):
            ledger.cell(key, n)
        ledger.constrain("base", ["sus", "unk"])
        ledger.constrain("sus", ["yes", "no"])
        ledger.constrain("up", ["no", "unk"])
        hidden = {"yes", "no", "unk", "sus", "up"} - {"sus", "up"}
        self.assertIn("yes", determined(ledger, hidden))
        result = suppress(ledger)
        self.assertEqual(determined(ledger, result.suppressed), frozenset())

    def test_all_or_nothing_group_is_omitted_entirely(self) -> None:
        ledger = Ledger()
        for key, n in (("t", 50), ("x", 9), ("y", 41), ("other", 50)):
            ledger.cell(key, n)
        ledger.constrain("t", ["x", "y"])
        ledger.all_or_nothing("T-12", ["t", "x", "y"])
        result = suppress(ledger)
        self.assertEqual(result.omitted_groups, {"T-12"})
        self.assertLessEqual({"t", "x", "y"}, result.suppressed)
        self.assertNotIn("other", result.suppressed)


class SnapshotTest(unittest.TestCase):
    def setUp(self) -> None:
        self.answers = synthetic_answers(1, 30)

    def test_valid_snapshot_and_fingerprint_ignores_row_order(self) -> None:
        snap = snapshot(self.answers)
        validate(snap)
        self.assertEqual(fingerprint(snap), fingerprint(replace(snap, rows=snap.rows[::-1])))

    def test_refuses_non_synthetic_open_or_identified_snapshots(self) -> None:
        snap = snapshot(self.answers)
        bad_row = replace(snap.rows[0], answers={**snap.rows[0].answers, "K01": "SYN-x"})
        tampered = replace(snap.versions[0], payload=snap.versions[0].payload + b" ")
        cases = {
            "real": replace(snap, dataset_kind="real"),
            "open": replace(snap, campaign_status="open"),
            "code": replace(snap, code="SNAP-1"),
            "k01": replace(snap, rows=(bad_row, *snap.rows[1:])),
            "fingerprint": replace(snap, versions=(tampered, *snap.versions[1:])),
            "duplicate key": replace(snap, rows=(snap.rows[0], *snap.rows)),
            "unknown version": replace(
                snap, rows=(replace(snap.rows[0], instrument_version="SYN-INSTR-X"),)
            ),
        }
        for name, case in cases.items():
            with self.subTest(name), self.assertRaises(SnapshotError):
                validate(case)
            with self.subTest(name), self.assertRaises(SnapshotError):
                run(case)


class DerivationVersionTest(unittest.TestCase):
    def test_derivations_require_the_reviewed_codes(self) -> None:
        require_derivable(ITEM_BY_VAR)
        v05 = ITEM_BY_VAR["V05"]
        for codes in (("yes", "no", "maybe"), ("yes",)):
            items = {**ITEM_BY_VAR, "V05": Item(v05.item_id, "V05", codes, v05.states)}
            with self.subTest(codes), self.assertRaises(UnsupportedInstrument):
                require_derivable(items)
        missing = {k: v for k, v in ITEM_BY_VAR.items() if k != "V07"}
        with self.assertRaises(UnsupportedInstrument):
            require_derivable(missing)

    def test_v04_complement_comes_from_the_version_items(self) -> None:
        v04 = ITEM_BY_VAR["V04"]
        rec = synthetic_answers(3, 1)[0] | {"V04": "new_mode", "V05": "no"}
        wider = (*v04.codes, "new_mode")
        items = {**ITEM_BY_VAR, "V04": Item(v04.item_id, "V04", wider, v04.states)}
        self.assertEqual(derive(rec, CATALOG).CD3, IND)
        self.assertEqual(derive(rec, CATALOG, items).CD3, F)


class ReportTest(unittest.TestCase):
    answers: list[dict[str, object]]
    snap: Snapshot
    report: Report
    document: dict[str, Any]

    @classmethod
    def setUpClass(cls) -> None:
        cls.answers = synthetic_answers(20261219, 400)
        cls.snap = snapshot(cls.answers)
        cls.report = run(cls.snap)
        cls.document = json.loads(cls.report.document)

    def test_same_snapshot_gives_the_same_bytes_whatever_the_row_order(self) -> None:
        shuffled = list(self.snap.rows)
        random.Random(5).shuffle(shuffled)
        again = run(replace(self.snap, rows=tuple(shuffled)))
        self.assertEqual(again.document, self.report.document)
        self.assertEqual(again.markdown, self.report.markdown)

    def test_canonical_json_and_markdown_cite_their_fingerprints(self) -> None:
        body = self.report.document
        self.assertTrue(body.endswith(b"\n") and b"\r" not in body)
        canonical = json.dumps(
            self.document, ensure_ascii=False, sort_keys=True, separators=(",", ":")
        )
        self.assertEqual(body, canonical.encode("utf-8") + b"\n")
        self.assertIn(self.report.document_fingerprint.encode(), self.report.markdown)
        manifest = self.document["manifiesto"]
        self.assertEqual(manifest["instantanea"]["huella_sha256"], fingerprint(self.snap))
        self.assertEqual(manifest["umbral_k"], 10)

    def test_no_published_count_is_below_k_and_no_floats(self) -> None:
        for key, value in walk(self.document["tablas"] + self.document["sensibilidad"]):
            self.assertNotIsInstance(value, float, key)
            if isinstance(value, int) and not isinstance(value, bool):
                self.assertGreaterEqual(value, 10, key)

    def test_proportions_need_both_terms_and_null_bases_are_not_calculable(self) -> None:
        seen = set()
        for _, value in walk(self.document["tablas"]):
            seen.add(value)
        self.assertIn(SUPPRESSED, seen)
        for table in self.document["tablas"]:
            for row in table.get("filas", []):
                for ratio in row.get("proporciones", {}).values():
                    if isinstance(ratio, dict):
                        self.assertGreaterEqual(min(ratio["n"], ratio["d"]), 10)
                    else:
                        self.assertIn(ratio, (SUPPRESSED, NOT_CALCULABLE))

    def test_no_suppressed_cell_is_recoverable_from_the_registered_relations(self) -> None:
        from themis.research.analysis.report import build_tables, definitional_rows

        ledger = Ledger()
        records = [{**r.answers, "M01a": r.instrument_version} for r in self.snap.rows]
        universe = definitional_rows(self.snap)
        build_tables(ledger, records, self.snap, CATALOG, universe)
        result = suppress(ledger)
        self.assertLessEqual(result.primary, result.suppressed)
        self.assertEqual(determined(ledger, result.suppressed, explicit_only=True), frozenset())
        # With the identities, only cells fixed by the relations alone remain, and each one is
        # a zero by definition proven from the instrument's rules (F-01, 024-E.6).
        self.assertEqual(determined(ledger, result.suppressed), result.a_priori)
        assert ledger.zero_proof is not None
        self.assertTrue(result.a_priori)
        self.assertTrue(all(ledger.zero_proof(k) for k in result.a_priori))
        self.assertGreater(ledger.explicit or 0, 0)

    def test_definitions_select_exactly_the_rows_of_their_counts(self) -> None:
        # 024-E.6: the proofs rest on the definitions; each must select the rows it counts.
        from themis.research.analysis.report import build_tables

        ledger = Ledger()
        records = [{**r.answers, "M01a": r.instrument_version} for r in self.snap.rows]
        build_tables(ledger, records, self.snap, CATALOG)
        derived = [derive(r, CATALOG) for r in records]
        self.assertGreater(len(ledger.definitions), 2000)
        self.assertEqual(set(ledger.definitions), set(ledger.members))
        for key, where in ledger.definitions.items():
            rows = frozenset(
                i
                for i, (r, d) in enumerate(zip(records, derived, strict=True))
                if all(c.test(r, d) for c in where)
            )
            self.assertEqual(rows, ledger.members[key], key)

    def test_derivations_read_only_their_declared_inputs(self) -> None:
        from themis.research.analysis.structural import DERIVED_INPUTS

        inputs = ["V02", "V04", "V05", "V06a", "V06b", "V06c", "V07", "V08", "V10", "V11"]
        inputs += ["V12", "V13"]
        rng = random.Random(11)
        for rec in synthetic_answers(17, 60):
            base = derive(rec, CATALOG)
            for var in inputs:
                for value in synthetic_answers(rng.randrange(10**6), 4):
                    try:
                        changed = derive({**rec, var: value[var]}, CATALOG)
                    except KeyError:
                        continue  # a skip pattern RL-04 rejects (no derivation exists)
                    for name, declared in DERIVED_INPUTS.items():
                        if var not in declared:
                            self.assertEqual(getattr(changed, name), getattr(base, name), name)

    def test_zeros_are_proven_from_the_rules_and_data_zeros_are_not(self) -> None:
        from themis.research.analysis.structural import ZeroProver, derived_in
        from themis.research.analysis.tables import value_in

        prover = ZeroProver(ITEM_BY_VAR, CATALOG, [INSTRUMENT_VERSION])
        il1 = derived_in("IL1", [True])
        proven = {
            "CD-1 nunca NAp": (derived_in("CD1", ["NAp"]),),
            "CD-3 falsa con IL-1": (il1, derived_in("CD3", ["V", "I"])),
            "V06b omitida con IL-1": (il1, value_in("V06b", ["from_start", "after_start"])),
            "CD-4 NAp con IL-1": (il1, derived_in("CD4", ["V", "F", "I"])),
            "cantón fuera de su provincia": (
                value_in("V17", ["fixed_site"]),
                value_in("V16", ["SYN-P01-C01"]),
                value_in("V02", ["SYN-P02"]),
            ),
            "multi_province con lugar fijo": (
                value_in("V17", ["fixed_site"]),
                value_in("V02", ["multi_province"]),
            ),
        }
        for name, where in proven.items():
            with self.subTest(name):
                self.assertTrue(prover.impossible(where))
        possible = {
            "categoría vacía en los datos": (value_in("V03", ["act_g11"]), value_in("V05", ["no"])),
            "CD-4 NAp": (derived_in("CD4", ["NAp"]),),
            "cantón en su provincia": (
                value_in("V16", ["SYN-P01-C01"]),
                value_in("V02", ["SYN-P01"]),
            ),
            "multi_province itinerante": (
                value_in("V17", ["itinerant"]),
                value_in("V02", ["multi_province"]),
            ),
            "sin condiciones": (),
            "variable desconocida": (value_in("V99", ["x"]),),
        }
        for name, where in possible.items():
            with self.subTest(name):
                self.assertFalse(prover.impossible(where))

    def test_an_unproven_cell_fixed_by_the_relations_fails_closed(self) -> None:
        # 024-E.6: a valid combination that the synthetic universe happens to miss looks like
        # a zero by definition (empty in the data and in the universe). It is not proven, so
        # the audit must refuse to publish instead of exempting it.
        ledger = Ledger(k=1)
        data = {"t": {1, 2}, "a": {1, 2}, "miss": set(), "z": set()}
        for key, rows in data.items():
            ledger.cell(key, len(rows), frozenset(rows))
        ledger.constrain("t", ["a", "miss"])
        ledger.register_identities({"t": frozenset({1}), "a": frozenset({1})})
        self.assertIn(("miss", ("z",)), set(ledger.constraints[ledger.explicit :]))
        with self.assertRaises(LedgerError):
            suppress(ledger)  # no proof at all
        ledger.zero_proof = lambda key: key == "z"
        with self.assertRaises(LedgerError):
            suppress(ledger)  # z is proven, miss is not
        ledger.zero_proof = lambda key: key in ("z", "miss")
        self.assertEqual(suppress(ledger).a_priori, {"miss", "z"})

    def test_a_zero_of_the_data_is_not_taken_for_a_zero_by_definition(self) -> None:
        # 024-E.5 SDC-6 (reviewer's counterexample): base = sus + unk, sus = yes + no,
        # up = no2 + unk, with no = no2 by definition. yes = 0 only in these data; z = 0 by
        # definition (Zn = Zm + z, Zm = Zn). If yes were taken as known in advance, publishing
        # base and up would reveal yes = base - up.
        data = {
            "yes": set(),
            "no": {1, 2},
            "no2": {1, 2},
            "unk": {3},
            "Zn": {4},
            "Zm": {4},
            "z": set(),
        }
        universe = {
            "yes": {9},
            "no": {1, 2},
            "no2": {1, 2},
            "unk": {3},
            "Zn": {4},
            "Zm": {4},
            "z": set(),
        }
        for sets in (data, universe):
            sets["sus"] = sets["yes"] | sets["no"]
            sets["base"] = sets["sus"] | sets["unk"]
            sets["up"] = sets["no2"] | sets["unk"]
        relations = (
            ("base", ("sus", "unk")),
            ("sus", ("yes", "no")),
            ("up", ("no2", "unk")),
            ("Zn", ("Zm", "z")),
        )
        for prefixes in ("abcdefghij", "cebjfhgdia", "jacfhedbig"):
            name = {key: f"{p}_{key}" for p, key in zip(prefixes, data, strict=True)}
            ledger = Ledger(k=1)  # every non-zero count is publishable
            for key, rows in data.items():
                ledger.cell(name[key], len(rows), frozenset(rows))
            for total, parts in relations:
                ledger.constrain(name[total], [name[p] for p in parts])
            ledger.register_identities({name[k]: frozenset(v) for k, v in universe.items()})
            identities = {(a, *b) for a, b in ledger.constraints[ledger.explicit :]}
            self.assertIn(tuple(sorted((name["no"], name["no2"]))), identities)
            self.assertNotIn(tuple(sorted((name["yes"], name["z"]))), identities)
            z = name["z"]
            ledger.zero_proof = lambda key, z=z: key == z  # z = 0 is proven by the rules
            result = suppress(ledger)
            self.assertEqual(result.a_priori, {name["z"]})
            # The attacker knows the explicit relations and every identity by definition.
            attacker = Ledger(k=1)
            for key, rows in data.items():
                attacker.cell(name[key], len(rows))
            for total, parts in relations:
                attacker.constrain(name[total], [name[p] for p in parts])
            for a, b in (("no", "no2"), ("Zm", "Zn")):
                attacker.constrain(name[a], [name[b]])
            self.assertEqual(determined(attacker, result.suppressed), {name["z"]})

    def test_output_has_no_row_level_identifiers(self) -> None:
        text = self.report.document.decode("utf-8") + self.report.markdown.decode("utf-8")
        for row in self.snap.rows:
            self.assertNotIn(row.sort_key, text)
        self.assertNotIn("K01", text)

    def test_declarations_and_tables_present(self) -> None:
        declarations = self.document["declaraciones"]
        for key in ("poblacion_alcanzada", "sesgos", "riesgo_residual", "fechas", "linea"):
            self.assertIn(key, declarations)
        ids = [t["id"] for t in self.document["tablas"]]
        for tid in ("T-01", "T-02", "T-03", "T-08", "T-11", "T-13", "T-14", "T-15"):
            self.assertIn(tid, ids)
        self.assertNotIn("T-16", ids)
        self.assertEqual([s["id"] for s in self.document["sensibilidad"]], ["SA-01", "SA-02"])

    # ---- reconstruction of suppressed values (024-E.4 SDC-1 to SDC-4) --------------------

    def traced(self, snap: Snapshot) -> Trace:
        return analyse_traced(
            snap, protocol_fingerprint="a" * 64, preregistration_fingerprint="b" * 64
        )

    def test_counter_invariants_are_registered_relations(self) -> None:
        ledger = self.traced(self.snap).ledger  # CNT-10 = 2 in this snapshot
        relations = set(ledger.constraints)
        for col in (INSTRUMENT_VERSION, "total"):
            n_key = "all|n" if col == "total" else f"M01a={col}|n"
            self.assertIn((f"cnt|CNT-06|{col}", (n_key, f"cnt|CNT-10|{col}")), relations)
            self.assertIn((f"cnt|CNT-01|{col}", (f"cnt|CNT-01c|CH-01|{col}",)), relations)
        two = tuple(c for c in self.snap.counters if c.code != "CNT-01c") + (
            CounterValue("CNT-01c", INSTRUMENT_VERSION, "CH-01", 300),
            CounterValue("CNT-01c", INSTRUMENT_VERSION, "CH-02", 5),
        )
        ledger = self.traced(replace(self.snap, counters=two)).ledger
        self.assertNotIn(
            ("cnt|CNT-01|total", ("cnt|CNT-01c|CH-01|total", "cnt|CNT-01c|CH-02|total")),
            set(ledger.constraints),
            "CNT-01 = sum of CNT-01c does not hold here and must not be registered",
        )

    def test_counts_over_the_same_rows_are_registered_and_share_their_fate(self) -> None:
        from themis.research.analysis.report import definitional_rows

        trace = self.traced(self.snap)
        ledger = trace.ledger
        identities = set(ledger.constraints[ledger.explicit :])
        universe = definitional_rows(self.snap)
        by_rows: dict[tuple[frozenset[int], frozenset[int]], list[str]] = {}
        for key, rows in ledger.members.items():
            by_rows.setdefault((rows, universe.get(key, frozenset())), []).append(key)
        for keys in by_rows.values():
            hidden = {trace.result.hidden(k) for k in keys}
            self.assertEqual(len(hidden), 1, keys[:4])
            keys.sort()
            for other in keys[1:]:
                self.assertTrue(
                    (keys[0], (other,)) in identities or (keys[0], (other,)) in ledger.constraints
                )
        # CD-3 = dependent contract and E1 by definition (SDC-2).
        self.assertEqual(
            ledger.members["all|CD3|V"], ledger.members["V04=dependent_contract|V05|no"]
        )

    def test_a_suppressed_null_base_is_shown_as_suppressed_not_as_not_calculable(self) -> None:
        sizes = {c: sum(1 for a in self.answers if a["V03"] == c) for c in ITEM_BY_VAR["V03"].codes}
        emptied = min((n, c) for c, n in sizes.items() if n)[1]
        rows = tuple(r for r in self.snap.rows if r.answers["V03"] != emptied)
        counters = tuple(
            replace(c, value=len(rows) + 2) if c.code == "CNT-06" else c for c in self.snap.counters
        )
        trace = self.traced(replace(self.snap, rows=rows, counters=counters))
        document = json.loads(trace.report.document)
        cells = trace.ledger.cells
        shown_null = 0
        for path, _num, den in trace.positions:
            if den is None:
                continue
            node: Any = document
            for step in path:
                node = node[step]
            if node == NOT_CALCULABLE:
                shown_null += 1
                self.assertFalse(trace.result.hidden(den), path)
            if trace.result.hidden(den):
                self.assertEqual(node, SUPPRESSED, path)
        self.assertEqual(cells[f"V03={emptied}|V05|N_apl"], 0)
        self.assertEqual(shown_null, 0)  # with k = 10 every null base is a primary cell

    def test_sensitivity_analyses_are_published_whole_or_omitted(self) -> None:
        for block in self.document["sensibilidad"]:
            states = {table["estado"] for table in block["tablas"]}
            self.assertEqual(len(states), 1, block["id"])

    def test_t14_residual_only_where_the_schema_allows_it(self) -> None:
        t14 = next(t for t in self.document["tablas"] if t["id"] == "T-14")
        for row in t14["filas"]:
            code = row["etiqueta"].split(" ")[-2 if "·" in row["etiqueta"] else 0]
            code = code.split("|")[0]
            if code.startswith("CNT-") and code not in ("CNT-14", "CNT-15"):
                has_residual = "version_no_reconocida" in row["conteos"]
                self.assertEqual(has_residual, code in RESIDUAL_CODES, row["etiqueta"])

    def test_invariant_saved_equals_rows_plus_withdrawals(self) -> None:
        counters = tuple(
            replace(c, value=c.value + 1) if c.code == "CNT-06" else c for c in self.snap.counters
        )
        with self.assertRaises(AnalysisError):
            run(replace(self.snap, counters=counters))

    def test_residual_on_a_code_without_residual_slot_is_refused(self) -> None:
        counters = (*self.snap.counters, CounterValue("CNT-02", None, None, 1))
        with self.assertRaises(AnalysisError):
            run(replace(self.snap, counters=counters))

    def test_small_snapshot_suppresses_everything_below_k(self) -> None:
        small = snapshot(synthetic_answers(9, 12))
        document = json.loads(run(small).document)
        # F-01 (accepted for R0/S0): NAp(CD-1) is a primary zero and N_apl(CD-1) = N_val by
        # definition, so the companion rule suppresses N_val.
        self.assertEqual(document["declaraciones"]["tamano_N_val"], SUPPRESSED)
        for key, value in walk(document["tablas"]):
            if isinstance(value, int) and not isinstance(value, bool):
                self.assertGreaterEqual(value, 10, key)

    def test_empty_snapshot_is_analysed_with_everything_suppressed(self) -> None:
        # snapshot.freeze copies the campaign's versions (S0 v0.2 here).
        campaign = tuple(v for v in versions() if v.code != "SYN-INSTR-S0-v0.1")
        empty = snapshot([], counters=(), versions=campaign)
        document = json.loads(run(empty).document)
        self.assertEqual(document["declaraciones"]["tamano_N_val"], SUPPRESSED)
        for _, value in walk(document["tablas"]):
            self.assertFalse(isinstance(value, int) and not isinstance(value, bool))
        # Without rows the items come from the first instrument version (S0 v0.1), which the
        # validator cannot represent: no zero can be proven, so nothing is published (024-E.6).
        with self.assertRaises(AnalysisError):
            run(snapshot([], counters=()))

    def test_he4_uses_the_minimum_base_and_exact_fractions(self) -> None:
        def state(ns: int, pnr: int, base: int) -> tuple[int, int, int, bool, bool]:
            return (ns, pnr, base, True, True)

        self.assertEqual(he4_state([state(5, 5, 20)], [state(1, 0, 20)]), "coherente")
        self.assertEqual(he4_state([state(1, 0, 20)], [state(5, 5, 20)]), "no_coherente")
        self.assertEqual(he4_state([state(5, 5, 19)], [state(1, 0, 20)]), "no_evaluable")
        self.assertEqual(he4_state([state(2, 0, 20), state(8, 0, 20)], [state(4, 0, 20)]), "mixto")
        self.assertEqual(he4_state([(1, 1, 20, True, False)], [state(1, 0, 20)]), "no_evaluable")

    def test_builder_refuses_rows_without_derivation(self) -> None:
        bad = dict(self.answers[0])
        bad.pop("V05")
        with self.assertRaises(ValueError):
            Builder(Ledger(), [bad], ITEM_BY_VAR, CATALOG)


if __name__ == "__main__":
    unittest.main()
