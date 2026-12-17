"""Denominadores, marginales, SA-03, HE-4 y oráculos de agregación (solo sintéticos).

Fuentes: protocolo v0.1 §§6.2, 13.2, 13.5.1 y 15.2; diccionario v0.1 §§4, 11.2.1;
especificación territorial §5. Las proporciones se expresan con ``Fraction`` exacta;
una base nula devuelve ``NC`` («no calculable»), nunca 0 %.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from fractions import Fraction

from .catalog import Catalog
from .instrument import AB, ITEM_BY_VAR, NA, NONSUBSTANTIVE_APPLICABLE, NS, OM, PNR, SE
from .rules import IND, NAP, F, V, derive

Record = Mapping[str, object]
NC = "n.c."


def ratio(num: int, den: int) -> Fraction | str:
    return NC if den == 0 else Fraction(num, den)


def _key(value: object) -> str:
    if isinstance(value, (tuple, list)):
        return "+".join(value)
    return str(value)


def marginal(records: Sequence[Record], variable: str) -> Counter[str]:
    """T-01: cada valor o estado sobre ``N_val``; la suma es ``N_val``."""
    return Counter(_key(r[variable]) for r in records)


@dataclass(frozen=True)
class Denominators:
    N_val: int
    NA: int
    SE: int
    NS: int
    PNR: int
    OM: int
    AB: int

    @property
    def N_apl(self) -> int:
        return self.N_val - self.NA - self.SE

    @property
    def N_sus(self) -> int:
        return self.N_apl - self.NS - self.PNR - self.OM - self.AB


def denominators(records: Sequence[Record], variable: str) -> Denominators:
    m = marginal(records, variable)
    return Denominators(len(records), m[NA], m[SE], m[NS], m[PNR], m[OM], m[AB])


def outcome_rate(records: Sequence[Record], variable: str, positive: str) -> dict[str, object]:
    """Proporción principal (sobre ``N_apl``) y secundaria (sobre ``N_sus``)."""
    d = denominators(records, variable)
    pos = marginal(records, variable)[positive]
    return {
        "positive": pos,
        "N_apl": d.N_apl,
        "N_sus": d.N_sus,
        "principal": ratio(pos, d.N_apl),
        "secondary": ratio(pos, d.N_sus),
    }


def sa03_bounds(records: Sequence[Record], variable: str, positive: str) -> tuple[object, object]:
    """SA-03 para E1-E4: [V/base; (V + NS + PNR + OM + AB)/base]."""
    d = denominators(records, variable)
    pos = marginal(records, variable)[positive]
    unknown = d.NS + d.PNR + d.OM + d.AB
    return ratio(pos, d.N_apl), ratio(pos + unknown, d.N_apl)


@dataclass(frozen=True)
class ConfigSummary:
    V: int
    F: int
    IND: int
    NAp: int
    JV: int

    @property
    def N_apl(self) -> int:
        return self.V + self.F + self.IND

    @property
    def N_det(self) -> int:
        return self.V + self.F

    def principal(self) -> Fraction | str:
        return ratio(self.V, self.N_apl)

    def secondary(self) -> Fraction | str:
        return ratio(self.V, self.N_det)

    def sa03(self) -> tuple[object, object]:
        return ratio(self.V, self.N_apl), ratio(self.V + self.IND, self.N_apl)


def summarize_states(states: Iterable[str], jv: int = 0) -> ConfigSummary:
    c = Counter(states)
    unknown = set(c) - {V, F, IND, NAP}
    if unknown:
        raise ValueError(f"estados lógicos desconocidos: {unknown}")
    return ConfigSummary(c[V], c[F], c[IND], c[NAP], jv)


def configuration(records: Sequence[Record], cat: Catalog, name: str) -> ConfigSummary:
    derived = [derive(r, cat) for r in records]
    states = [getattr(d, name) for d in derived]
    jv = sum(1 for d in derived if d.JV) if name == "CD2" else 0
    return summarize_states(states, jv)


def contingency_e1(records: Sequence[Record], x: str) -> dict[str, object]:
    """Tabla V05 × X (uso 5 de §13.2): filas sustantivas, fila «sin valor sustantivo»;
    NA y SE de X en nota. Denominador de fila: ``N_apl(V05; X = x)``."""
    rows: dict[str, list[Record]] = {}
    note = Counter[str]()
    for r in records:
        xv = r[x]
        if xv in (NA, SE):
            note[str(xv)] += 1
            continue
        key = "sin_valor_sustantivo" if xv in NONSUBSTANTIVE_APPLICABLE else _key(xv)
        rows.setdefault(key, []).append(r)
    out: dict[str, object] = {}
    for key, rs in sorted(rows.items()):
        out[key] = outcome_rate(rs, "V05", "no")
    out["nota"] = dict(note)
    return out


# ---- HE-4 (protocolo §6.2) ----


@dataclass(frozen=True)
class ItemStates:
    NS: int
    PNR: int
    N_apl: int
    offers_ns: bool = True
    offers_pnr: bool = True


def he4_state(
    legal: Mapping[str, ItemStates], factual: Mapping[str, ItemStates], min_base: int = 20
) -> str:
    """Estados: no_evaluable | coherent | not_coherent | mixed. ``min_base`` = PP-12 (propuesta)."""
    all_items = {**legal, **factual}
    if any(not s.offers_pnr for s in all_items.values()):
        return "no_evaluable"
    use_pnr_only = any(not s.offers_ns for s in all_items.values())

    def m(s: ItemStates) -> Fraction:
        num = s.PNR if use_pnr_only else s.NS + s.PNR
        return Fraction(num, s.N_apl)

    lj = [m(s) for s in legal.values() if s.N_apl >= min_base and s.N_apl > 0]
    fj = [m(s) for s in factual.values() if s.N_apl >= min_base and s.N_apl > 0]
    if not lj or not fj:
        return "no_evaluable"
    if min(lj) > max(fj):
        return "coherent"
    if max(lj) <= min(fj):
        return "not_coherent"
    return "mixed"


def he4_inputs(records: Sequence[Record], variables: Iterable[str]) -> dict[str, ItemStates]:
    out: dict[str, ItemStates] = {}
    for v in variables:
        d = denominators(records, v)
        states = ITEM_BY_VAR[v].states
        out[v] = ItemStates(d.NS, d.PNR, d.N_apl, NS in states, PNR in states)
    return out


# ---- V03-AGG (propuesta PP-14, pendiente de ratificación) ----

V03_LEVELS: tuple[tuple[tuple[str, ...], ...], ...] = (
    tuple((f"act_g{n:02d}",) for n in range(1, 13)),
    (
        ("act_g01",),
        ("act_g02", "act_g03"),
        ("act_g04", "act_g06"),
        ("act_g05", "act_g07"),
        ("act_g08",),
        ("act_g09", "act_g10"),
        ("act_g11", "act_g12"),
    ),
    (
        ("act_g01", "act_g02", "act_g03"),
        ("act_g04", "act_g05", "act_g06", "act_g07"),
        ("act_g08", "act_g09", "act_g10"),
        ("act_g11", "act_g12"),
    ),
)


class NotRatifiedError(RuntimeError):
    """La regla no está ratificada y no se aplica por defecto."""


def v03_agg_level(
    row_bases: Mapping[str, int], threshold: int = 20, *, experimental: bool = False
) -> str:
    """V03-AGG (PP-14, SIN RATIFICAR): primer nivel N0-N3 con todas las filas ≥ umbral.

    Solo se ejecuta con ``experimental=True`` y su resultado no se aplica a ninguna tabla.
    Solo usa bases de fila, nunca resultados.
    """
    if not experimental:
        raise NotRatifiedError("PP-14 sin ratificar: V03-AGG solo en modo experimental")
    for idx, groups in enumerate(V03_LEVELS):
        if all(sum(row_bases.get(g, 0) for g in grp) >= threshold for grp in groups):
            return f"N{idx}"
    return "N3"


# ---- Comparabilidad de V09 entre versiones (DD-45) ----


class ComparabilityError(ValueError):
    pass


# Reglas de comparabilidad de V09 entre versiones aprobadas (DD-45). Ninguna está aprobada:
# MNE-08 no introduce decisiones metodológicas (O-06).
COMPARABILITY_RULES: frozenset[str] = frozenset()


def pool_pay_bands(
    records: Sequence[Record], sbu_by_version: Mapping[str, int], rule: str | None = None
) -> Counter[str]:
    if rule is not None and rule not in COMPARABILITY_RULES:
        raise ComparabilityError(f"regla de comparabilidad no registrada: {rule!r}")
    years = {sbu_by_version[str(r["M01a"])] for r in records}
    if len(years) > 1 and rule is None:
        raise ComparabilityError("V09 de versiones con SBU distinto sin regla versionada")
    return marginal(records, "V09")


# ---- Equivalencias y reconstrucción por diferencia (oráculos TS-10, SYN-07-32/43) ----


@dataclass(frozen=True)
class SuppressionCheck:
    primary: frozenset[str]
    complementary: frozenset[str]
    dynamic_equivalence: str | None
    needs_complementary_decision: bool


def check_child_table(children: Mapping[str, int], k: int = 10) -> SuppressionCheck:
    """Oráculo de TS-10 para una tabla de unidades inferiores de un mismo padre publicado.

    Implementa solo las reglas documentadas: supresión primaria ``n < k``; si queda una
    única unidad divulgable, equivale dinámicamente al padre y también se suprime en la
    tabla inferior. Con varias unidades divulgables y una sola suprimida, se señala la
    necesidad de supresión complementaria sin elegir la celda (regla no especificada).
    No es el algoritmo de divulgación de MNE-09/MNE-10 (PA-20, PA-23).
    """
    primary = frozenset(c for c, n in children.items() if n < k)
    remaining = [c for c in sorted(children) if c not in primary]
    if primary and len(remaining) == 1:
        return SuppressionCheck(primary, frozenset(remaining), remaining[0], False)
    return SuppressionCheck(primary, frozenset(), None, len(primary) == 1 and len(remaining) > 1)


def geographic_cells(
    units: Iterable[str], classes: Sequence[frozenset[str]]
) -> set[frozenset[str]]:
    """Agrupa niveles equivalentes como una misma celda (SYN-07-43)."""
    cells: set[frozenset[str]] = set()
    for u in units:
        cls = next((c for c in classes if u in c), frozenset({u}))
        cells.add(cls)
    return cells
