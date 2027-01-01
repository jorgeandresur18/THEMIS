"""Provisional results of the private panel (056). Standard library only; no database.

Everything here is computed from the aggregates of ``monitor`` (r0012): one variable at a time and
the class counts of a configuration, never a response. The definitions are the protocol's, not
new ones:

- Denominators (protocol §13.2): ``N`` is the number of stored responses (the provisional
  ``N_val``: the definitive one is computed on the frozen snapshot, RB-17); ``N_apl(v) = N - NA -
  SE``; ``N_sus(v) = N_apl - NS - PNR - OM - AB``. Values over ``N_apl`` with NS, PNR, OM and AB in
  rows of their own (principal); over ``N_sus`` «entre respuestas sustantivas» (secondary); NA and
  SE describe applicability over ``N`` and are not missing data. A base of 0 is «n.c.».
- Configurations and evidence components (§7.3, T-02, T-08, T-15): E1 to E4 classify one item with
  ``rules._binary``; CD-3, CD-4 and CD-5 arrive classified by ``monitor.indicator``. V over
  ``N_apl(CD)``, I in its own row, secondary over ``N_det`` (V + F), NAp in a note.
- Uncertainty: the limits of SA-03 (§13.5.1), «límites bajo supuestos extremos; no es
  estimación», for E1 to E4, CD-3 and CD-4. No confidence interval or standard error (§13.7).
- Experimental reading (§14, RF-39; APO-07 and APO-08 pending): T, I and F are the shares of the
  classes V, I and F over ``N_apl``, shown apart from the descriptive results, never as a
  probability, a truthfulness of the participant or a legal finding, and never published.

With a base under the disclosure threshold (k = 10, D-23) no share is produced: «Información
insuficiente».
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from fractions import Fraction

from ..domain.rules import IND, NAP, F, V, _binary
from .questions import PROVENANCE, QUESTION_BY_VAR, STATE_LABELS, Question

THRESHOLD = 10
MISSING_STATES: tuple[str, ...] = ("NS", "PNR", "OM", "AB")
APPLICABILITY_STATES: tuple[str, ...] = ("NA", "SE")
UNKNOWN, OMITTED = "I_UNK", "I_OMIT"
# Items whose codes come from a catalogue (DPA 2026, CIUO 08) rather than a fixed list.
CATALOGUE = frozenset({"V02", "V21"})
INSUFFICIENT = "Información insuficiente"
NOT_COMPUTABLE = "n.c. (sin base)"


@dataclass(frozen=True)
class Row:
    code: str
    label: str
    n: int
    # Share over the row's base; None when the base is 0 (n.c.).
    share: Fraction | None
    secondary: Fraction | None = None


@dataclass(frozen=True)
class Distribution:
    question: Question
    total: int
    n_apl: int
    n_sus: int
    values: tuple[Row, ...]
    missing: tuple[Row, ...]
    applicability: tuple[Row, ...]
    provenance: tuple[Row, ...]
    # Responses that do not hold the item at all (another version); 0 in R1.
    absent: int

    @property
    def small(self) -> bool:
        return self.n_apl < THRESHOLD


def _share(n: int, base: int) -> Fraction | None:
    return Fraction(n, base) if base > 0 else None


def distribution(
    question: Question,
    counts: Mapping[str, int],
    total: int,
    *,
    labels: Mapping[str, str] | None = None,
    answered_sets: int | None = None,
    provenance: Mapping[str, int] | None = None,
) -> Distribution:
    """Marginal of one item (T-01) with the denominators of §13.2.

    ``labels`` names catalogue codes (provinces, CIUO groups). ``answered_sets`` is, for the
    multiple-answer item, the number of responses holding a set of codes (``monitor.shape``).
    """
    names = {**question.labels, **(labels or {})}
    states = {s: int(counts.get(s, 0)) for s in (*MISSING_STATES, *APPLICABILITY_STATES)}
    substantive = {c: int(n) for c, n in counts.items() if c not in states and int(n) > 0}
    held = sum(states.values()) + (
        answered_sets if question.multi and answered_sets is not None else sum(substantive.values())
    )
    absent = max(0, total - held)
    n_apl = total - states["NA"] - states["SE"]
    n_sus = n_apl - sum(states[s] for s in MISSING_STATES) - absent
    if question.variable in CATALOGUE:
        # Provinces and CIUO groups: the ones present, by count; the fixed codes after them.
        extra = [c for c in substantive if c not in question.labels]
        order = sorted(extra, key=lambda c: (-substantive[c], c)) + list(question.order)
    else:
        # Fixed options in the order of the form, each one shown even with 0 responses.
        order = list(question.order) + sorted(c for c in substantive if c not in question.order)
    values = tuple(
        Row(
            code,
            names.get(code, code),
            substantive.get(code, 0),
            _share(substantive.get(code, 0), n_apl),
            _share(substantive.get(code, 0), n_sus),
        )
        for code in order
        if code in substantive or code in question.labels
    )
    missing = tuple(
        Row(s, STATE_LABELS[s], states[s], _share(states[s], n_apl))
        for s in MISSING_STATES
        if s in question.states
    )
    if absent:
        missing += (Row("ABSENT", "Sin el ítem (otra versión del instrumento)", absent, None),)
    applicability = tuple(
        Row(
            s,
            (question.na_label or STATE_LABELS[s]) if s == "NA" else STATE_LABELS[s],
            states[s],
            _share(states[s], total),
        )
        for s in APPLICABILITY_STATES
        if s in question.states
    )
    prov = tuple(
        Row(code, PROVENANCE.get(code, code), int(n), _share(int(n), total))
        for code, n in sorted((provenance or {}).items())
    )
    return Distribution(question, total, n_apl, n_sus, values, missing, applicability, prov, absent)


# --- Configurations and evidence components (protocol §7.3 and §14) ---------------------


@dataclass(frozen=True)
class Definition:
    code: str
    title: str
    rule: str
    # What V means in words, for the experimental reading.
    reading: str
    bounds: bool  # SA-03 applies (T-02, T-08); not for CD-5 (T-15)
    note: str | None = None


DEFINITIONS: tuple[Definition, ...] = (
    Definition(
        "E1",
        "Sin afiliación declarada en el último estado",
        "V05 = No (V); V05 = Sí (F); NS, PNR, OM o AB (I)",
        "respuestas que declaran no estar afiliadas por ese trabajo",
        True,
    ),
    Definition(
        "E2",
        "Sin afiliación declarada durante toda la relación",
        "V06a = No (V); V06a = Sí (F); NS, PNR, OM o AB (I)",
        "respuestas que declaran no haber estado afiliadas nunca durante ese trabajo",
        True,
        "V06a = Sí incluye las derivadas de V05 = Sí (no preguntadas).",
    ),
    Definition(
        "E3",
        "Afiliación iniciada después del inicio",
        "V06b = Después del inicio (V); Desde el inicio (F); salto SE (NAp)",
        "respuestas que declaran una afiliación iniciada después de empezar",
        True,
        "Condicional a V06a = Sí.",
    ),
    Definition(
        "E4",
        "Interrupciones de afiliación declaradas",
        "V06c = Sí (V); V06c = No (F); salto SE (NAp)",
        "respuestas que declaran tiempo sin afiliación tras la primera",
        True,
        "Condicional a V06a = Sí.",
    ),
    Definition(
        "CD-3",
        "Contrato como empleado sin afiliación declarada en el último estado",
        "(V04 = Me contrataron como empleado o empleada) AND E1",
        "respuestas con contrato declarado de empleado y sin afiliación declarada",
        True,
        "No mide subordinación: combina la modalidad declarada y el último estado.",
    ),
    Definition(
        "CD-4",
        "Afiliación tardía o interrumpida declarada",
        "E3 OR E4; no aplica si V06a = No (§7.3.2)",
        "respuestas con afiliación tardía o interrumpida declarada",
        True,
    ),
    Definition(
        "CD-5",
        "Señal de revisión: descuento de aporte sin afiliación en ningún momento",
        "(V13 incluye el aporte al IESS) AND E2",
        "respuestas que declaran un descuento de aporte y ninguna afiliación",
        False,
        "Indicador de calidad de los datos (T-15), no de condiciones de trabajo.",
    ),
)
DEFINITION_BY_CODE: Mapping[str, Definition] = {d.code: d for d in DEFINITIONS}
# E1 to E4: (variable, true code, false code); one item each, classified from its marginal.
SINGLE: Mapping[str, tuple[str, str, str]] = {
    "E1": ("V05", "no", "yes"),
    "E2": ("V06a", "no", "yes"),
    "E3": ("V06b", "after_start", "from_start"),
    "E4": ("V06c", "yes", "no"),
}
CONFIGURATIONS: tuple[str, ...] = ("CD-3", "CD-4", "CD-5")
# CD-1 and CD-2 read V04 = «Servicios con factura» against every other code, and S1 v0.4 added
# «servicios sin factura acordada» (D32-14): that derivation has not been reviewed for S1.
NOT_REVIEWED: tuple[tuple[str, str], ...] = (
    ("CD-1", "Factura y horario fijado"),
    ("CD-2", "Factura, horario fijado y jornada de 40 h o más"),
)


@dataclass(frozen=True)
class Indicator:
    definition: Definition
    v: int
    f: int
    nap: int
    unknown: int
    omitted: int

    @property
    def total(self) -> int:
        return self.v + self.f + self.nap + self.unknown + self.omitted

    @property
    def indeterminate(self) -> int:
        return self.unknown + self.omitted

    @property
    def n_apl(self) -> int:
        return self.total - self.nap

    @property
    def n_det(self) -> int:
        return self.v + self.f

    @property
    def sufficient(self) -> bool:
        return self.n_apl >= THRESHOLD

    def over_apl(self, n: int) -> Fraction | None:
        return _share(n, self.n_apl) if self.sufficient else None

    @property
    def conventional(self) -> Fraction | None:
        """Secondary proportion (V among determinate answers), the usual percentage."""
        return _share(self.v, self.n_det) if self.n_det >= THRESHOLD else None

    @property
    def limits(self) -> tuple[Fraction, Fraction] | None:
        """SA-03: [V / base, (V + I) / base]; not an estimate."""
        if not (self.definition.bounds and self.sufficient):
            return None
        return Fraction(self.v, self.n_apl), Fraction(self.v + self.indeterminate, self.n_apl)


def single_indicator(code: str, counts: Mapping[str, int], total: int) -> Indicator:
    """E1 to E4 from the marginal of their item, with ``rules._binary`` (class R derivation)."""
    variable, true_code, false_code = SINGLE[code]
    classes = {V: 0, F: 0, NAP: 0, UNKNOWN: 0, OMITTED: 0}
    held = 0
    for value, n in counts.items():
        held += int(n)
        kind = _binary(value, true_code, (false_code,))
        if kind == IND:
            kind = OMITTED if value in ("OM", "AB") else UNKNOWN
        classes[kind] += int(n)
    classes[OMITTED] += max(0, total - held)  # absent: treated as not answered
    return Indicator(
        DEFINITION_BY_CODE[code],
        classes[V],
        classes[F],
        classes[NAP],
        classes[UNKNOWN],
        classes[OMITTED],
    )


def configuration(code: str, classes: Mapping[str, int]) -> Indicator:
    return Indicator(
        DEFINITION_BY_CODE[code],
        int(classes.get("V", 0)),
        int(classes.get("F", 0)),
        int(classes.get("NAP", 0)),
        int(classes.get(UNKNOWN, 0)),
        int(classes.get(OMITTED, 0)),
    )


def indicators(
    marginals: Mapping[str, Mapping[str, int]],
    classes: Mapping[str, Mapping[str, int]],
    total: int,
) -> tuple[Indicator, ...]:
    out = [single_indicator(code, marginals.get(SINGLE[code][0], {}), total) for code in SINGLE]
    out += [configuration(code, classes.get(code, {})) for code in CONFIGURATIONS]
    return tuple(out)


def percent(value: Fraction | None) -> str:
    """Spanish percentage with one decimal; ``n.c.`` without base."""
    if value is None:
        return NOT_COMPUTABLE
    return f"{float(value * 100):.1f}".replace(".", ",") + " %"


def question(variable: str) -> Question:
    return QUESTION_BY_VAR[variable]
