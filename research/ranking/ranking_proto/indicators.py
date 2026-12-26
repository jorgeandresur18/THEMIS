"""Indicadores por organización y clasificación en grupos (propuesta 037, §3 a §5).

Cada indicador se calcula y se clasifica por separado: no hay puntuación compuesta (RB-13).
El resultado describe lo declarado; nunca determina un incumplimiento.
"""

from __future__ import annotations

import math
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from enum import Enum


@dataclass(frozen=True)
class Indicator:
    code: str
    label: str
    variable: str
    adverse: frozenset[str]  # respuestas que cuentan en el numerador
    valid: frozenset[str]  # respuestas que cuentan en el denominador
    multi: bool = False  # V13: lista de códigos


INDICATORS: tuple[Indicator, ...] = (
    Indicator(
        "IND-AFI",
        "Personas que declaran no estar afiliadas al IESS por ese trabajo",
        "V05",
        frozenset({"no"}),
        frozenset({"yes", "no"}),
    ),
    Indicator(
        "IND-PAG",
        "Personas que declaran pagos fuera de plazo la mitad de las veces o más",
        "V12",
        frozenset({"frequent", "always"}),
        frozenset({"never", "occasional", "frequent", "always"}),
    ),
    Indicator(
        "IND-D13",
        "Personas que declaran no haber recibido el décimo tercer sueldo",
        "V14_02",
        frozenset({"not_received"}),
        frozenset({"received", "not_received"}),
    ),
    Indicator(
        "IND-D14",
        "Personas que declaran no haber recibido el décimo cuarto sueldo",
        "V14_03",
        frozenset({"not_received"}),
        frozenset({"received", "not_received"}),
    ),
    Indicator(
        "IND-VAC",
        "Personas que declaran un trabajo sin vacaciones pagadas",
        "V14_01",
        frozenset({"not_included"}),
        frozenset({"included", "not_included"}),
    ),
    Indicator(
        "IND-DES",
        "Personas que declaran descuentos que no les explicaron",
        "V13",
        frozenset({"other_unexplained"}),
        frozenset({"ss_contribution", "other_explained", "other_unexplained", "none"}),
        multi=True,
    ),
)


class Tier(Enum):
    MORE = "Más reportes que la referencia"
    INDISTINCT = "Sin diferencia distinguible"
    LESS = "Menos reportes que la referencia"


@dataclass(frozen=True)
class Result:
    org: str
    n: int
    shrunk: float  # solo para el orden interno
    low: float
    high: float
    reference: float
    tier: Tier


def classify(indicator: Indicator, answer: object) -> bool | None:
    """True si cuenta en el numerador, False si solo en el denominador, None si queda fuera."""
    if indicator.multi:
        if not isinstance(answer, list) or not answer or not set(answer) <= indicator.valid:
            return None
        return bool(indicator.adverse & set(answer))
    if not isinstance(answer, str) or answer not in indicator.valid:
        return None
    return answer in indicator.adverse


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    if n <= 0:
        raise ValueError("n debe ser positivo")
    p = k / n
    centre = p + z * z / (2 * n)
    margin = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    denominator = 1 + z * z / n
    return max(0.0, (centre - margin) / denominator), min(1.0, (centre + margin) / denominator)


def shrink(k: int, n: int, reference: float, strength: float) -> float:
    """Media posterior beta-binomial con la referencia como media previa."""
    return (k + strength * reference) / (n + strength)


def counts(
    rows: Iterable[Mapping[str, object]], indicator: Indicator, key: str = "ORG"
) -> dict[str, tuple[int, int]]:
    out: dict[str, tuple[int, int]] = {}
    for row in rows:
        verdict = classify(indicator, row.get(indicator.variable))
        if verdict is None:
            continue
        group = str(row[key])
        k, n = out.get(group, (0, 0))
        out[group] = (k + int(verdict), n + 1)
    return out


@dataclass(frozen=True)
class Evaluation:
    indicator: Indicator
    results: tuple[Result, ...]
    suppressed: int  # organizaciones con datos insuficientes


def evaluate(
    rows: list[dict[str, object]],
    indicator: Indicator,
    *,
    n_min: int = 10,
    z: float = 1.96,
    strength: float = 10.0,
    by_activity: bool = False,
) -> Evaluation:
    per_org = counts(rows, indicator)
    if by_activity:
        activity = {str(r["ORG"]): str(r["V20"]) for r in rows}
        refs = {g: k / n for g, (k, n) in counts(rows, indicator, "V20").items()}
        reference_of = {org: refs[activity[org]] for org in per_org}
    else:
        k_all = sum(k for k, _ in per_org.values())
        n_all = sum(n for _, n in per_org.values())
        overall = k_all / n_all if n_all else 0.0
        reference_of = dict.fromkeys(per_org, overall)
    results = []
    suppressed = 0
    for org, (k, n) in sorted(per_org.items()):
        if n < n_min:
            suppressed += 1
            continue
        ref = reference_of[org]
        low, high = wilson(k, n, z)
        tier = Tier.MORE if low > ref else Tier.LESS if high < ref else Tier.INDISTINCT
        results.append(Result(org, n, shrink(k, n, ref, strength), low, high, ref, tier))
    return Evaluation(indicator, tuple(results), suppressed)
