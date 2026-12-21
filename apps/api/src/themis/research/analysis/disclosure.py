"""Disclosure control for aggregated outputs (RF-38, RNF-17, protocol §15.2, ADR-0024, ADR-0025).

Every number that an output shows, or that can be derived exactly from what it shows, is a
*cell* with a count. Exact linear relations between cells are known to the attacker:
- *explicit* relations (``total = sum of parts``): table margins, rows and columns, the same
  quantity in several tables, nested geographies, counters and the difference between a main
  analysis and a sensitivity analysis on a subset;
- *identities* (``identities.py``, MNE-10): a complete basis of the integer relations between
  record counts that hold on every row of the data and of a synthetic universe of valid
  records. They include every identity by definition (sums by skips, configurations,
  equivalent geographies) and, at most, coincidences of the sample, which only add
  suppression.

The attacker also knows, without the publication:
- *constants*: structural zeros, record counts that no valid record can satisfy, proven by
  exhaustive enumeration of the instrument's rules (``structural.py``). They are published as
  0 and are never suppressed nor companions (024-E.6 O-E6-1, F-01);
- *known* cells: values of previous publications of the same campaign (``report.py``).

Rules (k = 10, D-23):
1. Primary suppression: every cell with ``n < k`` (also 0 on a positive base), except the
   constants.
2. Complementary suppression (author's decision 024-E.3, "smallest companion cell"): while a
   relation has exactly one hidden member, suppress its smallest eligible member (ties: fewer
   relations, then key). The protected cells (``N_val``, RB-17) are chosen last. Iterate to a
   fixed point.
3. All-or-nothing groups (T-12, T-13, SA-01, SA-02): if any member is suppressed, the whole
   group is omitted, then step 2 runs again.
4. Exact audit: no hidden cell may be determined by a linear combination of the relations
   (reduced row echelon form over fractions). Each determined cell gets one more
   complementary suppression from its witness, and steps 2 to 4 repeat. Two passes: (a) all
   relations; (b) explicit relations only. A cell fixed by the relations, the constants and
   the known cells alone (no eligible cell to suppress) fails closed (``LedgerError``):
   nothing is published.
5. Interval audit INT-1 (MNE-10): for every sensitive cell (primary, and the sensitive cells
   of the joint audit), two integer, non-negative solutions of every relation with the same
   published values must exist in which the cell differs by at least ``k``. They are built
   along directions of the null space (``intervals``); they bound from inside the interval the
   attacker can deduce. If they do not exist, the smallest eligible neighbour is suppressed
   and steps 2 to 5 repeat; if there is none, the analysis fails closed. Consequence: an
   attacker can never rule out that a suppressed small cell is at least ``k``, so a group in
   which all but fewer than ``k`` share a value (attribute disclosure, ATR-1) is never
   revealed as such.

Not covered, and declared as residual risk (protocol §15.2 rule 7): bounds that need more than
linear relations, non-negativity and integrality of the cells (for example, the existence of
a set of records with the published margins), relations that are not registered and
publications of other campaigns. ``scripts/research/check_disclosure.py`` audits the published
document independently.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Iterable, Iterator, Mapping
from dataclasses import dataclass, field
from fractions import Fraction
from math import lcm
from typing import Any

from .identities import identity_basis

K_THRESHOLD = 10
MAX_ROUNDS = 400  # safety bound of the suppression loop (fails closed beyond it)


class LedgerError(ValueError):
    """An inconsistent ledger, or a cell no suppression can protect: nothing is published."""


class ProtectedSuppressed(LedgerError):
    """A protected cell (N_val, RB-17) had to be suppressed: nothing is published. Suppression
    only grows, so the audit stops as soon as it happens."""


Relation = Mapping[str, int]
Candidate = tuple[Mapping[str, int], ...]  # a candidate solution: the sum of its parts
Proposal = tuple[list[Candidate], frozenset[str]]  # candidates, targets proven narrow


@dataclass
class Ledger:
    k: int = K_THRESHOLD
    cells: dict[str, int] = field(default_factory=dict)
    # Explicit relations ``total = sum(parts)``.
    constraints: list[tuple[str, tuple[str, ...]]] = field(default_factory=list)
    # Complete identities between record counts (``identities.py``), ``sum(c * cell) = 0``.
    identities: list[Relation] = field(default_factory=list)
    groups: dict[str, set[str]] = field(default_factory=dict)
    # Rows (by position in the ordered snapshot) that a record count counts; counters of
    # admission have none.
    members: dict[str, frozenset[int]] = field(default_factory=dict)
    # Definition of each record count (``structural.Where``, built by ``tables.py``).
    definitions: dict[str, tuple[Any, ...]] = field(default_factory=dict)
    # Whether a cell is a zero by definition proven from the instrument's rules.
    zero_proof: Callable[[str], bool] | None = None
    # Structural zeros: published as 0, never suppressed (``report.build_tables``).
    constants: frozenset[str] = frozenset()
    # Cells whose value the attacker already knows (previous publications): never suppressed.
    known: frozenset[str] = frozenset()
    # Cells never published (previous suppressions, differences between publications).
    hidden: frozenset[str] = frozenset()
    # Hidden cells that must stay undetermined, and those that also need INT-1.
    guarded: frozenset[str] = frozenset()
    sensitive: frozenset[str] = frozenset()
    # Cells chosen last as companions (N_val, RB-17).
    protected: frozenset[str] = frozenset()
    # Candidate INT-1 solutions proposed by the analysis (MNE-11): each one is the sum of its
    # parts, a change of the cells from the data. Never trusted: ``suppress`` uses a candidate
    # only if every part satisfies every relation exactly, the sum is integer and non-negative
    # and, in each round, it moves only hidden cells (``_valid_hints``).
    hints: list[Candidate] = field(default_factory=list)
    # Candidates that depend on the cells hidden so far (``hidden, targets, budget``), with the
    # same checks as ``hints``, and the targets it proves narrower than k on a subset of the
    # relations (the projection of the solutions on fewer relations can only be larger).
    proposer: Callable[[frozenset[str], frozenset[str], _Budget], Proposal] | None = None
    _seen: set[tuple[str, tuple[str, ...]]] = field(default_factory=set, repr=False)

    @property
    def explicit(self) -> int:
        return len(self.constraints)

    def cell(self, key: str, n: int, members: frozenset[int] | None = None) -> str:
        if n < 0:
            raise LedgerError(f"recuento negativo en {key}")
        previous = self.cells.setdefault(key, n)
        if previous != n:
            raise LedgerError(f"celda {key} registrada con {previous} y {n}")
        if members is not None:
            if len(members) != n:
                raise LedgerError(f"celda {key}: el recuento no coincide con sus filas")
            if self.members.setdefault(key, members) != members:
                raise LedgerError(f"celda {key} registrada con dos conjuntos de filas")
        return key

    def register_identities(self, universe: Mapping[str, frozenset[int]]) -> None:
        """Register a complete basis of the identities between record counts that hold on
        these rows and on ``universe`` (rows of each count over a synthetic universe of valid
        records, ``universe.py``). Every identity by definition holds on both, so it is in
        the span; a coincidence of the sample only adds suppression (``identities.py``)."""
        for relation in identity_basis(self.members, universe):
            self.relate(relation)

    def relate(self, relation: Relation) -> None:
        """Record ``sum(c * cell) = 0`` and check it against the registered counts."""
        if any(key not in self.cells for key in relation):
            raise LedgerError("identidad con celdas no registradas")
        if sum(c * self.cells[key] for key, c in relation.items()):
            raise LedgerError("identidad incoherente con los recuentos")
        if relation:
            self.identities.append(dict(relation))

    def constrain(self, total: str, parts: Iterable[str]) -> None:
        """Record ``total = sum(parts)`` and check it against the registered counts."""
        members = tuple(parts)
        if total not in self.cells or any(p not in self.cells for p in members):
            raise LedgerError(f"restricción con celdas no registradas: {total}")
        if self.cells[total] != sum(self.cells[p] for p in members):
            raise LedgerError(f"restricción incoherente: {total}")
        relation = (total, members)
        if members and (total,) != members and relation not in self._seen:
            self._seen.add(relation)
            self.constraints.append(relation)

    def all_or_nothing(self, group: str, keys: Iterable[str]) -> None:
        self.groups.setdefault(group, set()).update(keys)

    def relation_count(self, explicit_only: bool = False) -> int:
        return self.explicit if explicit_only else self.explicit + len(self.identities)


@dataclass(frozen=True)
class Suppression:
    primary: frozenset[str]
    suppressed: frozenset[str]
    omitted_groups: frozenset[str]
    constants: frozenset[str] = frozenset()
    # INT-1 certificate of each sensitive cell (``Interval``).
    intervals: Mapping[str, Interval] = field(default_factory=dict)
    # Additional suppressions made by INT-1.
    by_intervals: frozenset[str] = frozenset()
    # Work spent by the audit (``MAX_AUDIT_WORK``).
    work: int = 0
    # MNE-11: the verified candidates that move only cells hidden in the result, offered to
    # the next publication's joint audit (``report._candidates``). Empty without withdrawals.
    certified: tuple[Mapping[str, int], ...] = ()

    def hidden(self, key: str) -> bool:
        return key in self.suppressed


Vector = dict[str, Fraction]
Witness = dict[int, Fraction]


def _signed(ledger: Ledger, index: int) -> Vector:
    """Relation ``index`` as ``sum(c * cell) = 0`` over every cell."""
    if index >= ledger.explicit:
        relation = ledger.identities[index - ledger.explicit]
        return {key: Fraction(c) for key, c in relation.items() if c}
    total, parts = ledger.constraints[index]
    row: Vector = {total: Fraction(1)}
    for part in parts:
        row[part] = row.get(part, Fraction(0)) - 1
    return {key: value for key, value in row.items() if value}


def _subtract(
    target: dict[Any, Fraction], source: Mapping[Any, Fraction], factor: Fraction
) -> None:
    for key, value in source.items():
        updated = target.get(key, Fraction(0)) - factor * value
        if updated:
            target[key] = updated
        else:
            target.pop(key, None)


def _echelon(
    ledger: Ledger,
    hidden: set[str],
    explicit_only: bool,
    track: bool,
    largest: bool = False,
) -> dict[str, tuple[Vector, Witness]]:
    """Reduced row echelon form of the relations restricted to the hidden cells (published,
    constant and known cells only shift the right-hand side). With ``track``, each pivot row
    carries the coefficients of the original relations it comes from (its witness). The pivot
    of a row is its smallest key or, with ``largest``, its largest count (then key): the
    small cells stay free, so their directions of change move cells with room to move.
    Whether a cell is determined does not depend on this choice."""
    cells = ledger.cells
    pivots: dict[str, tuple[Vector, Witness]] = {}
    where: dict[str, set[str]] = {}  # column -> pivots whose row contains it
    for index in range(ledger.relation_count(explicit_only)):
        row = {k: v for k, v in _signed(ledger, index).items() if k in hidden}
        origin: Witness = {index: Fraction(1)} if track else {}
        for col in [c for c in row if c in pivots]:
            factor = row.get(col)
            if factor:
                _subtract(row, pivots[col][0], factor)
                if track:
                    _subtract(origin, pivots[col][1], factor)
        if not row:
            continue
        pivot = max(row, key=lambda c: (cells[c], c)) if largest else min(row)
        scale = row[pivot]
        row = {c: v / scale for c, v in row.items()}
        origin = {i: v / scale for i, v in origin.items()}
        for owner in sorted(where.get(pivot, ())):
            target, target_origin = pivots[owner]
            factor = target[pivot]
            before = set(target)
            _subtract(target, row, factor)
            if track:
                _subtract(target_origin, origin, factor)
            for col in before - set(target):
                where[col].discard(owner)
            for col in set(target) - before:
                where.setdefault(col, set()).add(owner)
        pivots[pivot] = (row, origin)
        for col in row:
            if col != pivot:
                where.setdefault(col, set()).add(pivot)
    return pivots


def witnesses(
    ledger: Ledger, suppressed: Iterable[str], explicit_only: bool = False
) -> dict[str, Witness]:
    """Hidden cells fixed by a linear combination of the relations, with that combination.

    Published values only shift the right-hand side, so a hidden cell ``x`` is determined iff
    the unit vector of ``x`` lies in the row space of the relations restricted to the hidden
    cells: in reduced row echelon form, a pivot row with a single entry.
    """
    pivots = _echelon(ledger, set(suppressed), explicit_only, True)
    return {p: origin for p, (row, origin) in pivots.items() if len(row) == 1}


def determined(
    ledger: Ledger, suppressed: Iterable[str], explicit_only: bool = False
) -> frozenset[str]:
    return frozenset(witnesses(ledger, suppressed, explicit_only))


def _combination(ledger: Ledger, witness: Witness) -> Vector:
    combined: Vector = {}
    for index, coefficient in witness.items():
        _subtract(combined, _signed(ledger, index), -coefficient)
    return combined


def directions(ledger: Ledger, hidden: Iterable[str]) -> list[dict[str, int]]:
    """Integer basis of the changes of the hidden cells that keep every relation and every
    published value: one direction per free column of the echelon form."""
    pivots = _echelon(ledger, set(hidden), False, False, largest=True)
    by_free: dict[str, dict[str, Fraction]] = {}
    for pivot, (row, _) in pivots.items():
        for col, value in row.items():
            if col != pivot:
                by_free.setdefault(col, {col: Fraction(1)})[pivot] = -value
    for col in set(hidden) - set(pivots) - set(by_free):
        by_free[col] = {col: Fraction(1)}  # in no relation: free on its own
    out: list[dict[str, int]] = []
    for free in sorted(by_free):
        vector = by_free[free]
        scale = lcm(*(v.denominator for v in vector.values()))
        out.append({k: int(v * scale) for k, v in sorted(vector.items())})
    return out


def _step(point: Mapping[str, int], direction: Mapping[str, int], sign: int) -> int | None:
    """Largest integer ``t >= 0`` with ``point + sign * t * direction >= 0`` (None: unbounded)."""
    best: int | None = None
    for key, d in direction.items():
        d *= sign
        if d < 0:
            bound = point[key] // -d
            best = bound if best is None else min(best, bound)
    return best


MAX_MOVES = 200  # moves per search; beyond it the search stops where it is (conservative)


Point = dict[str, int]  # change of each hidden cell from the data (non-zero entries only)


def _integer_relations(ledger: Ledger) -> list[dict[str, int]]:
    """Every relation as ``sum(c * cell) = 0`` with integer coefficients."""
    out: list[dict[str, int]] = []
    for total, parts in ledger.constraints:
        row = {total: 1}
        for part in parts:
            row[part] = row.get(part, 0) - 1
        out.append({key: c for key, c in row.items() if c})
    out.extend({key: c for key, c in relation.items() if c} for relation in ledger.identities)
    return out


class _Hint(Mapping[str, int]):
    """A candidate solution: the sum of verified parts (changes from the data), evaluated
    lazily so that many candidates can share a large part without copying it."""

    def __init__(self, parts: tuple[Mapping[str, int], ...]) -> None:
        self.parts = parts
        keys: set[str] = set()
        for part in parts:
            keys.update(part)
        self.keys_set = frozenset(key for key in keys if self._value(key))

    def _value(self, key: str) -> int:
        return sum(part.get(key, 0) for part in self.parts)

    def __getitem__(self, key: str) -> int:
        if key not in self.keys_set:
            raise KeyError(key)
        return self._value(key)

    def __iter__(self) -> Iterator[str]:
        return iter(sorted(self.keys_set))

    def __len__(self) -> int:
        return len(self.keys_set)


class _Checker:
    """Exact check of candidate solutions (``Ledger.hints`` and ``Ledger.proposer``): each part
    must satisfy every relation it touches (a sum of solutions is a solution) with integer
    changes of registered cells, and the sum must keep every cell non-negative. Whether a
    candidate moves only hidden cells is checked in each round (``intervals``)."""

    def __init__(self, ledger: Ledger) -> None:
        self.ledger = ledger
        self.index: dict[str, list[dict[str, int]]] = {}
        for relation in _integer_relations(ledger):
            for key in relation:
                self.index.setdefault(key, []).append(relation)
        self.checked: dict[int, bool] = {}
        self.parts: list[Mapping[str, int]] = []  # keeps the checked parts (and their ids)

    def _holds(self, part: Mapping[str, int]) -> bool:
        cells = self.ledger.cells
        if any(type(v) is not int or key not in cells for key, v in part.items()):
            return False
        touched = {id(r): r for key in part for r in self.index.get(key, ())}
        return all(
            not sum(c * part.get(key, 0) for key, c in relation.items())
            for relation in touched.values()
        )

    def _verified(self, part: Mapping[str, int]) -> bool:
        if id(part) not in self.checked:
            self.parts.append(part)
            self.checked[id(part)] = self._holds(part)
        return self.checked[id(part)]

    def valid(
        self, candidates: Iterable[tuple[Mapping[str, int], ...]], budget: _Budget
    ) -> list[_Hint]:
        cells = self.ledger.cells
        out: list[_Hint] = []
        for parts in candidates:
            budget.spend()
            if not all(self._verified(p) for p in parts):
                continue
            hint = _Hint(parts)
            if hint.keys_set and all(cells[key] + hint[key] >= 0 for key in hint.keys_set):
                out.append(hint)
        return out


class Certifier:
    """INT-1 certificates on a joint ledger from candidate solutions only, each checked
    exactly (``_Checker``), without a search (MNE-11): the ledger of a previous publication
    audited jointly, used by the next one (``report._own_proposer``)."""

    def __init__(self, ledger: Ledger) -> None:
        self.ledger = ledger
        self.checker = _Checker(ledger)

    def __call__(
        self,
        hidden: Iterable[str],
        targets: Iterable[str],
        candidates: Iterable[Candidate],
        budget: _Budget,
    ) -> dict[str, Interval]:
        hints = self.checker.valid(candidates, budget)
        return intervals(self.ledger, hidden, targets, budget, hints=hints, search=False)


def _delta(view: Mapping[str, int], cells: Mapping[str, int]) -> Point:
    return {key: view[key] - cells[key] for key in sorted(view) if view[key] != cells[key]}


def _extreme(
    cells: Mapping[str, int],
    target: str,
    by_cell: Mapping[str, list[dict[str, int]]],
    sign: int,
    enough: int,
    budget: _Budget,
) -> tuple[int, Point]:
    """Integer search from the data: move along the directions that change ``target`` in the
    direction ``sign`` while every cell stays non-negative. When a direction is blocked by a
    cell at its bound, a *helper* direction that does not change ``target`` may raise that
    cell first. Stops once ``target`` has moved by ``enough``. Returns the value reached and
    the point (its change from the data). Every point visited is an integer, non-negative
    solution of every relation with the same published values."""

    class _View(dict[str, int]):
        def __missing__(self, key: str) -> int:
            return cells[key]

    view = _View()
    start = cells[target]
    moves = by_cell.get(target, [])

    def apply(direction: Mapping[str, int], orientation: int, t: int) -> None:
        for key, value in direction.items():
            view[key] = view[key] + orientation * t * value

    for _ in range(MAX_MOVES):
        budget.spend()
        moved = False
        for direction in moves:
            orientation = sign if direction[target] > 0 else -sign
            t = _step(view, direction, orientation)
            if t is None:  # unbounded: go just far enough
                t = -(-(enough - abs(view[target] - start)) // abs(direction[target]))
            if t > 0:
                apply(direction, orientation, t)
                if abs(view[target] - start) >= enough:
                    return view[target], _delta(view, cells)
                moved = True
                continue
            blockers = sorted(
                key
                for key, value in direction.items()
                if value * orientation < 0 and view[key] < -value * orientation
            )
            for blocker in blockers:
                for helper in by_cell.get(blocker, []):
                    if target in helper:
                        continue
                    lift = 1 if helper[blocker] > 0 else -1
                    step = _step(view, helper, lift)
                    if step is None:
                        step = -direction[blocker] * orientation
                    if step > 0:
                        apply(helper, lift, step)
                        moved = True
                        break
                if moved:
                    break
        if not moved:
            break
    return view[target], _delta(view, cells)


MAX_PIVOTS = 5000  # per linear program; beyond it the program stops where it is
# Work of one audit (``suppress``): simplex pivots plus rounds of the integer search. Beyond it
# the audit fails closed: a deterministic bound (counted in steps, never in seconds), which can
# only prevent a publication, never weaken a control.
MAX_AUDIT_WORK = 60000


@dataclass
class _Budget:
    left: int
    spent: int = 0

    def spend(self) -> None:
        self.spent += 1
        if self.spent > self.left:
            raise LedgerError("auditoría de intervalos fuera del presupuesto de trabajo")


Number = int | Fraction  # exact; integers stay ``int``, which is much faster than ``Fraction``


def _norm(value: Number) -> Number:
    if type(value) is int or value.denominator != 1:
        return value
    return int(value)


def _abs(value: Number) -> Number:
    return -value if value < 0 else value


def _div(a: Number, b: Number) -> Number:
    if type(a) is int and type(b) is int:
        return a // b if a % b == 0 else Fraction(a, b)
    return _norm(Fraction(a) / b)


@dataclass
class _Tableau:
    """Simplex dictionary ``x[p] = beta - sum(matrix[p][f] * x[f])`` of the relations among
    the hidden cells. Every pivot rewrites it into an equivalent system, so one tableau serves
    every linear program of an ``intervals`` call, each starting again from the data."""

    matrix: dict[str, dict[str, Number]]
    column: dict[str, set[str]]

    @classmethod
    def of(cls, rows: Mapping[str, Mapping[str, Fraction]]) -> _Tableau:
        matrix = {p: {f: _norm(v) for f, v in row.items() if f != p} for p, row in rows.items()}
        column: dict[str, set[str]] = {}
        for p, row in matrix.items():
            for f in row:
                column.setdefault(f, set()).add(p)
        return cls(matrix, column)


def _simplex(
    tableau: _Tableau,
    cells: Mapping[str, int],
    target: str,
    sign: int,
    enough: int,
    budget: _Budget,
) -> tuple[dict[str, Number], bool]:
    """Exact linear program ``max sign * x[target]`` over the non-negative solutions of the
    relations restricted to the hidden cells, from the data (a feasible point).

    Non-basic variables of the tableau may sit anywhere above 0 (reduced-gradient form) and
    enter or leave as in the bounded simplex. Bland's rule (smallest key) prevents cycling.
    Stops early once the target has moved by ``enough`` (also along an unbounded ray). Returns
    the point reached (the cells that changed, with their new value): a non-negative solution
    of every relation with the same published values, not necessarily integer (``intervals``
    checks it); and whether it is the optimum. It is when no non-basic variable can improve
    the objective (every reduced gain is at most 0, and 0 where the variable is above 0): the
    optimality conditions of the linear program, so no solution, integer or not, goes
    further."""
    matrix, column = tableau.matrix, tableau.column
    value: dict[str, Number] = {}

    def val(key: str) -> Number:
        found = value.get(key)
        return cells[key] if found is None else found

    start = val(target)
    for _ in range(MAX_PIVOTS):
        objective: dict[str, Number]
        if target in matrix:
            objective = {f: -sign * v for f, v in matrix[target].items()}
        else:
            objective = {target: sign}
        entering = None
        for key in sorted(objective):
            gain = objective[key]
            if gain > 0 or (gain < 0 and val(key) > 0):
                entering = key
                break
        if entering is None:
            return value, True
        move = 1 if objective[entering] > 0 else -1
        limit: Number | None = val(entering) if move < 0 else None
        leaving = entering
        for basic in sorted(column.get(entering, ())):
            rate = -matrix[basic][entering] * move
            if rate < 0:
                bound = _div(val(basic), -rate)
                if limit is None or bound < limit:
                    limit, leaving = bound, basic
        if limit is None:  # unbounded ray: go just far enough
            speed = _abs(objective[entering])
            limit = _div(enough - _abs(val(target) - start), speed)
            leaving = entering
        value[entering] = _norm(val(entering) + move * limit)
        for basic in column.get(entering, ()):
            value[basic] = _norm(val(basic) - matrix[basic][entering] * move * limit)
        budget.spend()
        if leaving != entering:
            _pivot(matrix, column, entering, leaving)
        if _abs(val(target) - start) >= enough:
            return value, False
    return value, False


def _pivot(
    matrix: dict[str, dict[str, Number]],
    column: dict[str, set[str]],
    entering: str,
    leaving: str,
) -> None:
    """Exchange a non-basic variable for a basic one in the dictionary."""
    row = matrix.pop(leaving)
    for f in row:
        column[f].discard(leaving)
    a = row.pop(entering)
    new = {f: _div(v, a) for f, v in row.items()}
    new[leaving] = _div(1, a)
    for other in sorted(column.get(entering, set()) - {leaving}):
        target = matrix[other]
        m = target.pop(entering)
        for f, v in new.items():
            updated = target.get(f, 0) - m * v
            if updated:
                if f not in target:
                    column.setdefault(f, set()).add(other)
                target[f] = updated if type(updated) is int else _norm(updated)
            elif f in target:
                del target[f]
                column[f].discard(other)
    column.pop(entering, None)
    matrix[entering] = new
    for f in new:
        column.setdefault(f, set()).add(entering)


def _integral(point: Mapping[str, Number], cells: Mapping[str, int]) -> Point | None:
    """The point as an integer change from the data, or None if it is not integer."""
    if any(v.denominator != 1 for v in point.values()):
        return None
    return {key: int(v) - cells[key] for key, v in sorted(point.items()) if int(v) != cells[key]}


@dataclass(frozen=True)
class Interval:
    """INT-1 certificate of a cell: two integer, non-negative solutions of every relation with
    the same published values (their changes from the data), where the cell takes ``low`` and
    ``high``. ``high - low`` bounds from inside the interval the attacker can deduce."""

    low: int
    high: int
    low_point: Mapping[str, int]
    high_point: Mapping[str, int]
    # The linear program reached its optimum in both directions and the width is below k:
    # no solution of these relations, integer or not, certifies the cell (MNE-11).
    bounded: bool = False
    # The largest value of the cell over the non-negative solutions (the floor of the optimum
    # of the linear program), when the maximisation reached its optimum (MNE-11).
    ceiling: int | None = None

    def wide(self, k: int) -> bool:
        return self.high - self.low >= k


def intervals(
    ledger: Ledger,
    hidden: Iterable[str],
    targets: Iterable[str],
    budget: _Budget | None = None,
    hints: Iterable[_Hint] = (),
    skip: frozenset[str] = frozenset(),
    search: bool = True,
) -> dict[str, Interval]:
    """INT-1 certificate of each target (``Interval``). First the verified candidates
    (``hints``) that move only hidden cells; then an integer search along the directions
    (``_extreme``); if it does not reach a width of ``k``, the exact linear program
    (``_simplex``), whose point counts only if it is integer (an attacker may use integrality).
    Each stops once the width reaches ``k``, which is all INT-1 asks. The directions and the
    tableau are built only if a target is still narrow. The targets in ``skip`` are proven
    narrower than ``k`` by an exact bound on a subset of these relations (``Ledger.proposer``):
    no search can certify them, so none is made; they stay narrow and ``suppress`` widens
    them as any other. Without ``search``, only the candidates certify (the joint audit with
    withdrawals, ``suppress``)."""
    wanted = sorted(set(targets))
    wanted_set = frozenset(wanted)
    hidden_set = set(hidden)
    cells = ledger.cells
    k = ledger.k
    budget = _Budget(MAX_AUDIT_WORK) if budget is None else budget
    by_cell: dict[str, list[dict[str, int]]] | None = None
    tableau: _Tableau | None = None
    out: dict[str, Interval] = {}
    # Every point found is a solution for every cell it moves (same hidden cells, same
    # published values), and the data are a solution too: the largest and smallest change of
    # each cell over the points found so far certify it without a new search.
    up: dict[str, tuple[int, Mapping[str, int]]] = {}
    down: dict[str, tuple[int, Mapping[str, int]]] = {}
    empty: Point = {}

    def record(point: Mapping[str, int], keys: Iterable[str] | None = None) -> None:
        for key in point if keys is None else keys:
            d = point[key]
            if d > up.get(key, (0, empty))[0]:
                up[key] = (d, point)
            elif d < down.get(key, (0, empty))[0]:
                down[key] = (d, point)

    hidden_frozen = frozenset(hidden_set)
    for hint in hints:
        if hint.keys_set <= hidden_frozen:
            record(hint, sorted(hint.keys_set & wanted_set))

    for target in wanted:
        start = cells[target]
        (rise, high_point), (fall, low_point) = (
            up.get(target, (0, empty)),
            down.get(target, (0, empty)),
        )
        high, low = start + rise, start + fall
        if target in skip or not search:  # no search (``skip``, ``search``)
            out[target] = Interval(low, high, low_point, high_point, target in skip)
            continue
        if high - low < k and by_cell is None:
            by_cell = {}
            for direction in directions(ledger, hidden_set):
                for key in direction:
                    by_cell.setdefault(key, []).append(direction)
        if high - low < k:
            assert by_cell is not None
            high, high_point = max(
                (high, high_point),
                _extreme(cells, target, by_cell, 1, k, budget),
                key=lambda p: p[0],
            )
            record(high_point)
        if high - low < k:
            assert by_cell is not None
            found = _extreme(cells, target, by_cell, -1, k - (high - low), budget)
            record(found[1])
            if found[0] < low:
                low, low_point = found
        bounded = False
        ceiling: int | None = None
        if high - low < k:
            if tableau is None:
                echelon = _echelon(ledger, hidden_set, False, False, largest=True)
                tableau = _Tableau.of({p: row for p, (row, _) in echelon.items()})
            optimum: dict[int, Number] = {}
            for sign in (1, -1):
                raw, optimal = _simplex(tableau, cells, target, sign, k, budget)
                if optimal:
                    found_value = raw.get(target)
                    optimum[sign] = cells[target] if found_value is None else found_value
                point = _integral(raw, cells)
                if point is None:
                    continue
                record(point)
                reached = start + point.get(target, 0)
                if sign > 0 and reached > high:
                    high, high_point = reached, point
                elif sign < 0 and reached < low:
                    low, low_point = reached, point
            bounded = len(optimum) == 2 and optimum[1] - optimum[-1] < k
            if 1 in optimum:
                ceiling = math.floor(optimum[1])
        out[target] = Interval(low, high, low_point, high_point, bounded, ceiling)
    return out


def suppress(ledger: Ledger) -> Suppression:
    cells: Mapping[str, int] = ledger.cells
    fixed = ledger.constants | ledger.known
    eligible = frozenset(cells) - fixed - ledger.hidden
    primary = frozenset(key for key in eligible if cells[key] < ledger.k)
    suppressed = set(primary)
    omitted: set[str] = set()
    relations = [
        tuple(k for k in _signed(ledger, i) if k not in fixed)
        for i in range(ledger.relation_count())
    ]
    rank = _ranking(ledger, relations, _protected(ledger.protected, relations))
    neighbours: dict[str, set[str]] = {}
    for members in relations:
        for member in members:
            neighbours.setdefault(member, set()).update(members)
    sensitive_now = set(ledger.sensitive)
    by_intervals: set[str] = set()
    # INT-1 certificates stay valid as suppression grows: published values only disappear,
    # so every solution found remains a solution (the attacker's interval only widens).
    result: dict[str, Interval] = {}
    budget = _Budget(MAX_AUDIT_WORK)
    checker = _Checker(ledger) if ledger.hints or ledger.proposer else None
    hints = checker.valid(ledger.hints, budget) if checker else []
    for _ in range(MAX_ROUNDS):
        _fixpoint(ledger, relations, suppressed, omitted, rank, eligible)
        if ledger.protected & suppressed:
            raise ProtectedSuppressed(
                f"celda protegida suprimida: {sorted(ledger.protected & suppressed)}"
            )
        hidden = suppressed | ledger.hidden
        guarded = suppressed | ledger.guarded
        added: set[str] = set()
        for explicit_only in (False, True):
            found = witnesses(ledger, hidden, explicit_only)
            for cell, witness in sorted(found.items()):
                if cell not in guarded:
                    continue  # a difference between publications that is not sensitive
                combined = _combination(ledger, witness)
                if added & set(combined):
                    continue  # already broken by an addition of this round
                candidates = sorted(rank[k] for k in combined if k in eligible - suppressed)
                if not candidates:
                    raise LedgerError(
                        f"celda {cell} fijada por las relaciones y los valores conocidos"
                    )
                added.add(candidates[0][-1])
        if added:
            suppressed |= added
            continue
        pending = {
            t for t in primary | sensitive_now if not (t in result and result[t].wide(ledger.k))
        }
        if pending:
            if checker is not None:
                proposed, narrow = (
                    ledger.proposer(frozenset(hidden), frozenset(pending), budget)
                    if ledger.proposer
                    else ([], frozenset())
                )
                hints += checker.valid(proposed, budget)
                # MNE-11: the searches run on the smaller ledgers behind the candidates
                # (``Ledger.proposer``); on the joint ledger, whose linear programs cost
                # minutes each, a cell no verified candidate certifies is widened by
                # suppression (never published less protected).
                result.update(
                    intervals(
                        ledger, hidden, pending, budget, hints=hints, skip=narrow, search=False
                    )
                )
            else:  # MNE-10 call, unchanged (and the signature mutations replace)
                result.update(intervals(ledger, hidden, pending, budget))
        for cell in sorted(pending):
            if result[cell].wide(ledger.k):
                continue
            if checker is not None:
                # MNE-11: hide the fewest visible cells that let a verified candidate widen
                # the cell to k (only more suppression; ``_nearest`` otherwise).
                missing = _completing(
                    cell, result[cell], hints, hidden, eligible - suppressed, ledger, rank
                )
                if missing:
                    added |= missing
                    continue
            candidates = _nearest(cell, neighbours, hidden, eligible - suppressed, rank)
            if not candidates:
                raise LedgerError(f"celda {cell} acotada en un intervalo menor que k")
            added.add(candidates[0][-1])
        if not added:
            final = frozenset(suppressed | ledger.hidden)
            return Suppression(
                primary,
                frozenset(suppressed),
                frozenset(omitted),
                ledger.constants,
                result,
                frozenset(by_intervals),
                budget.spent,
                tuple(hint for hint in hints if hint.keys_set <= final),
            )
        by_intervals |= added
        suppressed |= added
    raise LedgerError("la supresión no converge")


def _completing(
    cell: str,
    interval: Interval,
    hints: Iterable[_Hint],
    hidden: set[str],
    available: frozenset[str],
    ledger: Ledger,
    rank: Mapping[str, tuple[bool, int, int, str]],
) -> frozenset[str]:
    """The smallest set of visible cells whose suppression lets one verified candidate widen
    ``cell`` to at least ``k`` (MNE-11); if none reaches ``k``, the one that widens it most
    (a later round completes the other end). Nothing if no candidate widens it. Never a
    protected cell, a known value or a constant: those cannot be hidden. Ties by the
    suppression ranking, then by name."""
    start = ledger.cells[cell]
    width = interval.high - interval.low
    best: tuple[bool, int, int, tuple[tuple[bool, int, int, str], ...]] | None = None
    chosen: frozenset[str] = frozenset()
    for hint in hints:
        if cell not in hint.keys_set:
            continue
        value = start + hint[cell]
        reached = max(interval.high, value) - min(interval.low, value)
        if reached <= width:
            continue
        missing = hint.keys_set - hidden
        if not missing <= available or missing & ledger.protected:
            continue
        order = (
            reached < ledger.k,
            len(missing),
            -reached,
            tuple(sorted(rank.get(key, (True, 0, 0, key)) for key in missing)),
        )
        if best is None or order < best:
            best, chosen = order, frozenset(missing)
    return chosen


def _nearest(
    cell: str,
    neighbours: Mapping[str, set[str]],
    hidden: set[str],
    available: frozenset[str],
    rank: Mapping[str, tuple[bool, int, int, str]],
) -> list[tuple[bool, int, int, str]]:
    """Eligible cells closest to ``cell`` through relations among hidden cells, ranked: the
    first layer of a breadth-first walk that contains any. Suppressing one of them adds a
    direction of change around ``cell``. A layer with only protected cells (N_val, RB-17)
    is passed over while a farther layer offers another cell (MNE-11): suppressing a protected
    cell publishes nothing, so this only changes audits that would otherwise fail closed."""
    seen = {cell}
    layer = [cell]
    fallback: list[tuple[bool, int, int, str]] = []
    while layer:
        reached: set[str] = set()
        for key in layer:
            reached |= neighbours.get(key, set())
        reached -= seen
        found = sorted(rank[k] for k in reached if k in available)
        if found and not found[0][0]:
            return found
        if found and not fallback:
            fallback = found
        seen |= reached
        layer = sorted(k for k in reached if k in hidden)
    return fallback


def _protected(seed: frozenset[str], relations: list[tuple[str, ...]]) -> frozenset[str]:
    """The protected cells and every cell tied to one of them by a relation with two unknown
    members (for example N_val by version with a single version): suppressing one would
    force suppressing the other."""
    out = set(seed)
    pairs = [members for members in relations if len(members) == 2]
    changed = True
    while changed:
        changed = False
        for a, b in pairs:
            if (a in out) != (b in out):
                out |= {a, b}
                changed = True
    return frozenset(out)


def _ranking(
    ledger: Ledger, relations: list[tuple[str, ...]], protected: frozenset[str]
) -> dict[str, tuple[bool, int, int, str]]:
    """Order of companion cells: protected cells last (RB-17); then the smallest count
    (author's rule, 024-E.3); among equal counts, the cell in fewer relations, which drags
    less suppression with it; then the key."""
    degree = dict.fromkeys(ledger.cells, 0)
    for members in relations:
        for member in members:
            degree[member] += 1
    return {key: (key in protected, n, degree[key], key) for key, n in ledger.cells.items()}


def _fixpoint(
    ledger: Ledger,
    relations: list[tuple[str, ...]],
    suppressed: set[str],
    omitted: set[str],
    rank: Mapping[str, tuple[bool, int, int, str]],
    eligible: frozenset[str],
) -> None:
    while True:
        changed = False
        for members in relations:
            inside = [m for m in members if m in suppressed or m in ledger.hidden]
            # Only a cell that must stay undetermined calls for a companion: a difference
            # between publications of at least k may be known.
            if len(inside) == 1 and (inside[0] in suppressed or inside[0] in ledger.guarded):
                candidates = sorted(
                    rank[m] for m in members if m in eligible and m not in suppressed
                )
                if candidates:
                    suppressed.add(candidates[0][-1])
                    changed = True
        for name in sorted(ledger.groups):
            keys = ledger.groups[name] & eligible
            if name not in omitted and keys & suppressed:
                omitted.add(name)
                suppressed |= keys
                changed = True
        if not changed:
            return
