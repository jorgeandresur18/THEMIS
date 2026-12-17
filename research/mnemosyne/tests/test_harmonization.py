"""HARM-01, HARM-02 y PP-14 (024-B.6.1): casos positivos, negativos y límites.

Base: docs/MNEMOSYNE-S0-v0.2-HARMONIZATION-ADDENDUM.md. No modifica MNE-05/06/07.
"""

from __future__ import annotations

import hashlib
from collections import Counter

from mnemosyne_synth import instrument
from mnemosyne_synth.analysis import NotRatifiedError, denominators, marginal, v03_agg_level
from mnemosyne_synth.catalog import syn_cat_v1
from mnemosyne_synth.generator import canonical_bytes, generate, truthful_answer
from mnemosyne_synth.instrument import ITEM_BY_VAR, ITEMS, RETIRED_CODES
from mnemosyne_synth.rules import Rejection, delay_frequency, derive, validate_record

from .support import CAT, REG, Case, facts, rec


class HARM01_V12(Case):
    def test_positive_single_due_payment(self) -> None:
        self.assertEqual(delay_frequency(1, 1), "always")  # único pago vencido, tarde o adeudado
        self.assertEqual(delay_frequency(1, 0), "never")  # único pago vencido, a tiempo
        self.assertEqual(
            truthful_answer("Q13", facts(payments_due=1, payments_not_on_time=1)), "always"
        )
        self.assertValid(rec(V12="always"))
        self.assertEqual(denominators([rec(V12="always")], "V12").N_apl, 1)

    def test_positive_all_owed_counts_as_not_on_time(self) -> None:
        self.assertEqual(delay_frequency(2, 2), "always")  # SYN-07-38 (b)

    def test_limits_thresholds(self) -> None:
        cases = {
            (3, 1): "occasional",  # por debajo de la mitad
            (5, 2): "occasional",
            (2, 1): "frequent",  # exactamente la mitad
            (4, 2): "frequent",
            (5, 3): "frequent",
            (4, 3): "frequent",  # todas menos una
            (4, 4): "always",
            (12, 0): "never",
        }
        for (due, late), code in cases.items():
            self.assertEqual(delay_frequency(due, late), code, (due, late))

    def test_limit_na_only_when_known_no_due(self) -> None:
        self.assertEqual(delay_frequency(0, 0), "NA")
        self.assertEqual(
            truthful_answer("Q13", facts(payments_due=0, payments_not_on_time=0)), "NA"
        )
        rs = [rec(V12="NA"), rec(V12="never")]
        self.assertEqual(denominators(rs, "V12").N_apl, 1)  # NA fuera de N_apl

    def test_negative_unknown_is_ns_not_na(self) -> None:
        self.assertEqual(truthful_answer("Q13", facts(knows_due=False, payments_due=0)), "NS")
        self.assertEqual(truthful_answer("Q13", facts(knows_due=False, payments_due=3)), "NS")
        self.assertIsNone(derive(rec(V12="NS"), CAT).G12)

    def test_negative_na_never_inferred_from_payments_due(self) -> None:
        for due in (1, 2, 6):
            self.assertNotEqual(delay_frequency(due, 0), "NA")

    def test_negative_invalid_counts_and_codes(self) -> None:
        for due, late in ((1, 2), (-1, 0), (2, -1)):
            with self.assertRaises(ValueError):
                delay_frequency(due, late)
        self.assertRejected(rec(V12="na"), "RL-04 (a)")
        self.assertRejected(rec(V12="periodic_none"), "RL-04 (a)")

    def test_codes_and_grouping_unchanged(self) -> None:
        self.assertEqual(ITEM_BY_VAR["V12"].codes, ("never", "occasional", "frequent", "always"))
        self.assertEqual(derive(rec(V12="frequent"), CAT).G12, "high")
        self.assertEqual(derive(rec(V12="occasional"), CAT).G12, "low")


class HARM02_V14(Case):
    def test_positive_included_and_not_included(self) -> None:
        self.assertValid(rec(V14_01="included"))
        self.assertValid(rec(V14_01="not_included"))
        self.assertEqual(truthful_answer("Q15.01", facts(vacation="contemplated")), "included")
        self.assertEqual(
            truthful_answer("Q15.01", facts(vacation="not_contemplated")), "not_included"
        )

    def test_negative_retired_codes_rejected(self) -> None:
        for old in ("receives", "not_receives"):
            self.assertRejected(rec(V14_01=old), "RL-04 (a)")
            with self.assertRaises(Rejection) as ctx:
                validate_record(rec(V14_01=old), CAT, REG)
            self.assertIn("retirado", ctx.exception.detail)  # O-02: motivo explícito

    def test_negative_version_with_retired_codes(self) -> None:
        r = rec(V14_01="receives", M01a="SYN-INSTR-S0-v0.1")
        self.assertRejected(r, "RL-03")

    def test_no_reuse_of_retired_codes(self) -> None:
        current = {c for item in ITEMS for c in item.codes}
        for var, codes in RETIRED_CODES.items():
            self.assertFalse(set(codes) & current, var)

    def test_limits_na_ns(self) -> None:
        self.assertEqual(truthful_answer("Q15.01", facts(vacation="single_delivery")), "NA")
        self.assertEqual(truthful_answer("Q15.01", facts(vacation="unknown")), "NS")
        rs = [rec(V14_01="NA"), rec(V14_01="included"), rec(V14_01="NS")]
        d = denominators(rs, "V14_01")
        self.assertEqual((d.NA, d.N_apl, d.NS), (1, 2, 1))

    def test_limit_na_not_inferred_from_tenure_or_modality(self) -> None:
        for kw in ({"tenure": (1, 0)}, {"modality": "invoiced_services"}, {"aff_last": False}):
            self.assertEqual(truthful_answer("Q15.01", facts(**kw)), "included")
        self.assertValid(rec(V07="b1", V04="invoiced_services", V14_01="included"))

    def test_generator_emits_only_current_codes(self) -> None:
        data = generate(20261216, 500, syn_cat_v1())
        v14 = marginal(data.records, "V14_01")
        self.assertTrue({"included", "not_included", "NA", "NS"} <= set(v14))
        self.assertFalse({"receives", "not_receives"} & set(v14))


class Versioning(Case):
    def test_instrument_v02_not_frozen(self) -> None:
        self.assertEqual(instrument.INSTRUMENT_VERSION, "SYN-INSTR-S0-v0.2")
        self.assertFalse(instrument.FROZEN_FOR_R1)
        instrument.check_version_integrity(instrument.default_registry())
        reg = instrument.default_registry()
        self.assertTrue(reg["SYN-INSTR-S0-v0.1"].retired)
        self.assertNotEqual(reg["SYN-INSTR-S0-v0.1"].fingerprint, instrument.spec_fingerprint())

    def test_only_harm02_and_version_changed_in_reference_batch(self) -> None:
        data = generate(20261216, 500, syn_cat_v1())
        back = {"included": "receives", "not_included": "not_receives"}
        old = [
            {**r, "M01a": "SYN-INSTR-S0-v0.1", "V14_01": back.get(str(r["V14_01"]), r["V14_01"])}
            for r in data.records
        ]
        digest = hashlib.sha256(canonical_bytes(old)).hexdigest()
        self.assertEqual(digest, "e39eee3bd53a46c54e590bd2e5064f72dc65f5463fbecb9449b208137070b6d8")


class PP14Experimental(Case):
    BASES = Counter({f"act_g{n:02d}": 25 for n in range(1, 13)})

    def test_not_applied_by_default(self) -> None:
        with self.assertRaises(NotRatifiedError):
            v03_agg_level(self.BASES)

    def test_experimental_run(self) -> None:
        self.assertEqual(v03_agg_level(self.BASES, experimental=True), "N0")
        small = dict(self.BASES, act_g11=8)
        self.assertEqual(v03_agg_level(small, experimental=True), "N1")
        tiny = {k: 5 for k in self.BASES}
        self.assertEqual(v03_agg_level(tiny, experimental=True), "N3")
