"""Utilidades de prueba: filas SINTÉTICAS válidas y recorridos del instrumento."""

from __future__ import annotations

import dataclasses
import unittest
from decimal import Decimal
from typing import Any

from mnemosyne_synth.catalog import syn_cat_v1
from mnemosyne_synth.flow import Session, new_session
from mnemosyne_synth.generator import Facts
from mnemosyne_synth.instrument import (
    CONSENT_VERSION,
    INSTRUMENT_VERSION,
    default_registry,
)
from mnemosyne_synth.rules import Rejection, validate_record

CAT = syn_cat_v1()
REG = default_registry()
CURRENT = frozenset({CONSENT_VERSION})

BASE: dict[str, object] = {
    "K01": "SYN-K01-T-0001",
    "K02": "SYN-K02-T-0001",
    "M01a": INSTRUMENT_VERSION,
    "M01b": CONSENT_VERSION,
    "V17": "fixed_site",
    "V02": "SYN-P01",
    "V16": "SYN-P01-C01",
    "V03": "act_g04",
    "V04": "dependent_contract",
    "V10": "no",
    "V11": "yes",
    "V07": "b3",
    "V08": "h40",
    "V05": "yes",
    "V06a": "yes",
    "V06b": "from_start",
    "V06c": "no",
    "V09": "p2",
    "V12": "never",
    "V13": ("ss_contribution",),
    "V14_01": "included",
}


def rec(**overrides: Any) -> dict[str, object]:
    """Fila válida con sustituciones. Si V06a no es `yes`, V06b/V06c pasan a SE."""
    r = dict(BASE)
    r.update(overrides)
    if r["V06a"] != "yes":
        r.setdefault("V06b", "SE")
        if "V06b" not in overrides:
            r["V06b"] = "SE"
        if "V06c" not in overrides:
            r["V06c"] = "SE"
    if r["V17"] != "fixed_site" and "V16" not in overrides:
        r["V16"] = "SE"
    return r


def session() -> Session:
    return new_session(CAT, CURRENT)


def submit(s: Session, n: int = 1) -> dict[str, object]:
    out = s.submit(k01=f"SYN-K01-T-{n:04d}", k02=f"SYN-K02-T-{n:04d}", current_consent=CURRENT)
    if out.record is None:  # explícito: válido también con python -O
        raise AssertionError(f"envío no admitido: {out.kind}")
    return out.record


class Case(unittest.TestCase):
    def assertValid(self, r: dict[str, object]) -> None:
        validate_record(r, CAT, REG)

    def assertRejected(self, r: dict[str, object], rule: str) -> None:
        with self.assertRaises(Rejection) as ctx:
            validate_record(r, CAT, REG)
        self.assertEqual(ctx.exception.rule, rule, str(ctx.exception))


DEFAULT_FACTS = Facts(
    workplace_type="fixed_site",
    province="SYN-P01",
    canton="SYN-P01-C01",
    activity="act_g04",
    modality="dependent_contract",
    invoices=False,
    schedule="yes",
    tenure=(20, 0),
    weekly_hours=Decimal(40),
    aff_last=True,
    aff_ever=True,
    aff_from_start=True,
    aff_interrupted=False,
    gross_monthly=Decimal(600),
    payments_due=12,
    payments_not_on_time=0,
    knows_due=True,
    received_payments=True,
    deductions=("ss_contribution",),
    vacation="contemplated",
)


def facts(**kw: Any) -> Facts:
    """Hechos latentes SINTÉTICOS de un trabajo de referencia, con sustituciones."""
    return dataclasses.replace(DEFAULT_FACTS, **kw)
