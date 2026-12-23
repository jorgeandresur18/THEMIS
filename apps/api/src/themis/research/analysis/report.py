"""Run the preregistered analysis of a frozen snapshot and render canonical outputs.

Same snapshot, protocol and analysis version produce the same bytes (RF-37, RNF-20, PA-21):
no clock, no randomness, no floats, sorted keys and a fixed rounding of percentages. The
JSON document is the result; the Markdown view is derived from it and cites its fingerprint.
Suppression is applied before anything is rendered (protocol §13.8). No microdata leave.
"""

from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, replace
from decimal import ROUND_HALF_EVEN, Decimal
from fractions import Fraction
from functools import lru_cache
from types import MappingProxyType
from typing import Any

from ..domain.catalog import Catalog, syn_cat_v1
from ..domain.instrument import instrument_from_payload
from ..domain.rules import derive, require_derivable
from . import disclosure
from .disclosure import (
    K_THRESHOLD,
    Candidate,
    Ledger,
    LedgerError,
    Proposal,
    ProtectedSuppressed,
    Suppression,
    suppress,
)
from .snapshot import (
    CounterValue,
    Snapshot,
    SnapshotRow,
    VersionRef,
    dumps,
    fingerprint,
    instrument_items,
    ordered_rows,
    validate,
)
from .structural import Cond, ZeroProver, derived_in, negate, zero_proof
from .tables import (
    Builder,
    Row,
    Table,
    contingency_table,
    geography,
    t01,
    t02,
    t08,
    t09,
    t11,
    t14,
    t15,
    value_in,
)
from .universe import synthetic_universe

ANALYSIS_VERSION = "SYN-ANALYSIS-S0-v0.2"
N_VAL = "all|n"
NO_N_VAL = "N_val no puede declararse de forma segura: no se publica nada"
# MNE-11 in R0/S0 (024-E.10.6, ADR-0026 D11-10): at most two publications per campaign. The
# joint audit of a third one lacks the inequality wd(a,b) + wd(b,c) >= wd(a,c) of every
# record count (finding B-1 of 024-E.10.5): it is refused before any reproduction or output.
MAX_PUBLICATIONS = 2
TOO_MANY_PUBLICATIONS = (
    "MNE-11 (R0/S0): como máximo dos publicaciones por campaña; no se publica nada"
)
SUPPRESSED = "suprimido"
NOT_CALCULABLE = "n.c."
SA03_LABEL = "límites bajo supuestos extremos; no es estimación"
SENSITIVITY = (
    ("SA-01", "Excluye las respuestas con IL-1 (RL-06)"),
    ("SA-02", "Excluye las prácticas y pasantías remuneradas (V04 = paid_internship, PP-02)"),
)
DECLARATIONS: Mapping[str, object] = {
    "linea": (
        "R0/S0. Datos exclusivamente sintéticos (SYN): ninguna salida describe personas reales."
    ),
    "poblacion_alcanzada": (
        "Respuestas válidas de la instantánea congelada (N_val). No es la población objetivo: "
        "el análisis es descriptivo de la muestra alcanzada, sin estimaciones poblacionales, "
        "intervalos de confianza, valores p ni inferencias causales."
    ),
    "sesgos": [
        "Autoselección: participa quien accede y decide responder.",
        "Declaraciones sin verificación: no se contrastan con registros institucionales.",
        "Sin representatividad: no se pondera ni se generaliza a la población ecuatoriana.",
    ],
    "desviaciones_del_preregistro": "Ninguna desviación registrada (DV-nn).",
    "desviaciones_provisionales": (
        "Ninguna. DV-M09-01 queda resuelta en MNE-10: toda salida declara N_val; si no puede "
        "publicarse de forma segura, no se publica ninguna salida (RB-17)."
    ),
    "ceros_publicados": (
        "Todo 0 publicado es un cero estructural: ninguna respuesta válida puede cumplir la "
        "definición de la celda, según la enumeración exhaustiva de las reglas del instrumento. "
        "Los ceros de los datos se suprimen."
    ),
    "empirico_y_experimental": (
        "Todas las salidas son descriptivas y empíricas sobre la instantánea. No hay resultados "
        "experimentales: APOLLO (RF-39) queda fuera de este protocolo."
    ),
    "riesgo_residual": [
        "Cumplir el umbral k no garantiza la anonimización (protocolo §15.2, regla 7).",
        "La auditoría exacta impide recalcular una celda suprimida con cualquier combinación "
        "lineal de las relaciones explícitas (totales, tablas, geografías anidadas, contadores "
        "y análisis de sensibilidad) y de todas las identidades entre recuentos que se cumplen "
        "en los datos y en un universo sintético determinista de respuestas válidas. Esas "
        "identidades incluyen todas las identidades por definición; una coincidencia del "
        "universo solo amplía la supresión.",
        "Auditoría de intervalos (INT-1): para cada celda con supresión primaria existen dos "
        "soluciones enteras y no negativas de todas las relaciones, con los mismos valores "
        "publicados, en que la celda difiere al menos en k. Un lector no puede descartar que "
        "una celda pequeña suprimida alcance k, ni concluir que todas o casi todas las "
        "respuestas de un grupo comparten un valor (divulgación de atributos, ATR-1). No "
        "considera restricciones distintas de las relaciones lineales, la no negatividad y la "
        "integralidad de las celdas.",
        "INT-1 no garantiza que un lector no pueda probar que una celda suprimida es al menos "
        "1 (presencia), y no modela la existencia de un conjunto de registros con los márgenes "
        "publicados (cotas de Fréchet): el intervalo real de un lector puede ser más estrecho; "
        "la protección de atributos (ATR-1) está sujeta a esa misma limitación.",
        "El estado HE-4 de T-11 (coherente, no coherente, mixto, no evaluable) se publica sin "
        "supresión y no entra en la auditoría de intervalos (base mínima 20).",
        "Los recuentos que el documento nunca muestra (subconjuntos excluidos, partes de "
        "anidamientos y complementos) y son menores que k no pueden recalcularse con exactitud, "
        "pero no se someten a la auditoría de intervalos.",
        "Las publicaciones previas de la misma campaña que se declaran se auditan junto con "
        "esta salida; no se protege frente a publicaciones no declaradas ni frente a las de "
        "otras campañas.",
        "Las tablas preregistradas cruzan como máximo un resultado con una variable de "
        "agrupación o territorial; la evaluación de combinaciones de cuasi-identificadores de "
        "PA-23 es interna y no forma parte de esta salida.",
    ],
    "no_ejecutado": [
        "SA-04: requiere la revisión antiabuso aprobada (RL-09, CP-17, PP-10).",
        "SA-05: desactivado (PP-08).",
        "SA-06 y T-16: solo S1.",
        "V03-AGG (PP-14): sin ratificar; T-04 usa las categorías de V03 sin agregar.",
    ],
}


class AnalysisError(ValueError):
    """The analysis cannot run on this snapshot; nothing is produced."""


@dataclass(frozen=True)
class Previous:
    """A previous publication of the same campaign: its frozen snapshot and the JSON document
    that was published from it (MNE-10, successive publications)."""

    snapshot: Snapshot
    document: bytes


def _row_bag(snapshot: Snapshot) -> Counter[tuple[str, str, bytes]]:
    return Counter(
        (row.instrument_version, row.consent_version, dumps(dict(row.answers)))
        for row in snapshot.rows
    )


def _check_successive(current: Snapshot, earlier: Snapshot) -> None:
    """A previous publication must be an earlier freeze of the same campaign. Its responses
    are those still in this one plus those withdrawn in between (MNE-11)."""
    if earlier.campaign != current.campaign or earlier.code == current.code:
        raise AnalysisError("la publicación previa no es de otra instantánea de la campaña")
    if earlier.frozen_on > current.frozen_on:
        raise AnalysisError("la publicación previa es posterior a esta instantánea")
    # Cheap coherence before any reproduction: by version, the responses that left must be
    # covered by the growth of CNT-10 and those that arrived by the growth of CNT-06.
    left = _row_bag(earlier) - _row_bag(current)
    arrived = _row_bag(current) - _row_bag(earlier)
    for version in {v for v, _, _ in left} | {v for v, _, _ in arrived}:
        gone = sum(n for (v, _, _), n in left.items() if v == version)
        new = sum(n for (v, _, _), n in arrived.items() if v == version)
        if gone > _growth(earlier, current, "CNT-10", version) or new > _growth(
            earlier, current, "CNT-06", version
        ):
            raise AnalysisError("publicaciones no anidadas: respuestas sin retiro o admisión")


def _growth(earlier: Snapshot, current: Snapshot, code: str, version: str) -> int:
    def total(snapshot: Snapshot) -> int:
        return sum(
            c.value for c in snapshot.counters if c.code == code and c.instrument_version == version
        )

    return total(current) - total(earlier)


def withdrawn_rows(earlier: Snapshot, current: Snapshot) -> frozenset[int]:
    """Positions (in ``ordered_rows(earlier)``) of the earlier responses absent from the
    current snapshot: the multiset difference. Identical answers are interchangeable for every
    count, so any choice among equal rows gives the same counts (the smallest positions)."""
    surplus = _row_bag(earlier) - _row_bag(current)
    chosen: list[int] = []
    for position, row in enumerate(ordered_rows(earlier)):
        key = (row.instrument_version, row.consent_version, dumps(dict(row.answers)))
        if surplus[key] > 0:
            surplus[key] -= 1
            chosen.append(position)
    return frozenset(chosen)


# Kinds of cells between two publications a < b: ``diff`` = b - a when nothing was withdrawn;
# otherwise ``stay`` (responses in both), ``wd`` (withdrawn), ``add`` (added) and ``tr``
# (admitted and withdrawn in between, by version). In the ledger of publication b they are
# ``<kind><a>#key``; imported into a later ledger, ``<kind><a>_<b>#key``.
_PAIR = re.compile(r"(diff|stay|wd|add|tr)(\d+)(?:_(\d+))?#(.*)", re.DOTALL)
_GROUP = re.compile(r"(diff|stay|wd|add)(\d+)(?:_(\d+))?")  # groups of record counts


def _rename(key: str, index: int) -> str:
    """The name in this ledger of a cell of the ledger of previous publication ``index``."""
    if "#" not in key:
        return f"prev{index}#{key}"
    if key.startswith("prev"):
        return key  # a publication before ``index``: imported with its own name already
    match = _PAIR.fullmatch(key)
    if match is None:
        raise AnalysisError("celda de una publicación previa no reconocida")
    kind, a, b, rest = match.groups()
    return key if b is not None else f"{kind}{a}_{index}#{rest}"


def _import_previous(ledger: Ledger, index: int, earlier: Trace) -> None:
    """Joint audit (protocol §15.2 rule 3, PA-20): every cell of a previous publication enters
    the ledger with every relation, as *known* if that publication showed it and hidden
    otherwise. Its own cells between earlier publications enter too, still sensitive, so the
    groups between any two earlier publications are certified again against this one
    (MNE-11, LIM-M10-1); cells of earlier publications were imported with their own index."""
    prev, result = earlier.ledger, earlier.result
    shown = {key for _, key, _ in earlier.positions}
    shown |= {den for _, _, den in earlier.positions if den is not None}
    names = {key: _rename(key, index) for key in prev.cells}
    fresh = {
        key
        for key, name in names.items()
        if name.startswith(f"prev{index}#") or name.split("#", 1)[0].endswith(f"_{index}")
    }
    for key, name in names.items():
        ledger.cell(name, prev.cells[key])  # an earlier publication's cell must coincide
    for total, parts in prev.constraints:
        if total in fresh or any(p in fresh for p in parts):
            ledger.constrain(names[total], [names[p] for p in parts])
    for relation in prev.identities:
        if any(key in fresh for key in relation):
            ledger.relate({names[key]: c for key, c in relation.items()})
    own = {key for key in fresh if "#" not in key}
    pairs = fresh - own
    known = {names[k] for k in own if (k in shown and k not in result.suppressed)}
    known |= {names[k] for k in own if k in result.constants}
    ledger.constants |= {names[k] for k in pairs if k in prev.constants}
    ledger.known |= known
    ledger.hidden |= {names[k] for k in fresh if k not in prev.constants} - known
    ledger.guarded |= {names[k] for k in own if k in result.suppressed or k in prev.guarded}
    ledger.guarded |= {names[k] for k in pairs if k in prev.guarded}
    ledger.sensitive |= {names[k] for k in own if k in result.primary or k in prev.sensitive}
    ledger.sensitive |= {names[k] for k in pairs if k in prev.sensitive}


_VERSION_N = re.compile(r"M01a=[^|]*\|n")


def _group(
    ledger: Ledger,
    cell: str,
    value: int,
    key: str,
    constant: bool,
    *,
    totals: bool = False,
    zeros: bool = False,
) -> None:
    """A group of responses between two publications: hidden, and sensitive below k
    (except N_val, whose differences the publications themselves show, and, with
    ``totals``, N_val by version, which CNT-06 and CNT-10 already publish). With ``zeros``
    (the difference without withdrawals, MNE-10, ADR-0025) a zero that is not a constant is
    sensitive too; the groups with withdrawals are sensitive for ``0 < n < k`` (ADR-0026
    D11-07)."""
    if constant:
        if value:
            raise AnalysisError("diferencia no nula en una celda constante")
        ledger.constants |= {cell}
        return
    ledger.hidden |= {cell}
    exempt = key == N_VAL or (totals and _VERSION_N.fullmatch(key) is not None)
    if (0 if zeros else 1) <= value < ledger.k and not exempt:
        ledger.guarded |= {cell}
        ledger.sensitive |= {cell}


def _relate_previous(
    ledger: Ledger,
    index: int,
    earlier: Trace,
    withdrawn: frozenset[int],
    same_rows: bool,
    versions: Sequence[str],
) -> None:
    """The groups of responses between previous publication ``index`` and this one.

    Nothing withdrawn: ``key = prev + diff`` with ``diff`` the responses added (MNE-10); with
    the same responses, the differences of record counts are known zeros. Withdrawals
    (MNE-11): ``prev = stay + wd`` and ``key = stay + add`` for every record count; ``wd``
    satisfies every relation of the previous publication (they hold row by row, so on any
    subset of responses), and so do ``stay`` and ``add`` by difference. Counters only grow:
    ``key = prev + diff``; besides, per version, ``diff CNT-10 = wd(n) + tr`` and ``diff CNT-06
    = add(n) + tr``, with ``tr`` the responses admitted and withdrawn in between. Withdrawn
    and added groups below k are sensitive: neither may be isolated by difference."""
    prev, result = earlier.ledger, earlier.result
    own = [key for key in prev.cells if "#" not in key]
    p = f"prev{index}#"
    if not withdrawn:
        for key in own:
            if key not in ledger.cells:
                continue
            diff = ledger.cells[key] - prev.cells[key]
            if diff < 0:
                raise AnalysisError("publicaciones no anidadas: un recuento disminuye")
            cell = ledger.cell(f"diff{index}#{key}", diff)
            ledger.constrain(key, [p + key, cell])
            constant = (key in ledger.constants and key in result.constants) or (
                same_rows and key in ledger.members
            )
            _group(ledger, cell, diff, key, constant, zeros=True)
        return
    records = [key for key in own if key in prev.members]
    for key in own:
        if key in prev.members:
            continue
        if not key.startswith("cnt|"):
            raise AnalysisError("celda sin filas entre publicaciones con retiros")
        if key not in ledger.cells:
            continue
        diff = ledger.cells[key] - prev.cells[key]
        if diff < 0:
            raise AnalysisError("un contador disminuye entre publicaciones")
        cell = ledger.cell(f"diff{index}#{key}", diff)
        ledger.constrain(key, [p + key, cell])
        ledger.hidden |= {cell}
    for key in records:
        constant = key in result.constants and (key not in ledger.cells or key in ledger.constants)
        wd = len(prev.members[key] & withdrawn)
        stay = prev.cells[key] - wd
        ledger.cell(f"stay{index}#{key}", stay)
        ledger.cell(f"wd{index}#{key}", wd)
        ledger.constrain(p + key, [f"stay{index}#{key}", f"wd{index}#{key}"])
        _group(ledger, f"wd{index}#{key}", wd, key, constant, totals=True)
        # The responses present in both are not a group of their own: hidden, not sensitive.
        _group(ledger, f"stay{index}#{key}", stay, N_VAL, constant)
        if key in ledger.cells:
            add = ledger.cells[key] - stay
            if add < 0:
                raise AnalysisError("publicaciones incoherentes: faltan respuestas retiradas")
            ledger.cell(f"add{index}#{key}", add)
            ledger.constrain(key, [f"stay{index}#{key}", f"add{index}#{key}"])
            _group(ledger, f"add{index}#{key}", add, key, constant, totals=True)
    kept = set(records)
    for total, parts in prev.constraints:
        if total in kept and all(q in kept for q in parts):
            ledger.constrain(f"wd{index}#{total}", [f"wd{index}#{q}" for q in parts])
    for relation in prev.identities:
        if all(key in kept for key in relation):
            ledger.relate({f"wd{index}#{key}": c for key, c in relation.items()})
    for version in versions:
        n, withdrawals, saved = (
            f"M01a={version}|n",
            f"diff{index}#cnt|CNT-10|{version}",
            f"diff{index}#cnt|CNT-06|{version}",
        )
        if f"wd{index}#{n}" not in ledger.cells:
            continue  # a version without responses in the previous publication
        if not {f"add{index}#{n}", withdrawals, saved} <= ledger.cells.keys():
            raise AnalysisError("contadores de retiro ausentes entre publicaciones")
        transient = ledger.cells[withdrawals] - ledger.cells[f"wd{index}#{n}"]
        if transient < 0:
            raise AnalysisError("retiros sin reflejo en CNT-10 entre publicaciones")
        cell = ledger.cell(f"tr{index}#{version}", transient)
        ledger.constrain(withdrawals, [f"wd{index}#{n}", cell])
        ledger.constrain(saved, [f"add{index}#{n}", cell])
        ledger.hidden |= {cell}


def _growth_first(key: str) -> tuple[int, str]:
    """Counters solved first when completing a candidate (they move; the rest stay as in the
    data): the growth of counters between publications, then this publication's withdrawals
    and saved responses, then its other counters (often published); the responses admitted
    and withdrawn in between (``tr``) last."""
    for rank, prefix in enumerate(("diff", "cnt|CNT-10|", "cnt|CNT-06|")):
        if key.startswith(prefix):
            return rank, key
    return (5, key) if key.startswith("tr") else (4, key)


def _current_first(key: str) -> tuple[int, str]:
    """The other order: this publication's counters move and the growth stays (a counter of
    a previous publication that rises raises the current one)."""
    if key.startswith("cnt|"):
        return 0, key
    return (2, key) if key.startswith("tr") else (1, key)


class _Completion:
    """Counters that a candidate must move with the record counts (MNE-11): an exact solution
    of the explicit relations that involve the counters of this publication and of the groups
    between it and the previous ones, in which the counters last in ``order`` stay as in the
    data whenever the relations allow it (``_growth_first``, ``_current_first``). Gauss-Jordan
    elimination by columns in that order, keeping the combination of rows behind each pivot,
    so that any change of the record counts is solved by substitution. Only proposes:
    ``disclosure`` checks every candidate again."""

    def __init__(
        self,
        ledger: Ledger,
        unknowns: Sequence[str],
        order: Callable[[str], tuple[int, str]] = _growth_first,
    ) -> None:
        self.unknowns = frozenset(unknowns)
        self.rows: list[dict[str, int]] = []
        for total, parts in ledger.constraints:
            if total in self.unknowns or any(p in self.unknowns for p in parts):
                coefficients = {total: 1}
                for part in parts:
                    coefficients[part] = coefficients.get(part, 0) - 1
                self.rows.append({key: c for key, c in coefficients.items() if c})
        rows: list[Fraction_Map] = [
            {k: Fraction(c) for k, c in relation.items() if k in self.unknowns}
            for relation in self.rows
        ]
        origins: list[Fraction_Map] = [{i: Fraction(1)} for i in range(len(rows))]
        used: dict[int, str] = {}
        for col in sorted(self.unknowns, key=order):
            chosen = next((i for i, row in enumerate(rows) if i not in used and row.get(col)), None)
            if chosen is None:
                continue  # free: stays as in the data
            scale = rows[chosen][col]
            rows[chosen] = {c: v / scale for c, v in rows[chosen].items()}
            origins[chosen] = {i: v / scale for i, v in origins[chosen].items()}
            for i, row in enumerate(rows):
                factor = row.get(col)
                if i != chosen and factor:
                    _sub(row, rows[chosen], factor)
                    _sub(origins[i], origins[chosen], factor)
            used[chosen] = col
        self.zero: list[Fraction_Map] = [o for i, o in enumerate(origins) if i not in used]
        self.pivots: dict[str, Fraction_Map] = {col: origins[i] for i, col in used.items()}

    def solve(self, fixed: Mapping[str, int]) -> dict[str, int] | None:
        rhs = [
            -sum(c * fixed.get(key, 0) for key, c in row.items() if key not in self.unknowns)
            for row in self.rows
        ]
        for origin in self.zero:
            if sum(v * rhs[i] for i, v in origin.items()):
                return None
        out: dict[str, int] = {}
        for pivot, origin in sorted(self.pivots.items()):
            value = sum((v * rhs[i] for i, v in origin.items()), Fraction(0))
            if value.denominator != 1:
                return None
            if value:
                out[pivot] = int(value)
        return out


Fraction_Map = dict[Any, Fraction]


def _sub(target: Fraction_Map, source: Fraction_Map, factor: Fraction) -> None:
    for key, value in source.items():
        updated = target.get(key, Fraction(0)) - factor * value
        if updated:
            target[key] = updated
        else:
            target.pop(key, None)


def _counter_unknowns(ledger: Ledger) -> list[str]:
    """Counters of this publication and of the groups between it and the previous ones."""
    out: list[str] = []
    for key in sorted(ledger.cells):
        if key in ledger.constants or key in ledger.known or key in ledger.members:
            continue
        if key.startswith("cnt|"):
            out.append(key)
            continue
        match = _PAIR.fullmatch(key)
        if match is not None and match.group(3) is None:
            kind, rest = match.group(1), match.group(4)
            if kind == "tr" or (kind == "diff" and rest.startswith("cnt|")):
                out.append(key)
    return out


def _candidates(
    ledger: Ledger,
    pairs: Sequence[tuple[int, bool, Sequence[str]]],
    last: tuple[int, Trace] | None,
    withdrawals: Sequence[tuple[int, Mapping[str, frozenset[int]], frozenset[int]]] = (),
    snapshots: Sequence[Snapshot] = (),
    ledgers: Sequence[Ledger] = (),
) -> list[tuple[Mapping[str, int], ...]]:
    """Candidate INT-1 solutions of the joint audit with withdrawals (MNE-11).

    *Relabelling* of pair ``j``: every response present in both publications is taken as
    withdrawn and added again (``stay = 0``, ``wd = prev``, ``add = actual``), with the
    counters that follow. It keeps every relation, because each group of rows satisfies them
    row by row, and moves only cells between publications and counters; when those are hidden
    it shows that a withdrawn or added group may be larger by the size of ``stay``.

    *Lifting*: each certificate of the last previous publication (which already covers the
    earlier ones) moves its cells; with the relabelling, the withdrawn group of each pair
    absorbs the change (``wd = prev + change``, non-negative because the certificate is), and
    without withdrawals the group of added responses does.

    Only candidates: ``disclosure`` uses one only after checking it exactly."""
    if not any(withdrawn for _, withdrawn, _ in pairs):
        return []
    lifter = _Lifter(ledger, pairs)
    out: list[Candidate] = [(part,) for part in lifter.relabel.values()]
    for j, members, gone in withdrawals:
        if gone:
            out += lifter.by_rows(j, members, gone)
            if snapshots:
                out += lifter.swaps(j, members, gone, snapshots, ledgers)
    if last is None:
        return out
    index, trace = last
    seen: set[int] = set()
    for target in sorted(trace.result.intervals):
        interval = trace.result.intervals[target]
        for point in (interval.low_point, interval.high_point):
            if point and id(point) not in seen:
                seen.add(id(point))
                out += lifter.lift_previous(point, index)
    # Three or more publications: the verified candidates of the last previous audit that move
    # cells of earlier publications (lifted certificates of those), so that a withdrawn group
    # between an earlier publication and this one can be certified without a joint search.
    for hint in trace.result.certified:
        if id(hint) not in seen and any(key.startswith("prev") for key in hint):
            seen.add(id(hint))
            out += lifter.lift_previous(hint, index)
    return out


class _Lifter:
    """Relabelling of each pair with withdrawals and lifting of the solutions of the last
    previous publication's ledger (``_candidates``)."""

    def __init__(self, ledger: Ledger, pairs: Sequence[tuple[int, bool, Sequence[str]]]) -> None:
        self.ledger = ledger
        unknowns = _counter_unknowns(ledger)
        self.ways = (
            _Completion(ledger, unknowns),
            _Completion(ledger, unknowns, _current_first),
        )
        self.record_keys = {j: frozenset(records) for j, _, records in pairs}
        self.kinds = {j: withdrawn for j, withdrawn, _ in pairs}
        self.relabel: dict[int, Mapping[str, int]] = {}
        for j, withdrawn, records in pairs:
            if not withdrawn:
                continue
            fixed: dict[str, int] = {}
            for key in records:
                stay = ledger.cells[f"stay{j}#{key}"]
                if stay:
                    fixed[f"stay{j}#{key}"] = -stay
                    fixed[f"wd{j}#{key}"] = stay
                    if f"add{j}#{key}" in ledger.cells:
                        fixed[f"add{j}#{key}"] = stay
            solved = self.ways[0].solve(fixed)
            if fixed and solved is not None:
                self.relabel[j] = MappingProxyType({**fixed, **solved})

    def _complete(self, fixed: Mapping[str, int]) -> list[Candidate]:
        out: list[Candidate] = []
        found: list[dict[str, int]] = []
        for way in self.ways:
            solved = way.solve(fixed)
            if solved is None:
                continue
            moved = {key: v for key, v in {**fixed, **solved}.items() if v}
            if moved and moved not in found:
                found.append(moved)
                out.append((moved,))
        return out

    def by_rows(
        self, j: int, members: Mapping[str, frozenset[int]], withdrawn: frozenset[int]
    ) -> list[Candidate]:
        """Candidates of pair ``j`` built from the responses of the previous publication, for
        its sensitive groups between publications (MNE-11). Each group of rows satisfies
        every relation row by row, so moving whole responses between the groups keeps them.

        *Partial relabelling*: up to ``k`` responses present in both, in the base of a group,
        taken as withdrawn and added again (``stay − v``, ``wd + v``, ``add + v``, with the
        counters that follow): the withdrawn and added groups may be that much larger.

        *Exchange*: a withdrawn response and one present in both swap roles (``stay + w −
        r``, ``wd`` and ``add`` ``+ r − w``); no total changes. Of the responses on the
        other side of the base, the one sharing most cells with ``w`` whose exchange keeps
        every added group non-negative. *Combined exchange*: every withdrawn response in the
        base swapped at once, each with a distinct response outside it. When the current
        counts absorb the change, the added group (or ``diff``) of every other pair follows.
        Only candidates: ``disclosure`` checks each one."""
        ledger = self.ledger
        records = self.record_keys[j]
        rows: dict[int, set[str]] = {}
        for key in sorted(records):
            for row in members.get(key, frozenset()):
                rows.setdefault(row, set()).add(key)
        cells_of = {row: frozenset(keys) for row, keys in rows.items()}
        stay_rows = sorted(row for row in cells_of if row not in withdrawn)
        gone_rows = sorted(row for row in cells_of if row in withdrawn)
        others = [
            f"add{i}" if kind else f"diff{i}" for i, kind in sorted(self.kinds.items()) if i != j
        ]

        def move(row: int, sign: int, fixed: dict[str, int], current: bool = False) -> None:
            # ``current``: the count of this publication absorbs the change instead of the
            # added group (``actual = stay + add``), usable once that count is hidden. Every
            # other pair relates that count too (``actual = stay + add`` or ``actual = prev +
            # diff``): its added group follows, so those relations hold (024-E.10.3).
            for key in cells_of[row]:
                for group, d in ((f"stay{j}#{key}", -sign), (f"wd{j}#{key}", sign)):
                    fixed[group] = fixed.get(group, 0) + d
                if current:
                    if key in ledger.cells:
                        fixed[key] = fixed.get(key, 0) - sign
                        for other in others:
                            group = f"{other}#{key}"
                            if group in ledger.cells:
                                fixed[group] = fixed.get(group, 0) - sign
                elif f"add{j}#{key}" in ledger.cells:
                    fixed[f"add{j}#{key}"] = fixed.get(f"add{j}#{key}", 0) + sign

        def fits(w: int, r: int) -> bool:
            return all(
                ledger.cells.get(f"add{j}#{key}", 1) >= 1 for key in cells_of[w] - cells_of[r]
            )

        nearest = {
            w: sorted(stay_rows, key=lambda r: (len(cells_of[w] ^ cells_of[r]), r))
            for w in gone_rows
        }
        out: list[Candidate] = []
        relabelled: set[tuple[int, ...]] = set()
        exchanged: set[tuple[int, int, bool]] = set()
        combined: set[tuple[tuple[tuple[int, int], ...], bool]] = set()
        prefixes = (f"wd{j}#", f"add{j}#")
        for target in sorted(key for key in ledger.sensitive if key.startswith(prefixes)):
            base = target.split("#", 1)[1]
            inside = members.get(base, frozenset())
            chosen = tuple(row for row in stay_rows if row in inside)[: ledger.k]
            if chosen and chosen not in relabelled:
                relabelled.add(chosen)
                fixed: dict[str, int] = {}
                for row in chosen:
                    move(row, 1, fixed)
                out += self._complete(fixed)
            for w in gone_rows:
                across = [r for r in nearest[w] if (r in inside) != (w in inside)]
                partner = next((r for r in across if fits(w, r)), None)
                # With the added group absorbing the change; and, for the few nearest
                # responses, with the current counts absorbing it (they must be hidden).
                for r, current in [(partner, False)] + [(r, True) for r in across[:3]]:
                    if r is None or (w, r, current) in exchanged:
                        continue
                    exchanged.add((w, r, current))
                    fixed = {}
                    move(w, -1, fixed, current)
                    move(r, 1, fixed, current)
                    out += self._complete({key: d for key, d in fixed.items() if d})
            # Combined exchange (024-E.10.3): every withdrawn response in the base swapped, at
            # once, with a distinct response outside it present in both, so the withdrawn
            # group reaches its lowest value (a single exchange lowers it by one). With the
            # added groups absorbing the change while each stays non-negative, and with the
            # current counts absorbing it.
            inside_gone = [w for w in gone_rows if w in inside]
            if len(inside_gone) < 2:
                continue
            for current in (False, True):
                spare = {
                    key: ledger.cells[f"add{j}#{key}"]
                    for key in records
                    if f"add{j}#{key}" in ledger.cells
                }
                used: set[int] = set()
                swaps: list[tuple[int, int]] = []
                for w in inside_gone:
                    for r in nearest[w]:
                        if r in used or r in inside:
                            continue
                        if not current:
                            change = dict.fromkeys(cells_of[w] - cells_of[r], -1)
                            change.update(dict.fromkeys(cells_of[r] - cells_of[w], 1))
                            if any(key in spare and spare[key] < -d for key, d in change.items()):
                                continue
                            for key, d in change.items():
                                if key in spare:
                                    spare[key] += d
                        used.add(r)
                        swaps.append((w, r))
                        break
                key_swaps = tuple(sorted(swaps))
                if len(key_swaps) < 2 or (key_swaps, current) in combined:
                    continue
                combined.add((key_swaps, current))
                fixed = {}
                for w, r in key_swaps:
                    move(w, -1, fixed, current)
                    move(r, 1, fixed, current)
                out += self._complete({key: d for key, d in fixed.items() if d})
        return out

    def swaps(
        self,
        j: int,
        members: Mapping[str, frozenset[int]],
        withdrawn: frozenset[int],
        snapshots: Sequence[Snapshot],
        ledgers: Sequence[Ledger],
    ) -> list[Candidate]:
        """*History swap* of pair ``j`` (024-E.10.3): a withdrawn response ``w`` and a response
        ``r`` present in both exchange their presence in every publication, which is another
        set of the same valid responses. The count of key ``x`` in publication ``t`` changes
        by ``(a_w − a_r)(x) · (1[r ∈ t] − 1[w ∈ t])``, with ``a`` evaluated on the definitions
        of that publication (``ledgers[t].definitions``: a definition may depend on the data,
        such as the remaining categories of T-13). The withdrawn and remaining groups of a pair
        ``(a, b)`` follow the definitions of ``a`` (as ``_relate_previous`` builds them), and
        the added groups and differences follow by difference. Only the cells that change must
        be hidden. For each sensitive withdrawn group, all its withdrawn responses at once,
        each with the nearest distinct response outside its base, so the group reaches its
        lowest value. ``snapshots`` and ``ledgers`` are the previous publications and this one,
        in order; presence in each is the multiset difference (``withdrawn_rows``). Only
        candidates: ``disclosure`` checks each one."""
        ledger = self.ledger
        current = len(snapshots) - 1
        absent = {
            t: withdrawn_rows(snapshots[j], snapshots[t]) for t in range(len(snapshots)) if t != j
        }
        rows_j = ordered_rows(snapshots[j])
        contexts = [(instrument_items(s), _catalog_for(s)) for s in snapshots]
        cache: dict[tuple[int, int], frozenset[str]] = {}

        def present(t: int, row: int) -> bool:
            return t == j or row not in absent[t]

        def counted(t: int, row: int) -> frozenset[str]:
            """The record counts of publication ``t`` whose definition the response meets."""
            if (t, row) not in cache:
                source = rows_j[row]
                record = {**source.answers, "M01a": source.instrument_version}
                items, catalog = contexts[t]
                try:
                    derived = derive(record, catalog, items)
                except (KeyError, TypeError, ValueError):
                    derived = None  # its derived conditions fail: the checker rejects it
                cache[(t, row)] = frozenset(
                    key
                    for key, where in ledgers[t].definitions.items()
                    if all(cond.test(record, derived) for cond in where)
                )
            return cache[(t, row)]

        def change(t: int, factor: int, w: int, r: int) -> dict[str, int]:
            if not factor:
                return {}
            aw, ar = counted(t, w), counted(t, r)
            return {key: factor * (1 if key in aw else -1) for key in aw ^ ar}

        def count_change(t: int, w: int, r: int) -> dict[str, int]:
            return change(t, int(present(t, r)) - int(present(t, w)), w, r)

        def pair_change(kind: str, a: int, b: int, w: int, r: int) -> dict[str, int]:
            def inside(row: int) -> int:
                pa, pb = present(a, row), present(b, row)
                return int(pa and (pb if kind == "stay" else not pb))

            return change(a, inside(r) - inside(w), w, r)

        groups: dict[str, tuple[str, int, int]] = {}
        for key in ledger.cells:
            head = key.split("#", 1)[0] if "#" in key else ""
            if head in groups:
                continue
            if head == "":
                groups[head] = ("prev", current, current)
            elif head.startswith("prev"):
                t = int(head.removeprefix("prev"))
                groups[head] = ("prev", t, t)
            else:
                match = _GROUP.fullmatch(head)
                if match is not None:
                    a, b = int(match.group(2)), match.group(3)
                    groups[head] = (match.group(1), a, current if b is None else int(b))

        def group_change(group: tuple[str, int, int], w: int, r: int) -> Mapping[str, int]:
            kind, a, b = group
            if kind == "prev":
                return count_change(a, w, r)
            if kind in ("stay", "wd"):
                return pair_change(kind, a, b, w, r)
            # add = count of b − stay; diff = count of b − count of a
            out = dict(count_change(b, w, r))
            minus = pair_change("stay", a, b, w, r) if kind == "add" else count_change(a, w, r)
            for key, d in minus.items():
                out[key] = out.get(key, 0) - d
            return out

        cells_of: dict[int, set[str]] = {}
        for key in sorted(self.record_keys[j]):
            for row in members.get(key, frozenset()):
                cells_of.setdefault(row, set()).add(key)
        stay_rows = sorted(row for row in cells_of if row not in withdrawn)
        gone_rows = sorted(row for row in cells_of if row in withdrawn)
        out: list[Candidate] = []
        done: set[tuple[tuple[int, int], ...]] = set()
        for target in sorted(key for key in ledger.sensitive if key.startswith(f"wd{j}#")):
            base = members.get(target.split("#", 1)[1], frozenset())
            used: set[int] = set()
            pairs: list[tuple[int, int]] = []
            for w in (row for row in gone_rows if row in base):
                choice = min(
                    (r for r in stay_rows if r not in base and r not in used),
                    key=lambda r: (len(cells_of[w] ^ cells_of[r]), r),
                    default=None,
                )
                if choice is None:
                    break
                used.add(choice)
                pairs.append((w, choice))
            chosen = tuple(pairs)
            if not chosen or chosen in done:
                continue
            done.add(chosen)
            fixed: dict[str, int] = {}
            for w, r in chosen:
                for head, group in groups.items():
                    for key, d in group_change(group, w, r).items():
                        name = f"{head}#{key}" if head else key
                        if d and name in ledger.cells:
                            fixed[name] = fixed.get(name, 0) + d
            out += self._complete({key: d for key, d in fixed.items() if d})
        out += self._recodes(j, withdrawn, rows_j, contexts[j], ledgers[j], cells_of, stay_rows)
        return out

    def _recodes(
        self,
        j: int,
        withdrawn: frozenset[int],
        rows_j: Sequence[SnapshotRow],
        context: tuple[Mapping[str, Any], Catalog],
        source: Ledger,
        cells_of: Mapping[int, set[str]],
        stay_rows: Sequence[int],
    ) -> list[Candidate]:
        """*Recoding* inside the withdrawn group of pair ``j`` (024-E.10.3): a withdrawn
        response ``w`` counted, in ``wd`` only, as ``v``, the same response with one variable
        changed to a value that a response present in both has; ``stay`` and ``add`` absorb
        it (``wd + v − w``, ``stay − v + w``, ``add + v − w``), so that no count of a
        publication moves. ``v`` keeps every other answer of ``w``, so its rare cells (those
        that the relations fix at zero elsewhere) stay as they are. For each sensitive
        withdrawn group, every withdrawn response of its base at once, each with the
        recoding outside the base that changes fewest cells. Only candidates: ``disclosure``
        checks each one (``v`` must also satisfy every identity)."""
        ledger = self.ledger
        items, catalog = context
        values: dict[str, dict[bytes, object]] = {}
        for r in stay_rows:
            for var, value in rows_j[r].answers.items():
                values.setdefault(var, {})[dumps(value)] = value

        def evaluate(record: Mapping[str, object]) -> frozenset[str] | None:
            try:
                derived = derive(dict(record), catalog, items)
            except (KeyError, TypeError, ValueError):
                return None
            return frozenset(
                key
                for key, where in source.definitions.items()
                if all(cond.test(record, derived) for cond in where)
            )

        options: dict[int, list[frozenset[str]]] = {}
        for w in sorted(row for row in cells_of if row in withdrawn):
            answers = rows_j[w].answers
            base = {**answers, "M01a": rows_j[w].instrument_version}
            found: list[frozenset[str]] = []
            for var in sorted(answers):
                own = dumps(answers[var])
                for code in sorted(values.get(var, {})):
                    if code == own:
                        continue
                    counted = evaluate({**base, var: values[var][code]})
                    if counted is not None and counted not in found:
                        found.append(counted)
            options[w] = found
        out: list[Candidate] = []
        done: set[tuple[tuple[int, frozenset[str]], ...]] = set()
        for target in sorted(key for key in ledger.sensitive if key.startswith(f"wd{j}#")):
            name = target.split("#", 1)[1]
            chosen: list[tuple[int, frozenset[str]]] = []
            # What ``stay`` and ``add`` can still give up: every cell stays non-negative.
            spare: dict[str, int] = {}
            for w in sorted(row for row in options if name in cells_of[row]):
                mine = frozenset(cells_of[w])

                def fits(
                    v: frozenset[str], mine: frozenset[str] = mine, spare: dict[str, int] = spare
                ) -> bool:
                    return all(
                        spare.get(cell, ledger.cells.get(cell, 1)) >= 1
                        for cell in [f"stay{j}#{key}" for key in v - mine]
                        + [f"add{j}#{key}" for key in mine - v]
                    )

                outside = [v for v in options[w] if name not in v and fits(v)]
                if not outside:
                    continue
                best = min(outside, key=lambda v: (len(mine ^ v), sorted(v)))
                for cell in [f"stay{j}#{key}" for key in best - mine] + [
                    f"add{j}#{key}" for key in mine - best
                ]:
                    spare[cell] = spare.get(cell, ledger.cells.get(cell, 1)) - 1
                chosen.append((w, best))
            key_chosen = tuple(chosen)
            if not key_chosen or key_chosen in done:
                continue
            done.add(key_chosen)
            fixed: dict[str, int] = {}
            for w, v in key_chosen:
                for key in frozenset(cells_of[w]) ^ v:
                    d = 1 if key in v else -1
                    for group, sign in ((f"wd{j}#", d), (f"stay{j}#", -d), (f"add{j}#", d)):
                        cell = group + key
                        if cell in ledger.cells:
                            fixed[cell] = fixed.get(cell, 0) + sign
            out += self._complete({key: d for key, d in fixed.items() if d})
        return out

    def lift_previous(self, point: Mapping[str, int], index: int) -> list[Candidate]:
        """A solution of the ledger of previous publication ``index`` in this ledger."""
        ledger = self.ledger
        moved = {_rename(key, index): d for key, d in point.items() if d}
        fixed = dict(moved)
        used: list[int] = []
        for name, d in moved.items():
            if not name.startswith("prev"):
                continue
            head, rest = name.split("#", 1)
            j = int(head.removeprefix("prev"))
            if rest not in self.record_keys.get(j, ()):
                continue  # a counter: the completion moves what follows
            if self.kinds[j]:
                if j not in self.relabel:
                    return []
                if j not in used:
                    used.append(j)
                fixed[f"wd{j}#{rest}"] = fixed.get(f"wd{j}#{rest}", 0) + d
            elif f"diff{j}#{rest}" in ledger.cells:
                fixed[f"diff{j}#{rest}"] = fixed.get(f"diff{j}#{rest}", 0) - d
        out: list[Candidate] = []
        found: list[dict[str, int]] = []
        for way in self.ways:
            solved = way.solve(fixed)
            if solved is None:
                continue
            lifted = {key: v for key, v in {**fixed, **solved}.items() if v}
            if lifted not in found:
                found.append(lifted)
                out.append((*(self.relabel[j] for j in sorted(used)), lifted))
        return out


def _own_proposer(
    ledger: Ledger,
    own: tuple[int, int, int, frozenset[str]],
    pairs: Sequence[tuple[int, bool, Sequence[str]]],
    last: tuple[int, Trace],
    traces: Sequence[Trace],
) -> _OwnProposer:
    """Candidates for the cells of this publication (MNE-11): INT-1 certificates found on its
    own relations alone (a ledger of a few thousand cells, fast to search), lifted to the
    joint audit. The group of added responses of each pair absorbs the change (``actual =
    stay + add``), with the relabelling (``add = actual + change``, non-negative because the
    certificate is) and without it; without withdrawals, the group ``diff``.

    For a withdrawn group to certify whose previous count has no certificate of its own (a
    cell that publication never showed), a search on the ledger of the last previous
    publication, with the cells hidden there (they are the hidden ones here too), lifted as in
    ``_candidates``. Only proposes: ``disclosure`` checks every candidate exactly."""
    index, trace = last
    lifter = _Lifter(ledger, pairs)
    earlier_hidden = frozenset(trace.result.suppressed | trace.ledger.hidden)
    earlier_done: set[str] = set(trace.result.intervals)
    earlier_joint = any("#" in key for key in trace.ledger.cells)
    earlier_certifier: list[disclosure.Certifier] = []
    n_cells, n_explicit, n_identities, constants = own
    cells = {key: n for key, n in ledger.cells.items() if "#" not in key}
    sub = Ledger(
        ledger.k,
        cells,
        constraints=list(ledger.constraints[:n_explicit]),
        identities=list(ledger.identities[:n_identities]),
    )
    sub.constants = constants
    if len(cells) != n_cells:
        raise AnalysisError("libro propio incoherente en la auditoría conjunta")
    unknowns = _counter_unknowns(ledger)
    between = _Completion(ledger, [key for key in unknowns if "#" in key])
    relabels = list(lifter.relabel.values())
    record_keys = {j: frozenset(records) for j, _, records in pairs}
    own_cells = frozenset(cells)

    # Previous counts proven below k there: a withdrawn group is part of its previous count.
    earlier_ceiling: dict[str, int] = {}

    def earlier(targets: frozenset[str], budget: Any) -> tuple[list[Candidate], set[str]]:
        names: dict[str, str] = {}
        narrow: set[str] = set()
        for target in targets:
            match = _PAIR.fullmatch(target)
            if match is None or match.group(1) != "wd" or match.group(3) is not None:
                continue
            j, base = int(match.group(2)), match.group(4)
            name = base if j == index else f"prev{j}#{base}"
            if name in earlier_ceiling and earlier_ceiling[name] < ledger.k:
                narrow.add(target)
            if name in trace.ledger.cells and name in earlier_hidden and name not in earlier_done:
                names[name] = target
        if not names:
            return [], narrow
        earlier_done.update(names)  # the hidden cells there never change: searched once
        if not earlier_joint:
            found = disclosure.intervals(trace.ledger, earlier_hidden, sorted(names), budget)
        elif trace.ledger.proposer is None:
            return [], narrow  # a joint ledger without candidates: never searched
        else:
            # The previous publication's ledger is itself a joint audit (three or more
            # publications): its linear programs cost minutes each. Only the candidates of its
            # own proposer (its own cells, searched on its own relations), checked exactly.
            if not earlier_certifier:
                earlier_certifier.append(disclosure.Certifier(trace.ledger))
            own_names = frozenset(name for name in names if "#" not in name)
            proposed, _ = trace.ledger.proposer(earlier_hidden, own_names, budget)
            found = earlier_certifier[0](earlier_hidden, sorted(names), proposed, budget)
        out: list[Candidate] = []
        for name in sorted(found):
            ceiling = found[name].ceiling
            if ceiling is not None:
                earlier_ceiling[name] = ceiling
                if ceiling < ledger.k:
                    narrow.add(names[name])
            for point in (found[name].low_point, found[name].high_point):
                if point:
                    out += lifter.lift_previous(point, index)
        return out, narrow

    # Three or more publications: a withdrawn group between an earlier publication ``j`` and
    # this one whose count there has no certificate. A search on the ledger of publication
    # ``j`` when it was audited alone (a few thousand cells), lifted through the ledgers of
    # the publications in between (``lift_from``).
    chain_done: dict[int, set[str]] = {}
    chain_ceiling: dict[tuple[int, str], int] = {}

    def chained(targets: frozenset[str], budget: Any) -> tuple[list[Candidate], set[str]]:
        wanted: dict[int, dict[str, str]] = {}
        narrow: set[str] = set()
        for target in sorted(targets):
            match = _PAIR.fullmatch(target)
            if match is None or match.group(1) != "wd" or match.group(3) is not None:
                continue
            j, base = int(match.group(2)), match.group(4)
            if j >= index or any("#" in key for key in traces[j].ledger.cells):
                continue
            if chain_ceiling.get((j, base), ledger.k) < ledger.k:
                narrow.add(target)  # wd ≤ the count there, proven below k
            source = traces[j]
            hidden_j = source.result.suppressed | source.ledger.hidden
            if base in hidden_j and base not in chain_done.setdefault(j, set()):
                wanted.setdefault(j, {})[base] = target
        out: list[Candidate] = []
        for j, names in sorted(wanted.items()):
            source = traces[j]
            chain_done[j].update(names)
            hidden_j = frozenset(source.result.suppressed | source.ledger.hidden)
            found = disclosure.intervals(source.ledger, hidden_j, sorted(names), budget)
            for name in sorted(found):
                ceiling = found[name].ceiling
                if ceiling is not None:
                    chain_ceiling[(j, name)] = ceiling
                    if ceiling < ledger.k:
                        narrow.add(names[name])
                for point in (found[name].low_point, found[name].high_point):
                    if point:
                        out += lift_from(point, j)
        return out, narrow

    def lift_from(point: Mapping[str, int], j: int) -> list[Candidate]:
        """A solution of the ledger of publication ``j`` audited alone, in this ledger."""
        if j == index:
            return lifter.lift_previous(point, index)
        before = trace.ledger.proposer
        if not isinstance(before, _OwnProposer):
            return []  # no candidates through a joint audit without withdrawals
        out: list[Candidate] = []
        for candidate in before.lift_from(point, j):
            total: dict[str, int] = {}
            for part in candidate:
                for key, d in part.items():
                    total[key] = total.get(key, 0) + d
            out += lifter.lift_previous({key: d for key, d in total.items() if d}, index)
        return out

    def propose(hidden: frozenset[str], targets: frozenset[str], budget: Any) -> Proposal:
        extra, narrow_wd = earlier(targets, budget)
        if index:
            more, narrow_more = chained(targets, budget)
            extra += more
            narrow_wd |= narrow_more
        # This publication's cells to certify, and the hidden ones behind a group between
        # publications to certify (``add`` and ``diff`` move with them).
        bases = {
            match.group(4)
            for match in map(_PAIR.fullmatch, targets)
            if match is not None and match.group(3) is None
        }
        wanted = sorted({t for t in targets if t in own_cells} | (bases & own_cells & hidden))
        if not wanted:
            return extra, frozenset(narrow_wd)
        found = disclosure.intervals(sub, hidden & own_cells, wanted, budget)
        # The joint relations contain these: what they bound below k stays below k. And a
        # group between publications is part of the current count (``actual = stay + add``,
        # ``actual = previous + diff``, all non-negative): below the ceiling of that count.
        narrow = {t for t in wanted if found[t].bounded and t in targets} | narrow_wd
        for t in wanted:
            ceiling = found[t].ceiling
            if ceiling is not None and ceiling < ledger.k:
                for j, withdrawn, _ in pairs:
                    group = f"add{j}#{t}" if withdrawn else f"diff{j}#{t}"
                    if group in targets:
                        narrow.add(group)
        out: list[Candidate] = list(extra)
        seen: set[int] = set()
        for target in wanted:
            for point in (found[target].low_point, found[target].high_point):
                if not point or id(point) in seen:
                    continue
                seen.add(id(point))
                fixed = {key: d for key, d in point.items() if d}
                for j, withdrawn, _ in pairs:
                    for key, d in point.items():
                        if key not in record_keys[j]:
                            continue
                        group = f"add{j}#{key}" if withdrawn else f"diff{j}#{key}"
                        if group in ledger.cells:
                            fixed[group] = fixed.get(group, 0) + d
                solved = between.solve(fixed)
                if solved is None:
                    continue
                lifted = {key: v for key, v in {**fixed, **solved}.items() if v}
                out.append((lifted,))
                if relabels:
                    out.append((*relabels, lifted))
        return out, frozenset(narrow)

    return _OwnProposer(propose, lift_from)


class _OwnProposer:
    """``Ledger.proposer`` of a joint audit with withdrawals (``_own_proposer``), which also
    lifts solutions of earlier publications for the next audit (``lift_from``)."""

    def __init__(
        self,
        propose: Callable[[frozenset[str], frozenset[str], Any], Proposal],
        lift_from: Callable[[Mapping[str, int], int], list[Candidate]],
    ) -> None:
        self._propose = propose
        self.lift_from = lift_from

    def __call__(self, hidden: frozenset[str], targets: frozenset[str], budget: Any) -> Proposal:
        return self._propose(hidden, targets, budget)


@dataclass(frozen=True)
class Report:
    document: bytes
    markdown: bytes
    snapshot_fingerprint: str

    @property
    def document_fingerprint(self) -> str:
        return hashlib.sha256(self.document).hexdigest()

    @property
    def markdown_fingerprint(self) -> str:
        return hashlib.sha256(self.markdown).hexdigest()


def _catalog_for(snapshot: Snapshot) -> Catalog:
    catalog = syn_cat_v1()
    for ref in snapshot.versions:
        if ref.kind == "instrument":
            parsed = instrument_from_payload(ref.payload, algorithm=ref.algorithm)
            if parsed.catalog != catalog.catalog_version:
                raise AnalysisError(
                    "catálogo territorial no soportado por esta versión de análisis"
                )
    return catalog


def _mirror(ledger: Ledger, prefix: str, excluded_prefix: str, excluded: Cond) -> None:
    """main = sensitivity subset + excluded subset, for every cell the subset analysis shows.

    The excluded cell is defined as the main cell restricted to the excluded records."""
    for key in sorted(k for k in ledger.cells if k.startswith(prefix)):
        main = key[len(prefix) :]
        if main not in ledger.cells:
            continue
        rows = ledger.members.get(main), ledger.members.get(key)
        rest = ledger.cell(
            excluded_prefix + main,
            ledger.cells[main] - ledger.cells[key],
            None if rows[0] is None or rows[1] is None else rows[0] - rows[1],
        )
        if main in ledger.definitions and rows[0] is not None and rows[1] is not None:
            ledger.definitions.setdefault(rest, (*ledger.definitions[main], excluded))
        ledger.constrain(main, [key, rest])


def build_tables(
    ledger: Ledger,
    records: Sequence[Mapping[str, object]],
    snapshot: Snapshot,
    catalog: Catalog,
    definitional: Mapping[str, frozenset[int]] | None = None,
    versions: Sequence[str] | None = None,
) -> tuple[list[Table], list[tuple[str, str, list[Table]]]]:
    """Tables and sensitivity analyses; ``definitional=None`` registers no identities.

    ``versions`` defaults to the instrument versions of the snapshot rows.
    """
    items = instrument_items(snapshot)
    try:
        require_derivable(items)
    except ValueError as error:
        raise AnalysisError(str(error)) from None
    b = Builder(ledger, records, items, catalog)
    tables = [t01(b), t02(b)]
    tables.append(contingency_table(b, "T-03", "E1 por modalidad", "V05", "V04"))
    tables.append(contingency_table(b, "T-04", "E1 por sector", "V05", "V03"))
    tables.append(contingency_table(b, "T-05", "E1 por jornada", "V05", "V08"))
    tables.append(contingency_table(b, "T-06", "E1 por remuneración", "V05", "V09"))
    tables.extend(geography(b))
    tables.append(t08(b))
    tables.extend(t09(b))
    tables.append(
        contingency_table(
            b,
            "T-10",
            "E1 por retrasos",
            "V05",
            "V12",
            groups=(
                ("grupo_bajo", ("never", "occasional")),
                ("grupo_alto", ("frequent", "always")),
            ),
        )
    )
    tables.append(t11(b))
    if versions is None:
        versions = sorted({row.instrument_version for row in snapshot.rows})
    tables.append(t14(b, snapshot.counters, list(versions)))
    tables.append(t15(b))
    order = {t.id: i for i, t in enumerate(sorted(tables, key=lambda t: t.id))}
    tables.sort(key=lambda t: order[t.id])

    subsets = (
        [r for r in records if not b.d(r).IL1],
        [r for r in records if r.get("V04") != "paid_internship"],
    )
    # Definitions of the subsets and of the excluded records (024-E.6, ``structural.py``).
    internship = value_in("V04", ["paid_internship"])
    kept = (derived_in("IL1", [False]), negate(internship))
    dropped = (derived_in("IL1", [True]), internship)
    sensitivity: list[tuple[str, str, list[Table]]] = []
    for (sa_id, title), subset, keep, drop in zip(SENSITIVITY, subsets, kept, dropped, strict=True):
        prefix = sa_id.replace("-", "") + ":"
        sa_tables = [
            t02(b, prefix, subset, (keep,)),
            contingency_table(
                b, "T-03", "E1 por modalidad", "V05", "V04", prefix, subset, where=(keep,)
            ),
            t08(b, prefix, subset, (keep,)),
        ]
        _mirror(ledger, prefix, sa_id.replace("-", "") + "x:", drop)
        # Protocol §15.2 rule 3 ("nivel superior"): a sensitivity analysis is published whole
        # or omitted, so that a small excluded subset never drags suppression into the main
        # tables cell by cell.
        ledger.all_or_nothing(sa_id, [k for k in ledger.cells if k.startswith(prefix)])
        for table in sa_tables:
            table.group = sa_id
        sensitivity.append((sa_id, title, sa_tables))
    prover = ZeroProver(items, catalog, _proof_versions(snapshot, versions))
    ledger.zero_proof = zero_proof(prover, ledger.definitions, ledger.cells)
    # Structural zeros (MNE-10, F-01, O-E6-1): known to anyone, published as 0.
    ledger.constants = frozenset(
        key for key, n in ledger.cells.items() if n == 0 and ledger.zero_proof(key)
    )
    ledger.protected = frozenset({N_VAL})
    # Cells the document never shows (excluded subsets, nesting parts, complements) are
    # unknowns, never "published" (MNE-10): the small ones must stay undetermined. INT-1
    # applies to the cells the document shows as suppressed (``suppress``).
    unseen = frozenset(ledger.cells) - _rendered(tables, sensitivity) - ledger.constants
    ledger.hidden = unseen
    ledger.guarded = frozenset(key for key in unseen if ledger.cells[key] < ledger.k)
    if definitional is not None:
        ledger.register_identities(definitional)
    return tables, sensitivity


def homogeneous_groups(
    tables: Sequence[Table],
    sensitivity: Sequence[tuple[str, str, list[Table]]],
    ledger: Ledger,
    result: Suppression,
) -> int:
    """ATR-1 (protocol §15.2 rule 4, PA-23): a published group row of a sensitive outcome in
    which fewer than k substantive responses differ from the dominant value is homogeneous.
    Each one must hide its minority, and INT-1 must prove for each minority cell an upper
    bound of at least k: nobody can tell that all or almost all share the value. Returns the
    number of homogeneous groups; fails closed if one is not protected."""
    found = 0
    published = [
        t
        for t in [*tables, *(t for _, _, group in sensitivity for t in group)]
        if t.group is None or t.group not in result.omitted_groups
    ]
    for table in published:
        for row in table.rows:
            if row.outcome is None or not row.values:
                continue
            counts = [ledger.cells[key] for key in row.values]
            dominant = max(range(len(counts)), key=lambda i: (counts[i], -i))
            minority = [k for i, k in enumerate(row.values) if i != dominant]
            if sum(counts) == 0 or sum(ledger.cells[k] for k in minority) >= ledger.k:
                continue
            found += 1
            for key in minority:
                if key in result.constants:
                    continue  # nobody can be in it, by definition
                interval = result.intervals.get(key)
                if not result.hidden(key) or interval is None or interval.high < ledger.k:
                    raise AnalysisError(f"grupo homogéneo sin proteger: {table.id} {row.label}")
    return found


def _rendered(
    tables: Sequence[Table], sensitivity: Sequence[tuple[str, str, list[Table]]]
) -> set[str]:
    """Ledger cells that some position of the document shows (``_Render``)."""
    shown = {N_VAL}
    for table in [*tables, *(t for _, _, group in sensitivity for t in group)]:
        for row in table.rows:
            shown.update(row.counts.values())
            if row.base is not None:
                shown.add(row.base)
            for num, den in row.ratios.values():
                shown.update((num, den))
        shown.update(key for _, key in table.notes)
    return shown


def _proof_versions(snapshot: Snapshot, versions: Sequence[str]) -> list[str]:
    """Versions whose valid records the proofs enumerate: those analysed or, without rows,
    the instrument version whose items are used (``instrument_items``)."""
    if versions:
        return sorted(versions)
    return [v.code for v in snapshot.versions if v.kind == "instrument"][:1]


def definitional_rows(snapshot: Snapshot) -> Mapping[str, frozenset[int]]:
    """Rows of every record count over the synthetic universe of this snapshot's versions.

    Positions are the universe's own. ``Ledger.register_identities`` compares them next to
    the rows of the snapshot: equal on both is equal on their union, a set of valid records
    that contains the snapshot rows, so an equality by definition always passes and a count
    that is not zero in the snapshot is never taken for a zero by definition (024-E.5
    SDC-6). Depends only on the instrument, catalogue and versions; cached. Never output.
    """
    used = sorted({row.instrument_version for row in snapshot.rows})
    versions = tuple(_proof_versions(snapshot, used))
    refs = tuple(v for v in snapshot.versions if v.kind != "instrument" or v.code in versions)
    return _universe_rows(refs, versions)


@lru_cache(maxsize=4)
def _universe_rows(
    refs: tuple[VersionRef, ...], versions: tuple[str, ...]
) -> Mapping[str, frozenset[int]]:
    if not versions:
        return MappingProxyType({})
    bare = Snapshot(
        code="SYN-UNIVERSE",
        campaign="SYN-UNIVERSE",
        campaign_status="closed",
        campaign_opens_on="",
        campaign_deadline_on="",
        frozen_on="",
        versions=refs,
        rows=(),
        counters=(),
    )
    catalog = _catalog_for(bare)
    records = synthetic_universe(instrument_items(bare), catalog, versions)
    # CNT-06 = rows + CNT-10 must hold; counters have no rows, so nothing else matters.
    counters = tuple(
        CounterValue("CNT-06", ver, None, sum(1 for r in records if r["M01a"] == ver))
        for ver in versions
    )
    ledger = Ledger()
    build_tables(ledger, records, replace(bare, counters=counters), catalog, versions=versions)
    return MappingProxyType(dict(ledger.members))


def _pct(num: int, den: int) -> str:
    value = (Decimal(num) * 100 / Decimal(den)).quantize(Decimal("0.1"), ROUND_HALF_EVEN)
    return f"{value}"


Path = tuple[object, ...]


class _Render:
    def __init__(self, ledger: Ledger, result: Suppression) -> None:
        self.cells = ledger.cells
        self.result = result
        # Where each ledger cell appears in the document (verification only, never output).
        self.trace: list[tuple[Path, str, str | None]] = []

    def count(self, key: str, path: Path = ()) -> object:
        self.trace.append((path, key, None))
        return SUPPRESSED if self.result.hidden(key) else self.cells[key]

    def traced_ratio(self, num: str, den: str, path: Path) -> object:
        self.trace.append((path, num, den))
        return self.ratio(num, den)

    def ratio(self, num: str, den: str) -> object:
        # Suppression first (SDC-3): "n.c." would otherwise publish a suppressed null base.
        if self.result.hidden(num) or self.result.hidden(den):
            return SUPPRESSED
        if self.cells[den] == 0:
            return NOT_CALCULABLE
        n, d = self.cells[num], self.cells[den]
        return {"n": n, "d": d, "pct": _pct(n, d)}

    def row(self, row: Row, path: Path) -> dict[str, object]:
        out: dict[str, object] = {
            "etiqueta": row.label,
            "conteos": {
                col: self.count(key, (*path, "conteos", col)) for col, key in row.counts.items()
            },
        }
        if row.base is not None:
            out["base"] = self.count(row.base, (*path, "base"))
        if row.ratios:
            out["proporciones"] = {
                name: self.traced_ratio(num, den, (*path, "proporciones", name))
                for name, (num, den) in row.ratios.items()
            }
        return out

    def table(self, table: Table, path: Path) -> dict[str, object]:
        out: dict[str, object] = {
            "id": table.id,
            "titulo": table.title,
            "denominador": table.denominator,
            "textos": list(table.texts),
        }
        if table.group is not None and table.group in self.result.omitted_groups:
            out["estado"] = "omitida"
            out["motivo"] = "alguna celda no cumple el umbral; la tabla completa se omite"
            return out
        out["estado"] = "publicada"
        out["filas"] = [self.row(r, (*path, "filas", i)) for i, r in enumerate(table.rows)]
        out["notas"] = [
            {"etiqueta": label, "valor": self.count(key, (*path, "notas", i, "valor"))}
            for i, (label, key) in enumerate(table.notes)
        ]
        if table.values:
            out["valores"] = dict(table.values)
        return out


@dataclass(frozen=True)
class Trace:
    """Verification view of one analysis (never output): the ledger, the suppression and
    the ledger cell behind every number position of the document."""

    report: Report
    ledger: Ledger
    result: Suppression
    positions: tuple[tuple[Path, str, str | None], ...]


def analyse(
    snapshot: Snapshot,
    *,
    protocol_fingerprint: str,
    preregistration_fingerprint: str,
    k: int = K_THRESHOLD,
    previous: Sequence[Previous] = (),
) -> Report:
    return analyse_traced(
        snapshot,
        protocol_fingerprint=protocol_fingerprint,
        preregistration_fingerprint=preregistration_fingerprint,
        k=k,
        previous=previous,
    ).report


def _reproduce(previous: Sequence[Previous]) -> list[Trace]:
    """Recompute every previous publication, oldest first, each with the ones before it. Its
    bytes must be the published ones: otherwise what was published is not known exactly
    (another analysis version, another protocol) and nothing is published now. Each earlier
    trace is computed once and reused by the later ones (linear, not exponential, cost)."""
    traces: list[Trace] = []
    for index, earlier in enumerate(previous):
        try:
            manifest = json.loads(earlier.document)["manifiesto"]
            protocol = str(manifest["protocolo_huella_sha256"])
            preregistration = str(manifest["preregistro_huella_sha256"])
            threshold = int(manifest["umbral_k"])
        except (ValueError, KeyError, TypeError):
            raise AnalysisError("documento previo ilegible") from None
        trace = analyse_traced(
            earlier.snapshot,
            protocol_fingerprint=protocol,
            preregistration_fingerprint=preregistration,
            k=threshold,
            previous=previous[:index],
            _earlier=tuple(traces),
        )
        if trace.report.document != earlier.document:
            raise AnalysisError(
                "la publicación previa no se reproduce con esta versión de análisis"
            )
        traces.append(trace)
    return traces


def analyse_traced(
    snapshot: Snapshot,
    *,
    protocol_fingerprint: str,
    preregistration_fingerprint: str,
    k: int = K_THRESHOLD,
    previous: Sequence[Previous] = (),
    _earlier: Sequence[Trace] | None = None,
) -> Trace:
    if len(previous) >= MAX_PUBLICATIONS or (
        _earlier is not None and len(_earlier) >= MAX_PUBLICATIONS
    ):
        raise AnalysisError(TOO_MANY_PUBLICATIONS)
    validate(snapshot)
    for earlier in previous:
        validate(earlier.snapshot)
        _check_successive(snapshot, earlier.snapshot)
    earlier_traces = list(_earlier) if _earlier is not None else _reproduce(previous)
    if len(earlier_traces) != len(previous):
        raise AnalysisError("publicaciones previas sin reproducir")
    catalog = _catalog_for(snapshot)
    records = [{**row.answers, "M01a": row.instrument_version} for row in ordered_rows(snapshot)]
    ledger = Ledger(k)
    try:
        tables, sensitivity = build_tables(
            ledger, records, snapshot, catalog, definitional_rows(snapshot)
        )
        own = (len(ledger.cells), ledger.explicit, len(ledger.identities), ledger.constants)
        versions = sorted(
            key.removeprefix("cnt|CNT-10|")
            for key in ledger.cells
            if key.startswith("cnt|CNT-10|") and key not in ("cnt|CNT-10|total",)
        )
        pairs: list[tuple[int, bool, Sequence[str]]] = []
        withdrawals: list[tuple[int, Mapping[str, frozenset[int]], frozenset[int]]] = []
        for index, (trace, earlier) in enumerate(zip(earlier_traces, previous, strict=True)):
            _import_previous(ledger, index, trace)
            withdrawn = withdrawn_rows(earlier.snapshot, snapshot)
            _relate_previous(
                ledger,
                index,
                trace,
                withdrawn,
                _row_bag(earlier.snapshot) == _row_bag(snapshot),
                versions,
            )
            counted = [key for key in trace.ledger.cells if key in trace.ledger.members]
            pairs.append((index, bool(withdrawn), counted))
            withdrawals.append((index, trace.ledger.members, withdrawn))
        if earlier_traces:
            ledger.hints = _candidates(
                ledger,
                pairs,
                (len(earlier_traces) - 1, earlier_traces[-1]),
                withdrawals,
                [p.snapshot for p in previous] + [snapshot],
                [t.ledger for t in earlier_traces] + [ledger],
            )
            if any(withdrawn for _, withdrawn, _ in pairs):
                last = (len(earlier_traces) - 1, earlier_traces[-1])
                ledger.proposer = _own_proposer(ledger, own, pairs, last, earlier_traces)
    except ValueError as error:
        raise AnalysisError(str(error)) from None
    try:
        result = suppress(ledger)
    except ProtectedSuppressed:
        raise AnalysisError(NO_N_VAL) from None
    except LedgerError as error:
        # Fail closed (024-E.6): a cell the audit cannot protect is never published.
        raise AnalysisError(str(error)) from None
    if result.hidden(N_VAL):
        # RB-17 (MNE-10, resolves DV-M09-01): every output declares N_val; an output that
        # cannot declare it safely is not produced.
        raise AnalysisError(NO_N_VAL)
    homogeneous = homogeneous_groups(tables, sensitivity, ledger, result)
    render = _Render(ledger, result)
    snap_fp = fingerprint(snapshot)
    document = {
        "manifiesto": {
            "version_de_analisis": ANALYSIS_VERSION,
            "instantanea": {
                "codigo": snapshot.code,
                "campana": snapshot.campaign,
                "huella_sha256": snap_fp,
                "tipo": snapshot.dataset_kind,
            },
            "versiones": [
                {
                    "codigo": v.code,
                    "tipo": v.kind,
                    "algoritmo": v.algorithm,
                    "huella": v.fingerprint,
                }
                for v in sorted(snapshot.versions, key=lambda v: v.code)
            ],
            "protocolo_huella_sha256": protocol_fingerprint,
            "preregistro_huella_sha256": preregistration_fingerprint,
            "publicaciones_previas": [
                {
                    "instantanea": earlier.snapshot.code,
                    "huella_sha256": hashlib.sha256(earlier.document).hexdigest(),
                }
                for earlier in previous
            ],
            "umbral_k": k,
            "supresion_complementaria": (
                "menor celda compañera (024-E.3; N_val en último lugar) con auditoría lineal "
                "exacta sobre las identidades completas y auditoría de intervalos INT-1 "
                "(ADR-0024, ADR-0025)"
            ),
        },
        "declaraciones": {
            **DECLARATIONS,
            "tamano_N_val": render.count(N_VAL, ("declaraciones", "tamano_N_val")),
            "fechas": {
                "apertura_campana": snapshot.campaign_opens_on,
                "plazo_campana": snapshot.campaign_deadline_on,
                "congelamiento": snapshot.frozen_on,
            },
            "sa03": SA03_LABEL,
        },
        "tablas": [render.table(t, ("tablas", i)) for i, t in enumerate(tables)],
        "sensibilidad": [
            {
                "id": sa_id,
                "descripcion": title,
                "tablas": [
                    render.table(t, ("sensibilidad", s, "tablas", i))
                    for i, t in enumerate(sa_tables)
                ],
            }
            for s, (sa_id, title, sa_tables) in enumerate(sensitivity)
        ],
        "divulgacion": {
            "celdas": own[0],
            "relaciones_explicitas": own[1],
            "identidades": own[2],
            "ceros_estructurales": len(own[3]),
            # With previous publications, the audit also covers their cells, relations and
            # the differences between them (MNE-10): these are the totals audited.
            "auditoria_conjunta": {
                "celdas": len(ledger.cells),
                "relaciones": ledger.relation_count(),
            },
            "supresion_primaria": len(result.primary),
            "supresion_por_intervalos": len(result.by_intervals),
            "supresion_total": len(result.suppressed),
            "grupos_homogeneos_protegidos": homogeneous,
            "tablas_omitidas": sorted(result.omitted_groups),
        },
    }
    body = dumps(document)
    report = Report(body, render_markdown(document, hashlib.sha256(body).hexdigest()), snap_fp)
    return Trace(report, ledger, result, tuple(render.trace))


def _cell_text(value: object) -> str:
    if isinstance(value, dict):
        return f"{value['n']}/{value['d']} ({value['pct']} %)"
    return str(value)


def _md_table(table: Mapping[str, object]) -> list[str]:
    lines = [f"### {table['id']}. {table['titulo']}", "", f"Denominador: {table['denominador']}."]
    if table["estado"] == "omitida":
        lines += ["", f"**Omitida:** {table['motivo']}."]
    else:
        rows = table["filas"]
        assert isinstance(rows, list)
        columns: list[str] = []
        ratios: list[str] = []
        for row in rows:
            for col in row["conteos"]:
                if col not in columns:
                    columns.append(col)
            for name in row.get("proporciones", {}):
                if name not in ratios:
                    ratios.append(name)
        header = ["Fila", *columns, "Base", *ratios]
        lines += ["", "| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
        for row in rows:
            cells = [str(row["etiqueta"])]
            cells += [_cell_text(row["conteos"].get(c, "")) for c in columns]
            cells.append(_cell_text(row.get("base", "")))
            cells += [_cell_text(row.get("proporciones", {}).get(r, "")) for r in ratios]
            lines.append("| " + " | ".join(cells) + " |")
        notes = table.get("notas", [])
        assert isinstance(notes, list)
        for note in notes:
            lines.append(f"- Nota: {note['etiqueta']}: {_cell_text(note['valor'])}.")
        values = table.get("valores", {})
        assert isinstance(values, dict)
        for name, value in sorted(values.items()):
            lines.append(f"- {name}: {value}.")
    texts = table.get("textos", [])
    assert isinstance(texts, list)
    lines += [f"- {text}" for text in texts]
    return [*lines, ""]


def render_markdown(document: Mapping[str, object], document_fingerprint: str) -> bytes:
    manifest = document["manifiesto"]
    declarations = document["declaraciones"]
    assert isinstance(manifest, dict) and isinstance(declarations, dict)
    snapshot = manifest["instantanea"]
    lines = [
        "# MNEMOSYNE: análisis descriptivo de una instantánea sintética",
        "",
        f"Vista derivada del documento JSON con huella SHA-256 `{document_fingerprint}`.",
        "",
        "## Declaraciones",
        "",
        f"- Línea: {declarations['linea']}",
        f"- Población alcanzada: {declarations['poblacion_alcanzada']}",
        f"- Tamaño (N_val): {declarations['tamano_N_val']}",
        "- Fechas: apertura {apertura_campana}, plazo {plazo_campana}, congelamiento "
        "{congelamiento}.".format(**declarations["fechas"]),
        f"- Desviaciones: {declarations['desviaciones_del_preregistro']}",
        f"- Desviaciones provisionales: {declarations['desviaciones_provisionales']}",
        f"- Ceros publicados: {declarations['ceros_publicados']}",
        f"- Empírico y experimental: {declarations['empirico_y_experimental']}",
        f"- SA-03: {declarations['sa03']}.",
        "- Sesgos:",
        *[f"  - {s}" for s in declarations["sesgos"]],
        "- Riesgo residual:",
        *[f"  - {s}" for s in declarations["riesgo_residual"]],
        "- No ejecutado:",
        *[f"  - {s}" for s in declarations["no_ejecutado"]],
        "",
        "## Manifiesto",
        "",
        f"- Versión de análisis: {manifest['version_de_analisis']}",
        f"- Instantánea: {snapshot['codigo']} (campaña {snapshot['campana']}), "
        f"huella `{snapshot['huella_sha256']}`",
        f"- Protocolo: `{manifest['protocolo_huella_sha256']}`",
        f"- Preregistro: `{manifest['preregistro_huella_sha256']}`",
        f"- Umbral k = {manifest['umbral_k']}; supresión complementaria: "
        f"{manifest['supresion_complementaria']}",
        "- Publicaciones previas auditadas en conjunto: "
        + (
            ", ".join(
                f"{p['instantanea']} `{p['huella_sha256']}`"
                for p in manifest["publicaciones_previas"]
            )
            or "ninguna"
        ),
        *[f"- {v['tipo']}: {v['codigo']} `{v['huella']}`" for v in manifest["versiones"]],
        "",
        "## Tablas preregistradas",
        "",
    ]
    tables = document["tablas"]
    assert isinstance(tables, list)
    for table in tables:
        lines += _md_table(table)
    lines += ["## Análisis de sensibilidad (internos)", ""]
    sensitivity = document["sensibilidad"]
    assert isinstance(sensitivity, list)
    for block in sensitivity:
        lines += [f"## {block['id']}: {block['descripcion']}", ""]
        for table in block["tablas"]:
            lines += _md_table(table)
    disclosure = document["divulgacion"]
    assert isinstance(disclosure, dict)
    lines += [
        "## Control de divulgación",
        "",
        f"- Celdas: {disclosure['celdas']}; relaciones explícitas: "
        f"{disclosure['relaciones_explicitas']}; identidades: {disclosure['identidades']}.",
        f"- Ceros estructurales publicados: {disclosure['ceros_estructurales']}; grupos "
        f"homogéneos protegidos (ATR-1): {disclosure['grupos_homogeneos_protegidos']}.",
        f"- Supresión primaria: {disclosure['supresion_primaria']}; por intervalos: "
        f"{disclosure['supresion_por_intervalos']}; total suprimido: "
        f"{disclosure['supresion_total']}.",
        f"- Tablas omitidas: {', '.join(disclosure['tablas_omitidas']) or 'ninguna'}.",
    ]
    return ("\n".join(lines) + "\n").encode("utf-8")
