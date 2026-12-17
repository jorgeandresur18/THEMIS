"""MNE-05 (protocolo v0.1, anexo C): oráculos A, B, C y D convertidos en pruebas.

Los grupos E (regla de parada A′) y F (correspondencia documental) no se convierten aquí:
E (contadores, admisión y parada) se traslada a HER-04, HER-05 y HER-06, y F es un
cotejo documental de tablas. Véase docs/MNEMOSYNE-MNE-08-SYNTHETIC-VALIDATION.md.
"""

from __future__ import annotations

from fractions import Fraction

from mnemosyne_synth.analysis import (
    NC,
    ItemStates,
    configuration,
    contingency_e1,
    denominators,
    he4_state,
    marginal,
    outcome_rate,
    sa03_bounds,
    summarize_states,
)
from mnemosyne_synth.rules import IND, NAP, F, V, derive, l_and, tenure_band

from .support import CAT, Case, rec, session, submit


def cd(**kw: object) -> tuple[str, str, bool]:
    d = derive(rec(**kw), CAT)
    return d.CD1, d.CD2, d.JV


CD1_TRUE = {"V04": "invoiced_services", "V10": "yes", "V11": "yes"}
CD1_FALSE = {"V04": "invoiced_services", "V10": "yes", "V11": "partial"}
CD1_UNKNOWN = {"V04": "NS", "V10": "NS", "V11": "yes"}


class GroupA_CD2(Case):
    def test_A01(self) -> None:
        self.assertEqual(cd(**CD1_TRUE, V08="h41_48"), (V, V, False))

    def test_A02(self) -> None:
        self.assertEqual(cd(**CD1_TRUE, V08="h20_39"), (V, F, False))

    def test_A03_variable_with_indicator(self) -> None:
        self.assertEqual(cd(**CD1_TRUE, V08="variable"), (V, IND, True))

    def test_A04_A05_unknown_hours(self) -> None:
        self.assertEqual(cd(**CD1_TRUE, V08="NS"), (V, IND, False))
        self.assertEqual(cd(**CD1_TRUE, V08="AB"), (V, IND, False))

    def test_A06_A07_hypothetical_na_se(self) -> None:
        self.assertEqual(l_and(V, NAP), NAP)  # combinación imposible hoy

    def test_A08_A09_A10_A21_false_dominates(self) -> None:
        self.assertEqual(cd(**CD1_FALSE, V08="h41_48"), (F, F, False))
        self.assertEqual(cd(**CD1_FALSE, V08="variable"), (F, F, False))
        self.assertEqual(cd(**CD1_FALSE, V08="NS"), (F, F, False))
        self.assertEqual(l_and(F, NAP), F)
        self.assertEqual(cd(**CD1_FALSE, V08="h20_39"), (F, F, False))

    def test_A11_to_A14_unknown_cd1(self) -> None:
        self.assertEqual(cd(**CD1_UNKNOWN, V08="h40"), (IND, IND, False))
        self.assertEqual(cd(**CD1_UNKNOWN, V08="h_lt20"), (IND, F, False))
        self.assertEqual(cd(**CD1_UNKNOWN, V08="variable"), (IND, IND, False))
        self.assertEqual(cd(**CD1_UNKNOWN, V08="PNR"), (IND, IND, False))

    def test_A15_A16_A17_hypothetical_nap(self) -> None:
        self.assertEqual(l_and(IND, NAP), NAP)
        self.assertEqual(l_and(NAP, F), F)
        for j in (V, IND, NAP):
            self.assertEqual(l_and(NAP, j), NAP)

    def test_A18_A19_verbal(self) -> None:
        self.assertEqual(cd(V04="verbal_agreement", V10="no", V11="yes")[0], F)
        self.assertEqual(cd(V04="verbal_agreement", V10="NS", V11="yes")[0], IND)

    def test_A20_recount(self) -> None:
        s = summarize_states([V] * 2 + [F] * 4 + [IND] * 3 + [NAP], jv=1)
        self.assertEqual((s.N_apl, s.N_det), (9, 6))
        self.assertEqual(s.principal(), Fraction(2, 9))
        self.assertEqual(s.sa03(), (Fraction(2, 9), Fraction(5, 9)))


def cd4(**kw: object) -> tuple[str, str | None]:
    d = derive(rec(**kw), CAT)
    return d.CD4, d.P


class GroupB_CD4(Case):
    def test_B01_to_B05_breakdown(self) -> None:
        self.assertEqual(cd4(V06b="after_start", V06c="no"), (V, "P1"))
        self.assertEqual(cd4(V06b="from_start", V06c="yes"), (V, "P2"))
        self.assertEqual(cd4(V06b="after_start", V06c="yes"), (V, "P3"))
        self.assertEqual(cd4(V06b="after_start", V06c="NS"), (V, "P4"))
        self.assertEqual(cd4(V06b="PNR", V06c="yes"), (V, "P5"))

    def test_B06_to_B09(self) -> None:
        self.assertEqual(cd4(V06b="from_start", V06c="no"), (F, None))
        self.assertEqual(cd4(V06b="from_start", V06c="OM"), (IND, None))
        self.assertEqual(cd4(V06b="AB", V06c="no"), (IND, None))
        self.assertEqual(cd4(V06b="NS", V06c="PNR"), (IND, None))

    def test_B10_B11(self) -> None:
        d = derive(rec(V05="no", V06a="no"), CAT)
        self.assertEqual((d.CD4, d.E2), (NAP, V))
        self.assertEqual(cd4(V06a="NS"), (IND, None))

    def test_B12_B13_impossible(self) -> None:
        self.assertRejected(rec(V06b="SE"), "RL-04 (c)")
        self.assertRejected(rec(V05="no", V06a="no", V06c="yes"), "RL-04 (c)")

    def test_B14_sum_of_breakdown(self) -> None:
        combos = (
            [("after_start", "no")] * 10
            + [("from_start", "yes")] * 7
            + [("after_start", "yes")] * 6
            + [("after_start", "NS")] * 2
            + [("PNR", "yes")] * 2
        )
        rs = [rec(V06b=b, V06c=c) for b, c in combos]
        self.assertEqual(configuration(rs, CAT, "CD4").V, 27)


class GroupC_Denominators(Case):
    def test_C01_empty(self) -> None:
        r = outcome_rate([], "V05", "no")
        self.assertEqual((r["principal"], r["secondary"]), (NC, NC))

    def test_C02_no_base(self) -> None:
        rs = [rec(V05="no", V06a="no")] * 15
        self.assertEqual(denominators(rs, "V06b").N_apl, 0)
        self.assertEqual(outcome_rate(rs, "V06b", "after_start")["principal"], NC)

    def test_C03_all_unknown(self) -> None:
        r = outcome_rate([rec(V05="NS")] * 12, "V05", "no")
        self.assertEqual((r["N_apl"], r["N_sus"]), (12, 0))
        self.assertEqual((r["principal"], r["secondary"]), (Fraction(0), NC))

    def test_C04_cd_all_indeterminate(self) -> None:
        s = configuration([rec(**CD1_UNKNOWN)] * 12, CAT, "CD1")
        self.assertEqual((s.principal(), s.secondary()), (Fraction(0), NC))

    def test_C05(self) -> None:
        vals = ["yes"] * 6 + ["no"] * 3 + ["NS"] * 2 + ["OM"]
        r = outcome_rate([rec(V05=v) for v in vals], "V05", "no")
        self.assertEqual((r["N_apl"], r["N_sus"], r["principal"]), (12, 9, Fraction(3, 12)))

    def test_C06_na_in_note(self) -> None:
        rs = [rec(V12=v, V05="no") for v in ["never"] * 5 + ["frequent"] * 4 + ["NA"] * 3]
        t = contingency_e1(rs, "V12")
        self.assertEqual(t["nota"], {"NA": 3})
        self.assertEqual(set(t) - {"nota"}, {"never", "frequent"})
        self.assertEqual(marginal(rs, "V12")["NA"], 3)

    def test_C07(self) -> None:
        d = denominators([rec(V05="no", V06a="no")] * 22, "V06b")
        self.assertEqual((d.SE, d.N_apl), (22, 0))

    def test_C08_C12_presented_blank_is_om(self) -> None:
        s = session()
        for q, a in (("Q1", "remote"), ("Q2", "SYN-P01"), ("Q4", "act_g01"), ("Q5", "other")):
            s.answer(q, a)
        s.present("Q6")
        s.answer("Q9", None)
        r = submit(s)
        self.assertEqual((r["V10"], r["V08"]), ("OM", "OM"))

    def test_C09_early_submit(self) -> None:
        s = session()
        s.answer("Q1", "remote")
        r = submit(s)
        self.assertEqual((r["V12"], r["V16"]), ("AB", "SE"))

    def test_C10_se_not_ab(self) -> None:
        s = session()
        s.answer("Q1", "remote")
        s.answer("Q11a", "no")
        r = submit(s)
        self.assertEqual((r["V06b"], r["V06c"]), ("SE", "SE"))

    def test_C11_abandon_creates_nothing(self) -> None:
        s = session()
        s.answer("Q1", "remote")
        self.assertIsNone(s.abandon().record)


def he4(legal: list[tuple[int, int]], factual: list[tuple[int, int]], **kw: bool) -> str:
    leg = {f"L{i}": ItemStates(ns, pnr, 100) for i, (ns, pnr) in enumerate(legal)}
    fac = {f"F{i}": ItemStates(ns, pnr, 100, **kw) for i, (ns, pnr) in enumerate(factual)}
    return he4_state(leg, fac)


class GroupD_Sensitivity(Case):
    def test_D01_A3(self) -> None:
        vals = ["yes"] * 61 + ["no"] * 29 + ["NS"] * 14 + ["PNR"] * 9 + ["OM"] * 5 + ["AB"] * 2
        rs = [rec(V05=v) for v in vals]
        self.assertEqual(sa03_bounds(rs, "V05", "no"), (Fraction(29, 120), Fraction(59, 120)))

    def test_D02_D03(self) -> None:
        rs = [rec(V05=v) for v in ["yes"] * 8 + ["no"] * 2]
        self.assertEqual(sa03_bounds(rs, "V05", "no"), (Fraction(2, 10), Fraction(2, 10)))
        rs = [rec(V05=v) for v in ["NS"] * 6 + ["PNR"] * 4]
        self.assertEqual(sa03_bounds(rs, "V05", "no"), (Fraction(0), Fraction(1)))

    def test_D04_se_never_in_upper_bound(self) -> None:
        rs = [rec(V05="no", V06a="no")] * 40
        rs += [rec(V06b=v) for v in ["after_start"] * 30 + ["from_start"] * 30 + ["NS"] * 20]
        self.assertEqual(
            sa03_bounds(rs, "V06b", "after_start"), (Fraction(30, 80), Fraction(50, 80))
        )

    def test_D05_na_never_positive(self) -> None:
        rs = [rec(V12=v) for v in ["always"] * 2 + ["NA"] * 8]
        self.assertEqual(sa03_bounds(rs, "V12", "always"), (Fraction(1), Fraction(1)))

    def test_D06_to_D09_tenure_bands(self) -> None:
        self.assertEqual(tenure_band(6), "b2")
        self.assertEqual(tenure_band(12), "b2")
        self.assertEqual(tenure_band(12, 1), "b3")
        self.assertEqual((tenure_band(36), tenure_band(60)), ("b3", "b4"))

    def test_D10_D11_D12_he4_states(self) -> None:
        self.assertEqual(he4([(20, 10), (20, 5)], [(5, 5), (3, 2)]), "coherent")
        self.assertEqual(he4([(5, 5), (3, 2)], [(10, 10), (5, 5)]), "not_coherent")
        self.assertEqual(he4([(20, 10), (3, 2)], [(5, 5), (4, 4)]), "mixed")

    def test_D13_insufficient_base(self) -> None:
        leg = {"V04": ItemStates(5, 5, 100)}
        fac = {"V07": ItemStates(1, 1, 19), "V08": ItemStates(1, 1, 10)}
        self.assertEqual(he4_state(leg, fac), "no_evaluable")

    def test_D14_pnr_only_when_ns_missing(self) -> None:
        self.assertEqual(he4([(50, 4)], [(0, 5)], offers_ns=False), "not_coherent")

    def test_D15_small_cells_do_not_change_state(self) -> None:
        self.assertEqual(he4([(3, 2)], [(1, 0)]), "coherent")
