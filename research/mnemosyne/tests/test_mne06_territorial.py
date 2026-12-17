"""MNE-06 (especificación territorial v0.1, §8.1): casos TS-01 a TS-19 con SYN-CAT.

Cada caso tiene una prueba propia con su identificador (TS-07 y TS-09 incluidos).
"""

from __future__ import annotations

import dataclasses

from mnemosyne_synth.analysis import check_child_table
from mnemosyne_synth.catalog import (
    Catalog,
    CatalogError,
    Unit,
    derive_region,
    map_for_analysis,
    register_source_discrepancy,
    search_cantons,
    structural_equivalences,
    syn_cat_v1,
    syn_cat_v2,
    validate_alias_projection,
    validate_catalog,
    validate_unit_row,
)
from mnemosyne_synth.rules import derive

from .support import CAT, Case, rec, session, submit


def reject(case: Case, cat: Catalog, rule: str) -> None:
    with case.assertRaises(CatalogError) as ctx:
        validate_catalog(cat)
    case.assertTrue(str(ctx.exception).startswith(rule), str(ctx.exception))


class CatalogRules(Case):
    def test_TS01_valid(self) -> None:
        validate_catalog(syn_cat_v1())
        unit = CAT.unit("SYN-P01-C02")
        self.assertIsNotNone(unit)
        self.assertEqual(unit.parent_code if unit else None, "SYN-P01")

    def test_TS02_orphan(self) -> None:
        c = syn_cat_v1()
        c.units.append(
            Unit("SYN-P03-C01", "CANTÓN SINTÉTICA C1", "canton", "SYN-P03", "regular", True)
        )
        reject(self, c, "TC-03")

    def test_TS03_duplicate(self) -> None:
        c = syn_cat_v1()
        c.units.append(c.units[1])
        reject(self, c, "TC-02")

    def test_TS04_missing_region(self) -> None:
        c = syn_cat_v1()
        del c.region_mapping["SYN-P01"]
        reject(self, c, "TC-07")

    def test_TS05_special_assigned_by_default(self) -> None:
        c = syn_cat_v1()
        c.region_mapping["SYN-ZND-01"] = "SYN-R1"
        reject(self, c, "TC-06")
        c = syn_cat_v1()
        c.units = [
            dataclasses.replace(u, parent_code="SYN-P01") if u.unit_code == "SYN-ZND-01" else u
            for u in c.units
        ]
        reject(self, c, "TC-06")

    def test_TS06_non_textual_code(self) -> None:
        c = syn_cat_v1()
        # Violación de tipo intencionada: TC-01 debe rechazar un código no textual.
        c.units[0] = dataclasses.replace(c.units[0], unit_code=1)  # type: ignore[arg-type]
        reject(self, c, "TC-01")

    def test_TS12_TS19_forbidden_fields(self) -> None:
        with self.assertRaises(CatalogError):
            validate_unit_row({"unit_code": "SYN-P01", "address": "SINTÉTICA"})
        with self.assertRaises(CatalogError):
            validate_unit_row({"unit_code": "SYN-P01", "parish_code": "SYN-PAR"})
        r = rec()
        r["parish"] = "SYN-PAR-01"
        self.assertRejected(r, "RL-04 (b)")  # ninguna parroquia entra en el corpus

    def test_TS18_special_selectable(self) -> None:
        c = syn_cat_v1()
        c.units = [
            dataclasses.replace(u, selectable=True) if u.unit_code == "SYN-ZND-01" else u
            for u in c.units
        ]
        reject(self, c, "TC-06")

    def test_TS15_source_discrepancy(self) -> None:
        c = syn_cat_v1()
        register_source_discrepancy(
            c, "ZONA SINTÉTICA B", ["hoja 1: hija de SYN-ZND-01", "hoja 2: hija de SYN-P01"]
        )
        validate_catalog(c)
        self.assertEqual(len(c.discrepancies), 1)
        self.assertNotIn("ZONA SINTÉTICA B", [u.official_name for u in c.cantons_of("SYN-P01")])


class Derivation(Case):
    def test_TS07_single_province_region(self) -> None:
        self.assertEqual(derive_region(CAT, "SYN-P05"), "SYN-R4")
        self.assertIn(("SYN-R4", "SYN-P05"), structural_equivalences(CAT))

    def test_TS09_merge_applied_in_analysis_only(self) -> None:
        r = rec(V16="SYN-P01-C02")
        self.assertValid(r)  # respuesta v1 válida en su versión
        mapped = map_for_analysis(str(r["V16"]), "SYN-CAT-v1", "SYN-CAT-v2")
        self.assertEqual((mapped, r["V16"]), ("SYN-P01-C01", "SYN-P01-C02"))
        v2 = syn_cat_v2()
        validate_catalog(v2)
        self.assertIsNone(v2.unit("SYN-P01-C02"))

    def test_TS07_TS08_TS13(self) -> None:
        self.assertEqual(derive_region(CAT, "SYN-P05"), "SYN-R4")
        self.assertEqual(derive_region(CAT, "multi_province"), "region_multi")
        s = session()
        s.answer("Q1", "itinerant")
        s.answer("Q2", "special_or_undetermined")
        r = submit(s)
        self.assertEqual((r["V16"], derive(r, CAT).V01), ("SE", "region_unknown"))


class Search(Case):
    def test_TS11_TS14(self) -> None:
        self.assertEqual(search_cantons(CAT, "SYN-P01", "LOCALIDAD SINTÉTICA A2"), ["SYN-P01-C02"])
        self.assertEqual(
            search_cantons(CAT, "SYN-P01", "  canton   sintetica a1 "), ["SYN-P01-C01"]
        )

    def test_TS16_homonymy(self) -> None:
        c = syn_cat_v1()
        c.units.append(Unit("SYN-ZND-02", "CANTÓN SINTÉTICA A1", "special", None, "special", False))
        validate_catalog(c)
        self.assertEqual(search_cantons(c, "SYN-P01", "canton sintetica a1"), ["SYN-P01-C01"])

    def test_TS17_alias_projection(self) -> None:
        good = {
            "catalog_version": "SYN-CAT-v1",
            "alias_name": "LOCALIDAD SINTÉTICA A1",
            "canton_code": "SYN-P01-C01",
            "alias_source": "SINTÉTICA",
        }
        validate_alias_projection([good], CAT)
        with self.assertRaises(CatalogError):
            validate_alias_projection([{**good, "cabecera_parish_code": "SYN-50"}], CAT)


class Disclosure(Case):
    def test_TS10_dynamic_equivalence(self) -> None:
        bases = {"SYN-P01-C01": 25, "SYN-P01-C02": 4, "SYN-P01-C03": 7}
        chk = check_child_table(bases)
        self.assertEqual(chk.primary, {"SYN-P01-C02", "SYN-P01-C03"})
        self.assertEqual(chk.dynamic_equivalence, "SYN-P01-C01")
        self.assertEqual(chk.complementary, {"SYN-P01-C01"})
        self.assertEqual(sum(bases.values()) - bases["SYN-P01-C01"], 11)  # lo que se revelaría
