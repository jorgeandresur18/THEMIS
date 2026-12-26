"""Organizaciones y respuestas FICTICIAS para el prototipo de clasificación (037).

Todo es sintético: referencias ``SYN-ORG-…`` (en lugar del HMAC real) y nombres «ORGANIZACIÓN
SINTÉTICA …» (RB-14). Cada organización tiene una tasa latente por variable desfavorable; las
respuestas usan los códigos de S1 v0.4, incluidos los estados no sustantivos.
"""

from __future__ import annotations

import random
from dataclasses import dataclass

ACTIVITIES = tuple(f"act_g{n:02d}" for n in range(1, 13))
NONSUBSTANTIVE = ("NS", "PNR", "OM", "AB")


@dataclass(frozen=True)
class Organisation:
    ref: str
    name: str
    activity: str
    rates: tuple[tuple[str, float], ...]  # (variable, tasa latente de la respuesta desfavorable)

    def rate(self, variable: str) -> float:
        return dict(self.rates)[variable]


VARIABLES = ("V05", "V12", "V14_02", "V14_03", "V14_01", "V13")


def organisations(
    count: int, seed: int, *, fixed: dict[str, float] | None = None
) -> list[Organisation]:
    """``fixed`` da la misma tasa a todas las organizaciones (para medir falsas clasificaciones)."""
    rng = random.Random(seed)
    out = []
    for n in range(1, count + 1):
        rates = tuple(
            (v, fixed[v] if fixed is not None else rng.betavariate(2, 5)) for v in VARIABLES
        )
        out.append(
            Organisation(
                f"SYN-ORG-{n:04d}", f"ORGANIZACIÓN SINTÉTICA {n:04d}", rng.choice(ACTIVITIES), rates
            )
        )
    return out


def _answer(rng: random.Random, variable: str, adverse: bool) -> object:
    if rng.random() < 0.1:  # estados no sustantivos o específicos, fuera del denominador
        extra: tuple[str, ...] = NONSUBSTANTIVE
        if variable in ("V12", "V14_01", "V14_02", "V14_03"):
            extra += ("NA",)
        if variable in ("V14_02", "V14_03"):
            extra += ("not_due_yet",)
        return rng.choice(extra)
    if variable == "V05":
        return "no" if adverse else "yes"
    if variable == "V12":
        return (
            rng.choice(("frequent", "always")) if adverse else rng.choice(("never", "occasional"))
        )
    if variable in ("V14_02", "V14_03"):
        return "not_received" if adverse else "received"
    if variable == "V14_01":
        return "not_included" if adverse else "included"
    # V13, selección múltiple
    if adverse:
        return sorted({"other_unexplained", *rng.sample(("ss_contribution", "other_explained"), 1)})
    return rng.choice((["ss_contribution"], ["ss_contribution", "other_explained"], ["none"]))


def responses(
    orgs: list[Organisation], seed: int, *, per_org: tuple[int, int] = (3, 60)
) -> list[dict[str, object]]:
    """Filas ficticias: la referencia de la organización (``ORG``), V20 y las seis variables."""
    rng = random.Random(seed)
    rows: list[dict[str, object]] = []
    for org in orgs:
        for _ in range(rng.randint(*per_org)):
            row: dict[str, object] = {"ORG": org.ref, "V20": org.activity}
            for v in VARIABLES:
                row[v] = _answer(rng, v, rng.random() < org.rate(v))
            rows.append(row)
    return rows
