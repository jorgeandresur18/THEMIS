"""MNE-07 (casos SYN-07-01 a SYN-07-43): navegación, estados y reglas del instrumento S0.

No convertidos: SYN-07-31 (retiro: su prueba sintética depende de HER-04 y MNE-11; D-19
condiciona la habilitación real), la variante de divulgación de atributos de SYN-07-32
(MNE-10, PA-23) y SYN-07-42 (incertidumbre de red; HER-06). Los casos 37 a 39 llevan las
etiquetas HARM-01 y HARM-02, aprobadas en 024-B.6.1 (complemento S0 v0.2).
"""

from __future__ import annotations

import dataclasses
from decimal import Decimal
from typing import Any

from mnemosyne_synth.analysis import check_child_table, denominators, geographic_cells
from mnemosyne_synth.catalog import equivalence_classes, search_cantons, structural_equivalences
from mnemosyne_synth.flow import FlowError, Outcome, Session
from mnemosyne_synth.generator import (
    ImportLedger,
    Job,
    Site,
    f2_eligible,
    import_batch,
    select_reference,
    site_activity,
    to_csv,
    truthful_answer,
)
from mnemosyne_synth.instrument import CONSENT_VERSION
from mnemosyne_synth.rules import (
    IND,
    NAP,
    F,
    V,
    delay_frequency,
    derive,
    hours_band,
    pay_band,
    tenure_band,
)

from .support import CAT, CURRENT, REG, Case, facts, rec, session, submit


def job(
    label: str, kind: str, hours: int, last: int = 0, start: int = 0, recall: int = 0, **kw: Any
) -> Job:
    base = Job(f"TRABAJO SINTÉTICA {label}", kind, Decimal(hours), last, start, recall)
    return dataclasses.replace(base, **kw)


def ended(out: Outcome | None) -> Outcome:
    """La sesión terminó en un filtro; nunca devuelve fila."""
    if out is None:
        raise AssertionError("se esperaba una terminación")
    return out


class EntryAndFilters(Case):
    def test_01_consent(self) -> None:
        s = Session(CAT)
        self.assertIsNone(s.decline_consent().record)
        s = Session(CAT)
        with self.assertRaises(FlowError):
            s.answer_f1("yes")  # salir sin elegir no habilita F1

    def test_02_f1(self) -> None:
        for v in ("no", "PNR"):
            s = Session(CAT)
            s.accept_consent(CONSENT_VERSION, CURRENT)
            out = ended(s.answer_f1(v))
            self.assertEqual((out.kind, out.record), ("ended_f1", None))
            with self.assertRaises(FlowError):
                s.answer_f2("yes")
        s = Session(CAT)
        s.accept_consent(CONSENT_VERSION, CURRENT)
        self.assertEqual(ended(s.answer_f1(None)).kind, "exited_f1")

    def test_03_f2(self) -> None:
        for v in ("no", "NS", "PNR"):
            s = Session(CAT)
            s.accept_consent(CONSENT_VERSION, CURRENT)
            s.answer_f1("yes")
            self.assertEqual(ended(s.answer_f2(v)).kind, "ended_f2")
        r = submit(session())
        self.assertFalse({"F1", "F2", "C1"} & set(r))

    def test_35_consent_not_current(self) -> None:
        s = Session(CAT)
        with self.assertRaises(FlowError):
            s.accept_consent("SYN-CONSENT-S0-v0.0", CURRENT)
        s = session()
        s.answer("Q1", "remote")
        out = s.submit(k01="SYN-K01-X", k02="SYN-K02-X", current_consent=frozenset({"SYN-C-v2"}))
        self.assertEqual((out.kind, out.record), ("rejected_rl01", None))


class ReferenceJob(Case):
    def test_04_f2_inclusion(self) -> None:
        for k in (
            "domestic_paid",
            "public_sector",
            "paid_internship",
            "self_employed_principal",
            "employee",
        ):
            self.assertTrue(f2_eligible(job(k, k, 100)))
        self.assertFalse(f2_eligible(job("x", "employee", 0, hours_abroad_window=Decimal(500))))
        for k in ("unpaid_internship", "volunteer", "family_unpaid", "self_employed_no_principal"):
            self.assertFalse(f2_eligible(job(k, k, 100)))
        self.assertTrue(f2_eligible(job("owed", "employee", 100, paid_agreed=True)))

    def test_05_hours_including_finished_job(self) -> None:
        a, b = job("A", "employee", 600, last=100), job("B", "employee", 400, last=360)
        self.assertIs(select_reference([b, a]), a)

    def test_06_tie_breaks(self) -> None:
        a = job("A", "employee", 400, last=200, start=10, recall=1)
        b = job("B", "employee", 400, last=300, start=50, recall=0)
        self.assertIs(select_reference([a, b]), b)
        b2 = job("B", "employee", 400, last=200, start=5, recall=0)
        self.assertIs(select_reference([a, b2]), b2)
        b3 = job("B", "employee", 400, last=200, start=10, recall=0)
        self.assertIs(select_reference([a, b3]), b3)

    def test_33_excluded_before_comparing(self) -> None:
        a = job("A", "self_employed_no_principal", 900)
        b = job("B", "employee", 240, paid_agreed=True)
        self.assertIs(select_reference([a, b]), b)

    def test_34_only_ecuador_in_window(self) -> None:
        a = job(
            "A",
            "employee",
            300,
            hours_abroad_window=Decimal(700),
            hours_ec_before_window=Decimal(200),
        )
        b = job("B", "employee", 400)
        self.assertIs(select_reference([a, b]), b)

    def test_07_40_site_activity(self) -> None:
        self.assertEqual(
            site_activity([Site("act_g10", Decimal(300), 5), Site("act_g09", Decimal(100), 9)]),
            "act_g10",
        )
        self.assertEqual(
            site_activity([Site("act_g10", Decimal(200), 5), Site("act_g09", Decimal(200), 9)]),
            "act_g09",
        )
        self.assertEqual(site_activity([Site("NS", Decimal(300), 5)]), "NS")


class TerritoryNavigation(Case):
    def test_08_change_province_clears_canton(self) -> None:
        s = session()
        s.answer("Q1", "fixed_site")
        s.answer("Q2", "SYN-P01")
        s.answer("Q3", "SYN-P01-C01")
        s.answer("Q2", "SYN-P02")
        self.assertNotIn("Q3", s.answers)
        self.assertEqual(submit(s)["V16"], "AB")
        s = session()
        s.answer("Q1", "fixed_site")
        s.answer("Q2", "SYN-P01")
        s.answer("Q3", "SYN-P01-C01")
        s.answer("Q2", "SYN-P02")
        s.present("Q3")
        r = submit(s)
        self.assertEqual(r["V16"], "OM")
        r["V16"] = "SYN-P01-C01"  # forzar el cantón anterior
        self.assertRejected(r, "RL-04 (e)")

    def test_09_remote(self) -> None:
        for q2, region in (
            ("SYN-P01", "SYN-R1"),
            ("NS", "region_unknown"),
            ("PNR", "region_unknown"),
        ):
            s = session()
            s.answer("Q1", "remote")
            s.answer("Q2", q2)
            self.assertFalse(s.is_enabled("Q3"))
            r = submit(s)
            self.assertEqual((r["V16"], derive(r, CAT).V01), ("SE", region))

    def test_10_multi_province(self) -> None:
        for q1 in ("itinerant", "no_fixed_site"):
            s = session()
            s.answer("Q1", q1)
            s.answer("Q2", "multi_province")
            r = submit(s)
            self.assertValid(r)
            self.assertEqual((r["V16"], derive(r, CAT).V01), ("SE", "region_multi"))
        self.assertRejected(rec(V02="multi_province", V16="SE"), "RL-04 (f)")

    def test_10b_changing_q1_invalidates_multi_province(self) -> None:
        s = session()
        s.answer("Q1", "itinerant")
        s.answer("Q2", "multi_province")
        s.answer("Q1", "fixed_site")
        self.assertNotIn("Q2", s.answers)

    def test_11_pnr_and_omitted_q1(self) -> None:
        s = session()
        s.answer("Q1", "PNR")
        r = submit(s)
        self.assertEqual((r["V02"], r["V16"]), ("SE", "SE"))
        s = session()
        s.answer("Q1", None)
        s.answer("Q2", "SYN-P01")
        r = submit(s)
        self.assertEqual((r["V17"], r["V02"], r["V16"]), ("OM", "SYN-P01", "SE"))
        self.assertValid(r)

    def test_12_special_and_unknown(self) -> None:
        for q2 in ("special_or_undetermined", "NS", "PNR", None):
            s = session()
            s.answer("Q1", "fixed_site")
            s.answer("Q2", q2)
            self.assertFalse(s.is_enabled("Q3"))
            r = submit(s)
            self.assertEqual(derive(r, CAT).V01, "region_unknown")
        self.assertRejected(rec(V02="SYN-ZND-01", V16="SE"), "RL-04 (h)")

    def test_13_36_search(self) -> None:
        self.assertEqual(search_cantons(CAT, "SYN-P01", "localidad sintetica a1"), ["SYN-P01-C01"])
        self.assertEqual(search_cantons(CAT, "SYN-P02", "localidad sintetica a1"), [])
        self.assertEqual(search_cantons(CAT, "SYN-P01", "SIN COINCIDENCIA"), [])
        self.assertRejected(rec(V16="SYN-ZND-01"), "RL-04 (h)")

    def test_32_43_equivalences(self) -> None:
        chk = check_child_table({"SYN-P01-C01": 25, "SYN-P01-C02": 4, "SYN-P01-C03": 7})
        self.assertIn("SYN-P01-C01", chk.complementary)
        classes = equivalence_classes(structural_equivalences(CAT))
        cells = geographic_cells(["SYN-R4", "SYN-P05", "SYN-P05-C01"], classes)
        self.assertEqual(len(cells), 1)


class Affiliation(Case):
    def test_14_trajectory(self) -> None:
        d = derive(rec(V05="no", V06b="after_start", V06c="yes"), CAT)
        self.assertEqual((d.E3, d.E4, d.CD4, d.P, d.E1), (V, V, V, "P3", V))
        for v in ("NS", "PNR"):
            self.assertEqual(derive(rec(V05=v, V06b="after_start", V06c="yes"), CAT).E1, IND)

    def test_15_q11a_not_yes(self) -> None:
        for v, expected in (("no", NAP), ("NS", IND), ("PNR", IND), ("OM", IND)):
            s = session()
            s.answer("Q1", "remote")
            s.answer("Q11a", None if v == "OM" else v)
            r = submit(s)
            self.assertEqual((r["V06b"], r["V06c"]), ("SE", "SE"))
            self.assertEqual(derive(r, CAT).CD4, expected)

    def test_16_change_and_return(self) -> None:
        s = session()
        s.answer("Q1", "remote")
        s.answer("Q11a", "yes")
        s.answer("Q11b", "NS")
        s.answer("Q11c", "yes")
        d = derive(_clone_submit(s), CAT)
        self.assertEqual((d.E3, d.E4, d.CD4, d.P), (IND, V, V, "P5"))
        s.answer("Q11a", "no")
        self.assertFalse({"Q11b", "Q11c"} & (set(s.answers) | s.presented))
        s.answer("Q11a", "yes")
        r = submit(s)
        self.assertEqual((r["V06b"], r["V06c"]), ("AB", "AB"))

    def test_17_il1_kept(self) -> None:
        r = rec(V05="yes", V06a="no")
        self.assertValid(r)
        self.assertTrue(derive(r, CAT).IL1)

    def test_18_cd5(self) -> None:
        self.assertEqual(derive(rec(V05="no", V06a="no", V13=("ss_contribution",)), CAT).CD5, V)
        self.assertEqual(derive(rec(V05="no", V13=("ss_contribution",)), CAT).CD5, F)

    def test_41_loss_without_reactivation(self) -> None:
        d = derive(rec(V05="no", V06b="from_start", V06c="yes"), CAT)
        self.assertEqual((d.E1, d.E4, d.CD4, d.P), (V, V, V, "P2"))
        d = derive(rec(V05="yes", V06b="from_start", V06c="no"), CAT)
        self.assertEqual((d.E1, d.E4, d.CD4), (F, F, F))


def _clone_submit(s: Session) -> dict[str, object]:
    import copy

    return submit(copy.deepcopy(s), 99)


class ItemsAndBands(Case):
    def test_19_coexistence(self) -> None:
        r = rec(V04="dependent_contract", V10="yes", V11="yes", V08="variable")
        d = derive(r, CAT)
        self.assertEqual((d.CD1, d.CD2, d.JV, d.IL1), (V, IND, True, False))

    def test_20_deductions(self) -> None:
        for bad in (
            ("ss_contribution", "none"),
            ("ss_contribution", "NS"),
            ("ss_contribution", "PNR"),
        ):
            self.assertRejected(rec(V13=bad), "RL-04 (d)")
        self.assertValid(rec(V13=("ss_contribution", "other_explained")))

    def test_21_bands(self) -> None:
        self.assertEqual([tenure_band(m) for m in (6, 12, 36, 60)], ["b2", "b2", "b3", "b4"])
        hours = ["19.5", "20", "39.5", "40", "40.5", "48", "48.5"]
        self.assertEqual(
            [hours_band(Decimal(h)) for h in hours],
            ["h_lt20", "h20_39", "h20_39", "h40", "h41_48", "h41_48", "h_gt48"],
        )

    def test_22_pay(self) -> None:
        amounts = ["481.99", "482", "723", "964", "1446"]
        self.assertEqual([pay_band(Decimal(a)) for a in amounts], ["p1", "p2", "p3", "p4", "p5"])
        self.assertEqual(truthful_answer("Q12", facts(gross_monthly=None)), "NS")

    def test_23_states_kept_apart(self) -> None:
        rs = [rec(V09="NS", V12="NA", V14_01="PNR"), rec(V14_01="NS")]
        self.assertEqual(denominators(rs, "V12").N_apl, 1)
        self.assertEqual([r["V14_01"] for r in rs], ["PNR", "NS"])

    def test_37_HARM01_single_due_payment(self) -> None:
        self.assertEqual(delay_frequency(1, 1), "always")
        self.assertEqual(delay_frequency(1, 0), "never")
        self.assertEqual(derive(rec(V12="always"), CAT).G12, "high")
        self.assertEqual(derive(rec(V12="never"), CAT).G12, "low")

    def test_38_HARM01_no_payments_received(self) -> None:
        self.assertEqual(
            truthful_answer("Q13", facts(payments_due=0, payments_not_on_time=0)), "NA"
        )
        self.assertEqual(
            truthful_answer("Q13", facts(payments_due=2, payments_not_on_time=2)), "always"
        )
        self.assertEqual(truthful_answer("Q13", facts(knows_due=False)), "NS")
        self.assertEqual(truthful_answer("Q14", facts(received_payments=False)), "NS")
        self.assertEqual(truthful_answer("Q14", facts(deductions=())), ("none",))

    def test_39_HARM02_benefit_contemplated(self) -> None:
        got = [
            truthful_answer("Q15.01", facts(vacation=v))
            for v in ("contemplated", "not_contemplated", "unknown", "single_delivery")
        ]
        self.assertEqual(got, ["included", "not_included", "NS", "NA"])


class Submission(Case):
    def test_24_abandon(self) -> None:
        s = session()
        s.answer("Q1", "remote")
        s.present("Q12")
        self.assertIsNone(s.abandon().record)

    def test_25_early_submit(self) -> None:
        s = session()
        s.answer("Q1", "remote")
        s.answer("Q10", "no")
        s.present("Q12")
        r = submit(s)
        self.assertEqual((r["V05"], r["V09"]), ("no", "OM"))
        self.assertEqual((r["V12"], r["V13"], r["V14_01"]), ("AB", "AB", "AB"))
        self.assertEqual(r["M01b"], CONSENT_VERSION)

    def test_26_empty_submission(self) -> None:
        r = submit(session())
        self.assertValid(r)  # RL-05: se conserva
        self.assertEqual((r["V17"], r["V02"], r["V16"]), ("AB", "AB", "SE"))
        self.assertEqual((r["V06a"], r["V06b"], r["V06c"]), ("AB", "SE", "SE"))
        d = derive(r, CAT)
        self.assertEqual((d.V01, d.E3, d.E4, d.CD4), ("region_unknown", NAP, NAP, IND))

    def test_27_28(self) -> None:
        s = session()
        s.answer("Q1", "fixed_site")
        self.assertEqual((lambda r: (r["V02"], r["V16"]))(submit(s)), ("AB", "SE"))
        s = session()
        s.answer("Q1", "remote")
        s.answer("Q11a", "yes")
        s.present("Q11b")
        r = submit(s)
        self.assertEqual((r["V06b"], r["V06c"]), ("OM", "AB"))
        self.assertEqual(derive(r, CAT).CD4, IND)

    def test_29_rejections(self) -> None:
        for col, rule in (
            ("M02", "RL-04 (g)"),
            ("alias", "RL-04 (b)"),
            ("organization", "RL-04 (b)"),
            ("national_id", "RL-04 (b)"),
        ):
            r = rec()
            r[col] = "SYN-VALOR"
            self.assertRejected(r, rule)
        self.assertRejected(rec(M01a="SYN-INSTR-S0-v0.0", M01b="SYN-CONSENT-S0-v0.0"), "RL-03")

    def test_30_duplicates(self) -> None:
        a = rec()
        b = dict(a, K01="SYN-K01-T-0002")  # mismo envío reintentado: misma K02
        c = dict(a, K01="SYN-K01-T-0003", K02="SYN-K02-T-0003")  # contenido idéntico, otro envío
        res = import_batch(to_csv([a, b, c]), CAT, REG, ImportLedger())
        self.assertEqual((len(res.accepted), res.duplicates), (2, [2]))
