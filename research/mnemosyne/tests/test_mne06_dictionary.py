"""MNE-06 (diccionario v0.1, anexo A): casos DD convertidos en pruebas.

DD-22 es parcial: se prueba que el abandono no crea fila; sus contadores (CNT-02/CNT-06) se
trasladan a HER-05. No convertidos: DD-31 a DD-35 (contadores y parada; HER-04 a HER-06),
DD-38 y DD-39 (cotejo documental). Véase el registro de validación de MNE-08.
"""

from __future__ import annotations

import copy
from decimal import Decimal
from fractions import Fraction

from mnemosyne_synth.analysis import (
    ComparabilityError,
    contingency_e1,
    denominators,
    outcome_rate,
    pool_pay_bands,
    v03_agg_level,
)
from mnemosyne_synth.catalog import (
    equivalence_classes,
    map_for_analysis,
    structural_equivalences,
)
from mnemosyne_synth.generator import ImportLedger, import_batch, to_csv
from mnemosyne_synth.instrument import V03_SECTIONS
from mnemosyne_synth.rules import IND, NAP, F, V, derive, pay_band

from .support import CAT, REG, Case, rec, session, submit


class Categories(Case):
    def test_DD01_DD02_DD03(self) -> None:
        self.assertValid(rec(V04="paid_internship"))
        self.assertRejected(rec(V04="Servicios con factura"), "RL-04 (a)")
        self.assertRejected(rec(V05="maybe"), "RL-04 (a)")

    def test_DD04_DD05_DD06_cardinality(self) -> None:
        self.assertValid(rec(V13=("ss_contribution", "other_explained")))
        self.assertRejected(rec(V13=("none", "ss_contribution")), "RL-04 (d)")
        self.assertRejected(rec(V13=("NS", "other_explained")), "RL-04 (d)")

    def test_DD07_numeric_territorial_code(self) -> None:
        self.assertRejected(rec(V02=1), "RL-04 (a)")

    def test_DD08_DD09_temporal_marks(self) -> None:
        r = rec()
        r["M02"] = "2026-W51"
        self.assertRejected(r, "RL-04 (g)")
        self.assertRejected(rec(V03="2026-12-16"), "RL-04 (g)")


class Skips(Case):
    def test_DD10_DD11(self) -> None:
        self.assertRejected(rec(V17="remote", V16="SYN-P01-C01"), "RL-04 (c)")
        self.assertRejected(rec(V16="SE"), "RL-04 (c)")

    def test_DD12_pnr_workplace(self) -> None:
        s = session()
        s.answer("Q1", "PNR")
        r = submit(s)
        self.assertEqual((r["V02"], r["V16"]), ("SE", "SE"))
        self.assertEqual(derive(r, CAT).V01, "region_unknown")

    def test_DD13_DD14(self) -> None:
        self.assertRejected(rec(V05="no", V06a="no", V06b="from_start"), "RL-04 (c)")
        self.assertRejected(rec(V06b="SE"), "RL-04 (c)")

    def test_DD15_multi_with_fixed_site(self) -> None:
        self.assertRejected(rec(V02="multi_province", V16="SE"), "RL-04 (f)")


class Territory(Case):
    def test_DD16_DD17(self) -> None:
        self.assertRejected(rec(V02="SYN-P02", V16="SYN-P01-C03"), "RL-04 (e)")
        self.assertRejected(rec(V16="SYN-P01-C09"), "RL-04 (e)")

    def test_DD18_DD41_single_province_region(self) -> None:
        r = rec(V02="SYN-P05", V16="SYN-P05-C01")
        self.assertEqual(derive(r, CAT).V01, "SYN-R4")
        self.assertIn(("SYN-R4", "SYN-P05"), structural_equivalences(CAT))
        classes = equivalence_classes(structural_equivalences(CAT))
        self.assertTrue(any({"SYN-R4", "SYN-P05"} <= c for c in classes))

    def test_DD19_DD55_special_units(self) -> None:
        self.assertRejected(rec(V02="SYN-ZND-01", V16="SE"), "RL-04 (h)")
        self.assertRejected(rec(V16="SYN-ZND-01"), "RL-04 (h)")

    def test_DD20_version_correspondence(self) -> None:
        r = rec(V16="SYN-P01-C02")
        before = copy.deepcopy(r)
        self.assertEqual(map_for_analysis(str(r["V16"]), "SYN-CAT-v1", "SYN-CAT-v2"), "SYN-P01-C01")
        self.assertEqual(r, before)

    def test_DD40_special_or_undetermined(self) -> None:
        s = session()
        s.answer("Q1", "fixed_site")
        s.answer("Q2", "special_or_undetermined")
        r = submit(s)
        self.assertEqual(r["V16"], "SE")
        self.assertEqual(derive(r, CAT).V01, "region_unknown")
        self.assertNotIn(r["V02"], ("NS", "NA", "PNR"))

    def test_DD46_alias_column(self) -> None:
        r = rec()
        r["V16_alias"] = "LOCALIDAD SINTÉTICA A1"
        self.assertRejected(r, "RL-04 (b)")


class States(Case):
    def test_DD22_abandon_without_submission(self) -> None:
        s = session()
        s.answer("Q1", "remote")
        out = s.abandon()
        self.assertEqual((out.kind, out.record), ("abandoned", None))  # nada se guarda
        # Los contadores CNT-02/CNT-06 no se implementan en MNE-08 (traslado a HER-05).

    def test_DD21_early_submit_after_blank(self) -> None:
        s = session()
        s.answer("Q1", "remote")
        s.present("Q12")
        r = submit(s)
        self.assertEqual(r["V09"], "OM")
        self.assertEqual((r["V12"], r["V13"], r["V14_01"]), ("AB", "AB", "AB"))

    def test_DD23_na_outside_base(self) -> None:
        rs = [rec(V12="NA"), rec(V12="never")]
        self.assertEqual(denominators(rs, "V12").N_apl, 1)
        self.assertEqual(contingency_e1(rs, "V12")["nota"], {"NA": 1})

    def test_DD49_submit_before_v06a(self) -> None:
        s = session()
        s.answer("Q1", "remote")
        s.answer("Q10", "no")
        r = submit(s)
        self.assertEqual((r["V06a"], r["V06b"], r["V06c"]), ("AB", "SE", "SE"))
        d = derive(r, CAT)
        self.assertEqual((d.E3, d.E4, d.CD4), (NAP, NAP, IND))

    def test_DD50_submit_before_v17(self) -> None:
        r = submit(session())
        self.assertEqual((r["V17"], r["V02"], r["V16"]), ("AB", "AB", "SE"))
        self.assertEqual(derive(r, CAT).V01, "region_unknown")

    def test_DD51_DD52(self) -> None:
        s = session()
        s.answer("Q1", "fixed_site")
        r = submit(s)
        self.assertEqual((r["V02"], r["V16"]), ("AB", "SE"))
        s = session()
        s.answer("Q1", "fixed_site")
        s.answer("Q2", "SYN-P01")
        r = submit(s, 2)
        self.assertEqual(r["V16"], "AB")
        self.assertEqual(denominators([r], "V16").N_apl, 1)

    def test_DD53_omitted_filter(self) -> None:
        s = session()
        s.present("Q1")
        r = submit(s)
        self.assertEqual((r["V17"], r["V02"], r["V16"]), ("OM", "AB", "SE"))

    def test_DD54_submit_before_v06b(self) -> None:
        s = session()
        s.answer("Q1", "remote")
        s.answer("Q11a", "yes")
        r = submit(s)
        self.assertEqual((r["V06b"], r["V06c"]), ("AB", "AB"))
        d = derive(r, CAT)
        self.assertEqual((d.E3, d.E4, d.CD4), (IND, IND, IND))


class Configurations(Case):
    def test_DD24_DD25_DD26(self) -> None:
        d = derive(rec(V04="invoiced_services", V10="yes", V11="yes", V08="h41_48"), CAT)
        self.assertEqual((d.CD1, d.CD2), (V, V))
        d = derive(rec(V04="invoiced_services", V10="yes", V11="yes", V08="variable"), CAT)
        self.assertEqual((d.CD2, d.JV), (IND, True))
        d = derive(rec(V06b="after_start", V06c="NS"), CAT)
        self.assertEqual((d.CD4, d.P), (V, "P4"))

    def test_DD27_DD28_signal_and_incoherence(self) -> None:
        d = derive(rec(V05="no", V06a="no", V13=("ss_contribution",)), CAT)
        self.assertEqual((d.CD5, d.IL1), (V, False))
        r = rec(V05="yes", V06a="no")
        self.assertValid(r)  # IL-1 se marca, no se rechaza ni se corrige
        self.assertTrue(derive(r, CAT).IL1)

    def test_DD29_DD30_denominators(self) -> None:
        self.assertEqual(outcome_rate([], "V05", "no")["principal"], "n.c.")
        vals = ["yes"] * 61 + ["no"] * 29 + ["NS"] * 14 + ["PNR"] * 9 + ["OM"] * 5 + ["AB"] * 2
        r = outcome_rate([rec(V05=v) for v in vals], "V05", "no")
        self.assertEqual((r["N_apl"], r["N_sus"], r["principal"]), (120, 90, Fraction(29, 120)))


class Variants(Case):
    def test_DD36_s1_column(self) -> None:
        r = rec()
        r["V18"] = "SYN-X"
        self.assertRejected(r, "RL-04 (b)")

    def test_DD37_batch_with_identifying_column(self) -> None:
        text = to_csv([rec()]).replace("K01,", "ruc,K01,", 1).replace("\nSYN", "\nSYN-RUC,SYN", 1)
        res = import_batch(text, CAT, REG, ImportLedger())
        self.assertIsNotNone(res.batch_rejected)
        self.assertEqual(res.accepted, [])


class Activity(Case):
    def test_DD42_DD47_DD48_no_inference(self) -> None:
        self.assertValid(rec(V03="act_g11"))
        r = rec(V03="act_g11", V04="invoiced_services", V10="yes", V11="no")
        before = copy.deepcopy(r)
        self.assertEqual(derive(r, CAT).CD1, F)
        self.assertEqual(r, before)
        r = rec(V03="act_g11", V04="NS", V05="NS")
        self.assertEqual(derive(r, CAT).E1, IND)
        self.assertEqual((r["V04"], r["V05"]), ("NS", "NS"))

    def test_DD43_v03_g_coverage(self) -> None:
        sections = [s for secs in V03_SECTIONS.values() for s in secs]
        self.assertEqual(sorted(sections), [chr(c) for c in range(ord("A"), ord("U") + 1)])
        self.assertEqual(len(V03_SECTIONS), 12)

    def test_DD56_DD57_v03_agg(self) -> None:
        bases = {
            "act_g01": 40,
            "act_g02": 35,
            "act_g03": 22,
            "act_g04": 60,
            "act_g05": 25,
            "act_g06": 30,
            "act_g07": 28,
            "act_g08": 21,
            "act_g09": 24,
            "act_g10": 26,
            "act_g11": 8,
            "act_g12": 23,
        }
        self.assertEqual(v03_agg_level(bases, experimental=True), "N1")  # PP-14 sin ratificar
        self.assertEqual(
            v03_agg_level(dict(bases), experimental=True), "N1"
        )  # solo bases, nunca resultados


class Pay(Case):
    def test_DD44_p1_valid_without_amount(self) -> None:
        r = rec(V09="p1")
        self.assertValid(r)
        self.assertNotIn("amount", " ".join(r))

    def test_DD45_versions_with_distinct_sbu(self) -> None:
        a, b = rec(), rec()
        b["M01a"] = "SYN-INSTR-S0-v9"
        with self.assertRaises(ComparabilityError):
            pool_pay_bands([a, b], {str(a["M01a"]): 2026, "SYN-INSTR-S0-v9": 2027})

    def test_DD45_unknown_rule_rejected(self) -> None:
        a = rec()
        for records in ([a], [a, dict(a, M01a="SYN-INSTR-S0-v9")]):
            with self.assertRaises(ComparabilityError):  # O-06: ninguna regla aprobada
                pool_pay_bands(
                    records, {str(a["M01a"]): 2026, "SYN-INSTR-S0-v9": 2027}, rule="SYN-ANY"
                )
        self.assertEqual(sum(pool_pay_bands([a], {str(a["M01a"]): 2026}).values()), 1)

    def test_DD58_exact_multiples(self) -> None:
        amounts = ["481", "482", "722", "723", "1445", "1446"]
        self.assertEqual(
            [pay_band(Decimal(a)) for a in amounts], ["p1", "p2", "p2", "p3", "p4", "p5"]
        )
