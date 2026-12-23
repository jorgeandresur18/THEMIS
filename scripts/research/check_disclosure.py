"""MNE-10/MNE-11: independent disclosure checker (ADR-0024 to ADR-0026; 024-E.5 to 024-E.9).

It does not reuse the engine's audit. The attacker it models knows only what the published
documents show: counts, the ``n``/``d`` of every proportion and, for "n.c.", a null base.
Its relations are built here:
- the explicit relations the engine declares, each one checked on the rows it counts;
- its own complete identities (``own_identities``): every linear relation between record
  counts that holds on every row of the snapshot and of the synthetic universe of valid
  records. Computed as the column space of the signatures (modulo 2**31 - 1, pivot on the
  largest key, never the engine's prime, order or code), each non-pivot cell written as a
  combination of the pivots;
- its own counter invariants: totals by version, CNT-06 = N_val + CNT-10 and, when it holds,
  CNT-01 = sum of CNT-01c.
A hidden secret cell (below k or shown as suppressed) must not be fixed by the visible values.
The only zeros shown are structural: each one must be in a catalogue of the instrument's rules
(``rule_zeros``, a method distinct from the engine's enumeration). Each cell the document shows
as suppressed below k must come with an INT-1 certificate the checker verifies on its own
relations: two integer, non-negative solutions, moving only hidden cells, at least k apart.

Successive publications (MNE-11): for every pair of publications a < b the checker finds
the withdrawn responses itself (multiset difference of the rows) and builds its own groups:
``diff`` (added) without withdrawals; otherwise ``stay``, ``wd`` (withdrawn) and ``add``, with
``prev = stay + wd`` and ``cur = stay + add``, the identities on each group, counters that only
grow and, by version, ``diff CNT-10 = wd(n) + tr`` and ``diff CNT-06 = add(n) + tr``. Withdrawn
and added groups below k are secret (except N_val and N by version, published by counters).

Scenarios: the MNE-08 reference dataset; withdrawals (CNT-10 > 0); an empty category; two
channels; two successive publications of one campaign (300 then 433 responses), audited
together; withdrawals only between two publications; three publications with withdrawals and
additions, of which the first two are audited and the third must be refused (at most two
publications per campaign in R0/S0, 024-E.10.6, finding B-1); a universe too small to
contain every valid combination. Then mutations of the engine the checker must detect:
no identities, no INT-1, a data zero taken as structural, withdrawn groups not protected.
Synthetic data only. Exit code 0 only if nothing leaks and every mutation is detected.
"""

from __future__ import annotations

import json
import re
import sys
import time
from collections import Counter
from collections.abc import Callable, Iterable, Iterator, Mapping, Sequence
from contextlib import contextmanager
from dataclasses import dataclass, field, replace
from functools import partial
from pathlib import Path
from typing import TYPE_CHECKING, Any

_HERE = Path(__file__).resolve()
if (
    not TYPE_CHECKING
    and len(_HERE.parents) > 2
    and (_HERE.parents[2] / "apps/api/src").is_dir()
):
    ROOT = _HERE.parents[2]
    sys.path[:0] = [
        str(ROOT / "apps/api/src"),
        str(ROOT / "research/mnemosyne"),
        str(_HERE.parent),
    ]

from build_reference_batch import reference_records  # noqa: E402
from check_analysis import reference_snapshot  # noqa: E402

from themis.research.analysis import disclosure as engine_disclosure  # noqa: E402
from themis.research.analysis import report as engine  # noqa: E402
from themis.research.analysis.report import (  # noqa: E402
    N_VAL,
    NOT_CALCULABLE,
    SUPPRESSED,
    AnalysisError,
    Previous,
    Trace,
    analyse_traced,
    definitional_rows,
)
from themis.research.analysis.snapshot import (  # noqa: E402
    CounterValue,
    Snapshot,
    instrument_items,
    ordered_rows,
)
from themis.research.domain.catalog import parent_from_code, syn_cat_v1  # noqa: E402

PRIME = (1 << 31) - 1  # not the engine's prime
FP: dict[str, Any] = {
    "protocol_fingerprint": "0" * 64,
    "preregistration_fingerprint": "1" * 64,
}


def traced(snapshot: Snapshot, previous: Sequence[Previous] = ()) -> Trace:
    return analyse_traced(snapshot, previous=previous, **FP)


Relation = dict[str, int]  # cell -> integer coefficient, sum(c * cell) == 0


class Leak(AssertionError):
    pass


def _at(document: object, path: Sequence[object]) -> object:
    node = document
    for step in path:
        if isinstance(node, dict) and isinstance(step, str) and step in node:
            node = node[step]
        elif isinstance(node, list) and isinstance(step, int) and step < len(node):
            node = node[step]
        else:
            raise Leak(f"posición {list(path)} ausente del documento")
    return node


def suppressed_positions(trace: Trace) -> set[str]:
    document = json.loads(trace.report.document)
    return {
        key
        for path, key, den in trace.positions
        if den is None and _at(document, path) == SUPPRESSED
    }


def visible_values(trace: Trace) -> dict[str, int]:
    """What the document shows, by ledger cell; every shown number must be the true one."""
    document = json.loads(trace.report.document)
    cells = trace.ledger.cells
    shown: dict[str, int] = {}

    def see(key: str, value: object) -> None:
        if not isinstance(value, int) or isinstance(value, bool) or value != cells[key]:
            raise Leak(f"{key}: el documento muestra {value!r}, no {cells[key]}")
        shown[key] = value

    for path, key, den in trace.positions:
        value = _at(document, path)
        if den is None:
            if value != SUPPRESSED:
                see(key, value)
        elif isinstance(value, dict):
            see(key, value["n"])
            see(den, value["d"])
        elif value == NOT_CALCULABLE:
            see(den, 0)  # "n.c." reveals a null base
        elif value != SUPPRESSED:
            raise Leak(f"{list(path)}: valor de proporción inesperado {value!r}")
    return shown


def _own(cells: Mapping[str, object]) -> list[str]:
    return [key for key in cells if "#" not in key]


def explicit_relations(trace: Trace) -> list[Relation]:
    """The engine's explicit relations of one publication, checked on the rows they count."""
    ledger = trace.ledger
    rows = ledger.members
    out: list[Relation] = []
    for total, parts in ledger.constraints:
        if "#" in total or any("#" in p for p in parts):
            continue  # links between publications: rebuilt here (``joint``)
        if total in rows and all(p in rows for p in parts):
            union: set[int] = set()
            for p in parts:
                if union & rows[p]:
                    raise Leak(f"relación {total}: partes solapadas")
                union |= rows[p]
            if union != rows[total]:
                raise Leak(f"relación {total}: las partes no cubren el total")
        relation: Relation = {total: 1}
        for p in parts:
            relation[p] = relation.get(p, 0) - 1
        out.append({k: v for k, v in relation.items() if v})
    return out


def own_identities(
    cells: Sequence[str], sources: Iterable[Mapping[str, frozenset[int]]]
) -> list[Relation]:
    """Complete identities between record counts: every count vector of valid records lies in
    the span of the signatures (the set of counts each record is in). With a fully reduced
    basis of that span pivoted on cells, each non-pivot cell equals a fixed combination of the
    pivot cells. Modular arithmetic; coefficients lifted to least absolute value and then
    checked exactly on every signature."""
    wanted = set(cells)
    signatures: set[frozenset[str]] = set()
    for source in sources:
        by_row: dict[int, set[str]] = {}
        for key, rows in source.items():
            if key in wanted:
                for row in rows:
                    by_row.setdefault(row, set()).add(key)
        signatures |= {frozenset(found) for found in by_row.values()}
    basis: dict[str, dict[str, int]] = {}
    for signature in sorted(signatures, key=sorted):
        vector = dict.fromkeys(signature, 1)
        for pivot in [
            c for c in vector if c in basis
        ]:  # reduced basis: one pass suffices
            factor = vector.get(pivot, 0)
            if factor:
                for c, v in basis[pivot].items():
                    value = (vector.get(c, 0) - factor * v) % PRIME
                    if value:
                        vector[c] = value
                    else:
                        vector.pop(c, None)
        if not vector:
            continue
        pivot = max(vector)
        inverse = pow(vector[pivot], PRIME - 2, PRIME)
        vector = {c: v * inverse % PRIME for c, v in vector.items()}
        for other in basis.values():
            factor = other.get(pivot, 0)
            if factor:
                for c, v in vector.items():
                    value = (other.get(c, 0) - factor * v) % PRIME
                    if value:
                        other[c] = value
                    else:
                        other.pop(c, None)
        basis[pivot] = vector

    def lift(value: int) -> int:
        return value if value <= PRIME // 2 else value - PRIME

    out: list[Relation] = []
    for cell in sorted(wanted - set(basis)):
        relation: Relation = {cell: 1}
        for pivot, vector in basis.items():
            if cell in vector:
                relation[pivot] = -lift(vector[cell])
        out.append(relation)
    for signature in signatures:
        for relation in out:
            if sum(c for k, c in relation.items() if k in signature):
                raise Leak("identidad propia no exacta: elevar los coeficientes falló")
    return out


def counter_relations(cells: Mapping[str, int], snapshot: Snapshot) -> list[Relation]:
    versions = sorted({row.instrument_version for row in snapshot.rows})
    out: list[Relation] = []

    def rel(total: str, parts: Iterable[str]) -> None:
        members = [p for p in parts if p in cells]
        if total in cells and members:
            if cells[total] != sum(cells[p] for p in members):
                raise Leak(f"invariante de contadores falso: {total}")
            relation: Relation = {total: 1}
            for p in members:
                relation[p] = relation.get(p, 0) - 1
            out.append(relation)

    tags = {
        k.split("|")[1] + ("|" + k.split("|")[2] if k.count("|") == 3 else "")
        for k in cells
        if k.startswith("cnt|")
    }
    for tag in sorted(tags):
        rel(f"cnt|{tag}|total", [f"cnt|{tag}|{v}" for v in (*versions, "residual")])
    channels = sorted({k.split("|")[2] for k in cells if k.startswith("cnt|CNT-01c|")})
    for col, n_key in [*((v, f"M01a={v}|n") for v in versions), ("total", N_VAL)]:
        rel(f"cnt|CNT-06|{col}", [n_key, f"cnt|CNT-10|{col}"])
        by_channel = [f"cnt|CNT-01c|{ch}|{col}" for ch in channels]
        if f"cnt|CNT-01|{col}" in cells and cells[f"cnt|CNT-01|{col}"] == sum(
            cells.get(k, 0) for k in by_channel
        ):
            rel(f"cnt|CNT-01|{col}", by_channel)
    return out


def fixed(relations: Sequence[Relation], unknown: set[str]) -> set[str]:
    """Unknown cells fixed by the relations once every other cell is known (modular RREF)."""
    pivots: dict[str, dict[str, int]] = {}
    for relation in relations:
        row = {k: v % PRIME for k, v in relation.items() if k in unknown and v % PRIME}
        for col in sorted((c for c in row if c in pivots), reverse=True):
            factor = row.get(col, 0)
            if factor:
                for c, v in pivots[col].items():
                    row[c] = (row.get(c, 0) - factor * v) % PRIME
                row = {c: v for c, v in row.items() if v}
        if not row:
            continue
        pivot = max(row)  # the engine takes another pivot
        inverse = pow(row[pivot], PRIME - 2, PRIME)
        row = {c: v * inverse % PRIME for c, v in row.items()}
        for other in pivots.values():
            factor = other.get(pivot, 0)
            if factor:
                for c, v in row.items():
                    other[c] = (other.get(c, 0) - factor * v) % PRIME
                for c in [c for c, v in other.items() if not v]:
                    del other[c]
        pivots[pivot] = row
    return {p for p, row in pivots.items() if len(row) == 1}


# ---- zeros by definition from a catalogue of the instrument's rules (024-E.6) --------------
# Each rule is stated from the dictionary and the validator, not from the engine's code:
# - IL-1 (RL-06): V05 = yes and V06a = no.
# - Skips (RL-04 c): V06b and V06c are SE if and only if V06a is not "yes".
# - Canton (RL-04 e): a substantive V16 is a canton of V02; its parent is fixed by its code.
# - Configurations (protocol §7.3): a binary input is NAp only for NA or SE, and AND/OR are
#   NAp only if an input is; CD-1 reads V04, V10, V11; CD-2 also V08; CD-3 V04 and V05; CD-5
#   V13 (never NAp) and V06a; CD-4 is NAp exactly when V06a = no. CD-3 = AND(V04 is a dependent
#   contract, V05 = no), and AND is F as soon as one input is F.
# Anything else is not proven here: a zero outside the catalogue may not be shown.

UNKNOWN_STATES = frozenset({"NS", "PNR", "OM", "AB"})
OTHER = "<otro valor sustantivo>"  # territorial values that are not item codes
NAP_INPUTS = {
    "CD1": ("V04", "V10", "V11"),
    "CD2": ("V04", "V10", "V11", "V08"),
    "CD3": ("V04", "V05"),
    "CD5": ("V06a",),
}
CONFIG_ROLES = {
    "V": {"V"},
    "F": {"F"},
    "I": {"I"},
    "NAp": {"NAp"},
    "N_det": {"V", "F"},
    "N_apl": {"V", "F", "I"},
    "V+IND": {"V", "I"},
    "JV": {"I"},
    "IND_not_JV": {"I"},
    **{f"P{i}": {"V"} for i in range(1, 6)},
}


class Rules:
    def __init__(self, snapshot: Snapshot) -> None:
        self.items = instrument_items(snapshot)
        self.catalog = syn_cat_v1()

    def everything(self, var: str) -> set[str]:
        item = self.items[var]
        return {*item.codes, *item.states, *([OTHER] if item.territorial else [])}

    def substantive(self, var: str) -> set[str]:
        item = self.items[var]
        return {*item.codes, *([OTHER] if item.territorial else [])}

    def role_values(self, var: str, role: str) -> set[str] | None:
        item = self.items[var]
        unknown = set(item.states) & UNKNOWN_STATES
        if role in item.codes or role in item.states:
            return {role}
        if role in ("unk", "sin_valor_sustantivo"):
            return unknown
        if role == "N_sus" or role.endswith("|not"):
            return self.substantive(var)
        if role == "N_apl":
            return self.substantive(var) | unknown
        if role == "NS+PNR":
            return set(item.states) & {"NS", "PNR"}
        if role.endswith("+unk") and role[:-4] in item.codes:
            return {role[:-4]} | unknown
        if role.startswith("not_") and role[4:] in item.codes:
            return self.substantive(var) - {role[4:]}
        return None

    def other_province_is_impossible(self, canton: str) -> bool:
        unit = self.catalog.unit(canton)
        parent = parent_from_code(canton)
        return bool(
            unit
            and unit.level == "canton"
            and unit.unit_type == "regular"
            and unit.selectable
            and parent is not None
            and unit.parent_code == parent
        )

    def constraints(self, scope: str) -> dict[str, set[str]] | None:
        """Values each variable may take in the scope; None if the scope is impossible."""
        allowed: dict[str, set[str]] = {}

        def restrict(var: str, values: set[str]) -> None:
            allowed[var] = allowed.get(var, self.everything(var)) & values

        for prefix, rule in (
            ("SA01x:", {"V05": {"yes"}, "V06a": {"no"}}),
            ("SA02x:", {"V04": {"paid_internship"}}),
            ("SA02:", {"V04": self.everything("V04") - {"paid_internship"}}),
            ("SA01:", {}),  # not IL-1: not a restriction of single variables
        ):
            if scope.startswith(prefix):
                scope = scope[len(prefix) :]
                for var, values in rule.items():
                    restrict(var, values)
                break
        if scope.startswith("T13:"):
            body = scope[len("T13:") :]
            if body.startswith("V16=") and body.endswith("&other"):
                if self.other_province_is_impossible(
                    body[len("V16=") : -len("&other")]
                ):
                    return None
            return allowed
        if "=" in scope:
            var, label = scope.split("=", 1)
            if var in self.items:
                item = self.items[var]
                if label in item.codes or label in item.states:
                    restrict(var, {label})
                elif label == "sin_valor_sustantivo":
                    restrict(var, set(item.states) & UNKNOWN_STATES)
                elif item.territorial and self.catalog.unit(label) is not None:
                    restrict(var, {OTHER})
        return allowed

    def configuration_states(
        self, name: str, allowed: Mapping[str, set[str]]
    ) -> set[str]:
        def values(var: str) -> set[str]:
            return allowed.get(var, self.everything(var))

        states = {"V", "F", "I", "NAp"}
        if name in NAP_INPUTS and not any(
            values(v) & {"NA", "SE"} for v in NAP_INPUTS[name]
        ):
            states.discard("NAp")
        if name == "CD3" and (
            values("V05") <= {"yes"}
            or values("V04") <= set(self.items["V04"].codes) - {"dependent_contract"}
        ):
            states = {"F"}
        if name == "CD4" and values("V06a") <= {"no"}:
            states = {"NAp"}
        return states

    def is_zero(self, key: str) -> bool:
        scope, *rest = key.split("|")
        allowed = self.constraints(scope)
        if allowed is None:
            return True
        if rest[:1] == ["IL1"] and rest[1:] == ["yes"]:
            for var, values in (("V05", {"yes"}), ("V06a", {"no"})):
                allowed[var] = allowed.get(var, self.everything(var)) & values
            rest = ["n"]
        # Skips (RL-04 c).
        v06a = allowed.get("V06a")
        if v06a is not None and "yes" not in v06a:
            for var in ("V06b", "V06c"):
                allowed[var] = allowed.get(var, self.everything(var)) & {"SE"}
        if any(not values for values in allowed.values()):
            return True
        if rest == ["n"] or not rest:
            return False
        var, role = rest[0], "|".join(rest[1:])
        if var in CONFIG_ROLES or var.startswith("CD"):
            accepted = CONFIG_ROLES.get(role)
            return accepted is not None and not accepted & self.configuration_states(
                var, allowed
            )
        if var not in self.items:
            return False
        accepted_values = self.role_values(var, role)
        if accepted_values is None:
            return False
        return not accepted_values & allowed.get(var, self.everything(var))


def rule_zeros(trace: Trace, snapshot: Snapshot) -> set[str]:
    rules = Rules(snapshot)
    zeros = {key for key in _own(trace.ledger.members) if rules.is_zero(key)}
    wrong = [key for key in zeros if trace.ledger.cells[key]]
    if wrong:
        raise Leak(f"regla del catálogo contradicha por los datos: {sorted(wrong)[:6]}")
    return zeros


# ---- the attacker of one or several publications -----------------------------------------


@dataclass
class Attacker:
    cells: dict[str, int] = field(default_factory=dict)
    relations: list[Relation] = field(default_factory=list)
    explicit: list[Relation] = field(default_factory=list)  # without the identities
    visible: dict[str, int] = field(default_factory=dict)
    secret: set[str] = field(default_factory=set)
    # Cells shown as suppressed below k: each needs a verified INT-1 certificate.
    certify: set[str] = field(default_factory=set)
    structural: set[str] = field(default_factory=set)

    def add(
        self, prefix: str, trace: Trace, snapshot: Snapshot
    ) -> tuple[list[str], int]:
        """The publication of ``trace`` under ``prefix``; returns its record cells and k."""
        k = int(json.loads(trace.report.document)["manifiesto"]["umbral_k"])
        cells = {key: trace.ledger.cells[key] for key in _own(trace.ledger.cells)}
        records = sorted(key for key in cells if key in trace.ledger.members)
        for key, n in cells.items():
            self.cells[prefix + key] = n
        explicit = explicit_relations(trace) + counter_relations(cells, snapshot)
        self.explicit += [{prefix + c: v for c, v in r.items()} for r in explicit]
        shown = visible_values(trace)
        self.visible |= {prefix + key: v for key, v in shown.items()}
        structural = rule_zeros(trace, snapshot)
        self.structural |= {prefix + key for key in structural}
        zeros_shown = {key for key, v in shown.items() if v == 0} - structural
        if zeros_shown:
            raise Leak(
                f"ceros publicados que no son estructurales: {sorted(zeros_shown)[:6]}"
            )
        # A difference between publications is a constant only if its cell is structural.
        claimed = {key for key in trace.result.constants if "#" not in key}
        if claimed - structural:
            extra = sorted(claimed - structural)[:6]
            raise Leak(
                f"el motor declara constantes que no son ceros por definición: {extra}"
            )
        small = {key for key, n in cells.items() if n < k} - structural
        suppressed = suppressed_positions(trace)
        self.secret |= {prefix + key for key in small | suppressed}
        self.certify |= {prefix + key for key in suppressed if cells[key] < k}
        exposed = (small | suppressed) & set(shown)
        if exposed:
            raise Leak(f"celdas secretas mostradas: {sorted(exposed)[:6]}")
        return records, k


def _identities(
    attacker: Attacker,
    prefixes: Sequence[str],
    trace: Trace,
    records: Sequence[str],
    snapshot: Snapshot,
) -> None:
    data = {key: trace.ledger.members[key] for key in records}
    basis = own_identities(records, (data, definitional_rows(snapshot)))
    for prefix in prefixes:
        attacker.relations += [{prefix + c: v for c, v in r.items()} for r in basis]


def single(trace: Trace, snapshot: Snapshot) -> Attacker:
    attacker = Attacker()
    records, _ = attacker.add("", trace, snapshot)
    _identities(attacker, [""], trace, records, snapshot)
    attacker.relations += attacker.explicit
    return attacker


_VERSION_N = re.compile(r"M01a=[^|]*\|n")


def withdrawn_positions(earlier: Snapshot, current: Snapshot) -> frozenset[int]:
    """Rows of ``earlier`` (by position in its canonical order) absent from ``current``.
    Equal rows are interchangeable for every count, so any choice among them gives the same
    groups; the checker takes the first ones."""

    def key(row: Any) -> tuple[str, str, str]:
        return (
            row.instrument_version,
            row.consent_version,
            json.dumps(dict(row.answers), sort_keys=True, ensure_ascii=False),
        )

    surplus = Counter(key(r) for r in earlier.rows) - Counter(
        key(r) for r in current.rows
    )
    chosen: list[int] = []
    for position, row in enumerate(ordered_rows(earlier)):
        if surplus[key(row)] > 0:
            surplus[key(row)] -= 1
            chosen.append(position)
    return frozenset(chosen)


def _pair(
    attacker: Attacker,
    tag: str,
    earlier: tuple[Snapshot, Trace, str],
    later: tuple[Snapshot, Trace, str],
    records: Sequence[str],
    k: int,
) -> list[str]:
    """Groups between two publications; returns the prefixes the identities apply to."""
    (snap_a, trace_a, pa), (snap_b, trace_b, pb) = earlier, later
    cells = attacker.cells
    withdrawn = withdrawn_positions(snap_a, snap_b)

    def secret(cell: str, key: str, value: int, exempt: bool) -> None:
        if 0 < value < k and not exempt and pb + key not in attacker.structural:
            attacker.secret.add(cell)
            attacker.certify.add(cell)

    if not withdrawn:
        added = cells[pb + N_VAL] - cells[pa + N_VAL]
        for key in records:
            diff = cells[pb + key] - cells[pa + key]
            if diff < 0:
                raise Leak(f"{key}: un recuento disminuye entre publicaciones")
            cells[f"diff{tag}#{key}"] = diff
            attacker.explicit.append(
                {pb + key: 1, pa + key: -1, f"diff{tag}#{key}": -1}
            )
            if added:
                secret(f"diff{tag}#{key}", key, diff, key == N_VAL)
        return [f"diff{tag}#"]
    members = trace_a.ledger.members
    for key in records:
        wd = len(members[key] & withdrawn)
        stay = cells[pa + key] - wd
        add = cells[pb + key] - stay
        if add < 0:
            raise Leak(f"{key}: faltan respuestas retiradas entre publicaciones")
        for kind, value in (("stay", stay), ("wd", wd), ("add", add)):
            cells[f"{kind}{tag}#{key}"] = value
        attacker.explicit.append(
            {pa + key: 1, f"stay{tag}#{key}": -1, f"wd{tag}#{key}": -1}
        )
        attacker.explicit.append(
            {pb + key: 1, f"stay{tag}#{key}": -1, f"add{tag}#{key}": -1}
        )
        exempt = key == N_VAL or _VERSION_N.fullmatch(key) is not None
        secret(f"wd{tag}#{key}", key, wd, exempt)
        secret(f"add{tag}#{key}", key, add, exempt)
    own_a = set(_own(trace_a.ledger.cells))
    for key in _own(trace_b.ledger.cells):
        if not key.startswith("cnt|") or key not in own_a:
            continue
        diff = cells[pb + key] - cells[pa + key]
        if diff < 0:
            raise Leak(f"{key}: un contador disminuye entre publicaciones")
        cells[f"diff{tag}#{key}"] = diff
        attacker.explicit.append({pb + key: 1, pa + key: -1, f"diff{tag}#{key}": -1})
    for key in records:
        match = re.fullmatch(r"M01a=(.*)\|n", key)
        if match is None:
            continue
        version = match.group(1)
        withdrawals = f"diff{tag}#cnt|CNT-10|{version}"
        saved = f"diff{tag}#cnt|CNT-06|{version}"
        if withdrawals not in cells or saved not in cells:
            raise Leak(f"{version}: contadores de retiro ausentes entre publicaciones")
        transient = cells[withdrawals] - cells[f"wd{tag}#{key}"]
        if transient < 0:
            raise Leak(f"{version}: retiros sin reflejo en CNT-10")
        cells[f"tr{tag}#{version}"] = transient
        attacker.explicit.append(
            {withdrawals: 1, f"wd{tag}#{key}": -1, f"tr{tag}#{version}": -1}
        )
        attacker.explicit.append(
            {saved: 1, f"add{tag}#{key}": -1, f"tr{tag}#{version}": -1}
        )
    return [f"stay{tag}#", f"wd{tag}#", f"add{tag}#"]


def chain(publications: Sequence[tuple[Snapshot, Trace]]) -> Attacker:
    """Every publication of a campaign, oldest first; the last one is being published. The
    pair cells between two earlier publications a < b are named ``<kind><a>_<b>#``, between an
    earlier one and the last ``<kind><a>#`` (the engine's names, so that its certificates can
    be checked); their values and secrecy are the checker's own."""
    attacker = Attacker()
    last = len(publications) - 1
    tagged = [
        (snap, trace, "" if i == last else f"prev{i}#")
        for i, (snap, trace) in enumerate(publications)
    ]
    records: list[str] | None = None
    k = 0
    for snap, trace, prefix in tagged:
        own, k_own = attacker.add(prefix, trace, snap)
        if records is None:
            records, k = own, k_own
        elif own != records or k_own != k:
            raise Leak(
                "escenario no soportado: las publicaciones tienen recuentos distintos"
            )
    assert records is not None
    prefixes = [prefix for _, _, prefix in tagged]
    for b in range(1, last + 1):
        for a in range(b):
            tag = f"{a}" if b == last else f"{a}_{b}"
            prefixes += _pair(attacker, tag, tagged[a], tagged[b], records, k)
    snapshot, trace = publications[-1]
    # A constant between publications must be a structural zero or a group known empty.
    for key in trace.result.constants:
        if "#" in key and not key.startswith("prev"):
            base = key.split("#", 1)[1]
            if base not in attacker.structural and attacker.cells.get(key, 0):
                raise Leak(f"el motor declara constante una diferencia no nula: {key}")
    _identities(attacker, prefixes, trace, records, snapshot)
    attacker.relations += attacker.explicit
    return attacker


def verify_certificates(attacker: Attacker, trace: Trace, hidden: set[str]) -> int:
    """Each cell shown as suppressed below k has two integer, non-negative solutions of the
    attacker's relations, moving only hidden cells, at least k apart (INT-1)."""
    k = trace.ledger.k
    index: dict[str, list[Relation]] = {}
    for relation in attacker.relations:
        for key in relation:
            index.setdefault(key, []).append(relation)
    checked = 0
    for key in sorted(attacker.certify):
        certificate = trace.result.intervals.get(key)
        if certificate is None:
            raise Leak(f"{key}: suprimida bajo k sin certificado INT-1")
        values = []
        for point in (certificate.low_point, certificate.high_point):
            if not set(point) <= hidden:
                raise Leak(f"{key}: el certificado mueve celdas visibles")
            if any(type(d) is not int for d in point.values()):
                raise Leak(f"{key}: el certificado no es entero")
            if any(attacker.cells[c] + d < 0 for c, d in point.items()):
                raise Leak(f"{key}: el certificado tiene recuentos negativos")
            touched = {id(r): r for c in point for r in index.get(c, [])}
            for relation in touched.values():
                if sum(v * point.get(c, 0) for c, v in relation.items()):
                    raise Leak(f"{key}: el certificado incumple una relación")
            values.append(attacker.cells[key] + point.get(key, 0))
        if values[1] - values[0] < k:
            raise Leak(f"{key}: intervalo {values} menor que k")
        checked += 1
    return checked


_CLOCK = [time.perf_counter()]


def _phase(name: str) -> None:
    """Progress on stderr with the seconds since the previous mark (runs are long)."""
    now = time.perf_counter()
    print(f"  [{now - _CLOCK[0]:.0f} s] {name}", file=sys.stderr, flush=True)
    _CLOCK[0] = now


def check(attacker: Attacker, trace: Trace) -> dict[str, int]:
    """Raise Leak if the published documents disclose a secret cell; return a summary."""
    hidden = set(attacker.cells) - set(attacker.visible)
    _phase("explícitas")
    leaks = fixed(attacker.explicit, hidden) & attacker.secret
    if leaks:
        raise Leak(f"recuperables con las relaciones explícitas: {sorted(leaks)[:6]}")
    _phase("identidades")
    leaks = fixed(attacker.relations, hidden) & attacker.secret
    if leaks:
        raise Leak(f"recuperables con las identidades: {sorted(leaks)[:6]}")
    _phase("certificados")
    certified = verify_certificates(attacker, trace, hidden)
    _phase("fin")
    return {
        "visibles": len(attacker.visible),
        "secretas": len(attacker.secret),
        "ceros_estructurales_publicados": sum(
            1
            for key, v in attacker.visible.items()
            if v == 0 and key in attacker.structural
        ),
        "certificados_INT1_verificados": certified,
        "relaciones": len(attacker.relations),
    }


# ---- scenarios ---------------------------------------------------------------------------


def variants(base: Snapshot) -> dict[str, Snapshot]:
    version = base.rows[0].instrument_version
    rows = len(base.rows)

    def counters(
        *extra: CounterValue, saved: int, opened: Sequence[CounterValue] = ()
    ) -> tuple[CounterValue, ...]:
        kept = [
            c
            for c in base.counters
            if c.code not in {"CNT-06", *(o.code for o in opened)}
        ]
        return (*kept, *opened, CounterValue("CNT-06", version, None, saved), *extra)

    sizes: dict[str, int] = {}
    for row in base.rows:
        code = row.answers.get("V03")
        if isinstance(code, str) and code.startswith("act_"):
            sizes[code] = sizes.get(code, 0) + 1
    emptied = min(sizes, key=lambda c: (sizes[c], c))
    kept_rows = tuple(r for r in base.rows if r.answers.get("V03") != emptied)
    return {
        "referencia": base,
        "retiros CNT-10 = 3": replace(
            base,
            counters=counters(CounterValue("CNT-10", version, None, 3), saved=rows + 3),
        ),
        f"categoría vacía V03 = {emptied}": replace(
            base, rows=kept_rows, counters=counters(saved=len(kept_rows))
        ),
        "dos canales CH-01 495 y CH-02 5": replace(
            base,
            counters=counters(
                saved=rows,
                opened=(
                    CounterValue("CNT-01", version, None, 500),
                    CounterValue("CNT-01c", version, "CH-01", 495),
                    CounterValue("CNT-01c", version, "CH-02", 5),
                ),
            ),
        ),
    }


def earlier_freeze(base: Snapshot, size: int) -> Snapshot:
    """The same campaign frozen in a pause, with the first ``size`` responses."""
    version = base.rows[0].instrument_version
    rows = tuple(sorted(base.rows, key=lambda r: r.sort_key)[:size])
    return replace(
        base,
        code=base.code + "-previa",
        campaign_status="paused",
        frozen_on="2026-12-10",
        rows=rows,
        counters=(
            CounterValue("CNT-01", version, None, size + 50),
            CounterValue("CNT-01c", version, "CH-01", size + 50),
            CounterValue("CNT-02", version, None, size + 30),
            CounterValue("CNT-06", version, None, size),
        ),
    )


def successive(base: Snapshot) -> tuple[Trace, Attacker]:
    earlier = earlier_freeze(base, 300)
    first = traced(earlier)
    print(
        f"publicación previa (300): sin fugas; {check(single(first, earlier), first)}"
    )
    _phase("auditoría conjunta del motor")
    trace = traced(base, [Previous(earlier, first.report.document)])
    _phase("atacante conjunto")
    attacker = chain([(earlier, first), (base, trace)])
    return trace, attacker


def freeze_of(
    base: Snapshot, code: str, day: str, rows: Sequence[Any], withdrawn: int
) -> Snapshot:
    """A freeze of the campaign with ``rows`` and ``withdrawn`` withdrawals so far."""
    version = base.rows[0].instrument_version
    saved = len(rows) + withdrawn
    return replace(
        base,
        code=code,
        campaign_status="paused",
        frozen_on=day,
        rows=tuple(rows),
        counters=(
            CounterValue("CNT-01", version, None, saved + 50),
            CounterValue("CNT-01c", version, "CH-01", saved + 50),
            CounterValue("CNT-02", version, None, saved + 30),
            CounterValue("CNT-06", version, None, saved),
            CounterValue("CNT-10", version, None, withdrawn),
        ),
    )


def withdrawal_scenarios(base: Snapshot) -> dict[str, list[Snapshot]]:
    """Withdrawals only (300 -> 296), and three publications with withdrawals and additions
    (300 -> 296 + 80 -> 373 + 57 = 430, the last 3 withdrawn after the second freeze)."""
    rows = sorted(base.rows, key=lambda r: r.sort_key)
    first = rows[:300]
    gone = {3, 17, 50, 120}
    second = [r for i, r in enumerate(first) if i not in gone]
    p1 = freeze_of(base, base.code + "-r1", "2026-12-08", first, 0)
    only = freeze_of(base, base.code + "-r2", "2026-12-12", second, 4)
    grown = [*second, *rows[300:380]]
    p2 = freeze_of(base, base.code + "-r2b", "2026-12-12", grown, 4)
    later = {
        5,
        210,
        330,
    }  # positions in ``rows``: two from the first freeze, one added after
    third = [r for r in grown if rows.index(r) not in later] + rows[380:]
    p3 = replace(
        freeze_of(base, base.code + "-r3", base.frozen_on, third, 7),
        campaign_status=base.campaign_status,
    )
    return {
        "solo retiros (300 y 296)": [p1, only],
        "tres publicaciones con retiros": [p1, p2, p3],
    }


def run_chain(snapshots: Sequence[Snapshot]) -> tuple[Trace, Attacker]:
    traces: list[Trace] = []
    for i, snap in enumerate(snapshots):
        _phase(f"publicación {i + 1} de {len(snapshots)}")
        previous = [
            Previous(s, t.report.document)
            for s, t in zip(snapshots, traces, strict=False)
        ]
        traces.append(
            analyse_traced(snap, previous=previous, _earlier=tuple(traces), **FP)
        )
    _phase("atacante conjunto")
    return traces[-1], chain(list(zip(snapshots, traces, strict=True)))


def third_refused(name: str, snapshots: Sequence[Snapshot]) -> None:
    """024-E.10.6 (ADR-0026 D11-10): in R0/S0 a campaign has at most two publications, since
    the joint audit of a third lacks ``wd(a,b) + wd(b,c) >= wd(a,c)`` (finding B-1). The first
    two are audited as any pair; the third must be refused without output, and refusing it
    must leave the earlier documents as they were."""
    first = snapshots[: engine.MAX_PUBLICATIONS]
    traces: list[Trace] = []
    for snap in first:
        prior = [Previous(s, t.report.document) for s, t in zip(first, traces, strict=False)]
        traces.append(analyse_traced(snap, previous=prior, _earlier=tuple(traces), **FP))
    attacker = chain(list(zip(first, traces, strict=True)))
    print(f"{name}, primeras dos: sin fugas; {check(attacker, traces[-1])}")
    before = [t.report.document for t in traces]
    previous = [Previous(s, t.report.document) for s, t in zip(first, traces, strict=True)]
    for earlier in (None, tuple(traces)):
        try:
            analyse_traced(snapshots[-1], previous=previous, _earlier=earlier, **FP)
        except AnalysisError as error:
            if str(error) != engine.TOO_MANY_PUBLICATIONS:
                raise Leak(f"{name}: tercera publicación rechazada por otra causa") from None
        else:
            raise Leak(f"{name}: se produjo una tercera publicación")
    if [t.report.document for t in traces] != before:
        raise Leak(f"{name}: el rechazo alteró las publicaciones previas")
    print(f"{name}, tercera: rechazada sin salida (como máximo dos publicaciones)")


@contextmanager
def patched(target: object, name: str, value: object) -> Iterator[None]:
    original = getattr(target, name)
    setattr(target, name, value)
    engine._universe_rows.cache_clear()
    try:
        yield
    finally:
        setattr(target, name, original)
        engine._universe_rows.cache_clear()


def small_universe(base: Snapshot) -> None:
    """A universe of 300 records misses valid combinations, so coincidences look like
    identities: they may only add suppression. The engine either refuses or publishes a
    document that leaks nothing against the complete identities."""
    original: Callable[..., Any] = vars(engine)["synthetic_universe"]

    def tiny(items: object, catalog: object, versions: object) -> object:
        return original(items, catalog, versions, size=300)

    with patched(engine, "synthetic_universe", tiny):
        try:
            trace = traced(base)
        except AnalysisError as error:
            print(f"universo de 300 registros: el motor no publica nada ({error})")
            return
    summary = check(single(trace, base), trace)  # complete identities restored
    print(f"universo de 300 registros: publicado sin fugas; {summary}")


def mutations(base: Snapshot) -> None:
    """Engine faults the checker must catch."""

    def data_zero_rule(
        prover: object, definitions: Mapping[str, object], cells: Mapping[str, int]
    ) -> Callable[[str], bool]:
        return lambda key: (
            key in definitions and cells.get(key) == 0
        )  # any zero of the data

    def no_identities(self: object, universe: object) -> None:
        del self, universe

    def fake_intervals(
        ledger: Any,
        hidden: Iterable[str],
        targets: Iterable[str],
        budget: object = None,
        **options: object,  # MNE-11: hints, skip, search
    ) -> dict[str, Any]:
        del options
        k = ledger.k
        return {t: engine_disclosure.Interval(0, k, {}, {}) for t in targets}

    cases: list[tuple[str, object, str, object]] = [
        ("ceros de los datos como estructurales", engine, "zero_proof", data_zero_rule),
        (
            "sin identidades completas",
            engine_disclosure.Ledger,
            "register_identities",
            no_identities,
        ),
        ("certificados INT-1 falsos", engine_disclosure, "intervals", fake_intervals),
    ]
    for name, target, attribute, value in cases:
        with patched(target, attribute, value):
            try:
                trace = traced(base)
            except AnalysisError as error:
                raise Leak(
                    f"mutación «{name}»: el motor no publicó ({error})"
                ) from None
        _detected(name, partial(_check_single, trace, base))


def _check_single(trace: Trace, snapshot: Snapshot) -> dict[str, int]:
    return check(single(trace, snapshot), trace)


def _detected(name: str, verify: Callable[[], object]) -> None:
    try:
        verify()
    except Leak as error:
        print(f"mutación «{name}»: detectada ({str(error)[:120]})")
    else:
        raise Leak(f"mutación «{name}»: no detectada")


def withdrawal_mutation(snapshots: Sequence[Snapshot]) -> None:
    """MNE-11: the engine stops protecting withdrawn groups; the checker must see the leak."""
    original: Callable[..., None] = vars(engine)["_group"]

    def careless(
        ledger: Any, cell: str, value: int, key: str, constant: bool, **kw: Any
    ) -> None:
        if cell.startswith("wd"):
            ledger.hidden |= {cell}
            return
        original(ledger, cell, value, key, constant, **kw)

    with patched(engine, "_group", careless):
        try:
            trace, attacker = run_chain(snapshots)
        except AnalysisError as error:
            raise Leak(
                f"mutación «retirados sin proteger»: el motor no publicó ({error})"
            ) from None
    _detected("retirados sin proteger", lambda: check(attacker, trace))


def main() -> None:
    base = reference_snapshot(reference_records())
    for name, snap in variants(base).items():
        trace = traced(snap)
        print(f"{name}: sin fugas; {check(single(trace, snap), trace)}")
    trace, attacker = successive(base)
    print(f"publicaciones sucesivas (300 y 433): sin fugas; {check(attacker, trace)}")
    scenarios = withdrawal_scenarios(base)
    for name, snapshots in scenarios.items():
        if len(snapshots) > engine.MAX_PUBLICATIONS:
            third_refused(name, snapshots)
            continue
        try:
            trace, attacker = run_chain(snapshots)
        except AnalysisError as error:  # failing closed publishes nothing: no leak
            print(f"{name}: el motor no publica nada ({error})")
            continue
        print(f"{name}: sin fugas; {check(attacker, trace)}")
    small_universe(base)
    mutations(base)
    withdrawal_mutation(scenarios["solo retiros (300 y 296)"])
    print("Verificador independiente de divulgación: conforme.")


if __name__ == "__main__":
    try:
        main()
    except Leak as error:
        print(f"FUGA: {error}")
        sys.exit(1)
