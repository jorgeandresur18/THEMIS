"""Disclosure control for aggregated outputs (RF-38, RNF-17, protocol §15.2, ADR-0024).

Every number that an output shows, or that can be derived exactly from what it shows, is a
*cell* with a count. Exact additive relations between cells are *constraints* (``total =
sum of parts``): table margins, rows and columns, the same quantity in several tables, nested
geographies (canton, province, region), structural equivalences and the difference between a
main analysis and a sensitivity analysis on a subset. Cells that are never shown but are
derivable by difference (for example the excluded subset of SA-01) are cells too.

Rules (k = 10, D-23):
1. Primary suppression: every cell with ``n < k`` (also 0 on a positive base).
2. Complementary suppression (author's decision 024-E.3, "smallest companion cell"): while a
   constraint has exactly one suppressed member, suppress its smallest unsuppressed member
   (ties: fewer relations, then key). Iterate to a fixed point.
3. All-or-nothing groups (T-12, T-13, SA-01, SA-02): if any member is suppressed, the whole
   group is omitted, then step 2 runs again.
4. Exact audit: no suppressed cell may be determined by a linear combination of the
   relations (reduced row echelon form over fractions); each determined cell gets one more
   complementary suppression from its witness and steps 2 to 4 repeat. Two passes: (a) with
   the identities of ``register_identities`` too; (b) with the explicit relations only. A
   cell fixed by the relations alone (no published value can be suppressed to protect it)
   is exempt only if ``zero_proof`` proves it a zero by definition from the instrument's
   rules (``structural.py``, F-01, known to anyone). Otherwise the audit fails closed
   (``LedgerError``) and nothing is published (024-E.6, SDC-6).

Not covered, and declared as residual risk (protocol §15.2 rule 7): bounds from
non-negativity and integrality (interval disclosure), relations that are not registered,
attribute disclosure (PA-23, MNE-10) and comparison with other published snapshots.
``scripts/research/check_disclosure.py`` audits the published document independently.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass, field
from fractions import Fraction
from typing import Any

K_THRESHOLD = 10


class LedgerError(ValueError):
    """An inconsistent ledger: the same cell registered with two different counts."""


@dataclass
class Ledger:
    k: int = K_THRESHOLD
    cells: dict[str, int] = field(default_factory=dict)
    constraints: list[tuple[str, tuple[str, ...]]] = field(default_factory=list)
    groups: dict[str, set[str]] = field(default_factory=dict)
    # Rows (by position in the ordered snapshot) that a record count counts; counters of
    # admission have none. Used to register equalities by definition (ADR-0024, SDC-2).
    members: dict[str, frozenset[int]] = field(default_factory=dict)
    explicit: int | None = None  # number of explicit relations, once identities are added
    # Definition of each record count (``structural.Where``, built by ``tables.py``).
    definitions: dict[str, tuple[Any, ...]] = field(default_factory=dict)
    # Whether a cell is a zero by definition proven from the instrument's rules (024-E.6).
    # Without it no cell is exempt from the audit.
    zero_proof: Callable[[str], bool] | None = None
    _seen: set[tuple[str, tuple[str, ...]]] = field(default_factory=set, repr=False)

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

    def register_identities(self, definitional: Mapping[str, frozenset[int]]) -> None:
        """Record ``a = b`` for the record counts that *may* be equal by definition.

        An attacker knows the equalities that hold for every valid set of answers (a
        configuration state and a crossing cell, a skip pattern, a sensitivity subset and a
        main category). Each of them holds on these rows and on ``definitional``, the rows of
        each count over a synthetic universe of valid records (``universe.py``), so every
        such equality is registered. The converse is not proven: a pair equal on both may
        still be a coincidence. Registering it only adds a relation, and therefore
        suppression, never an exemption: exemptions need ``zero_proof`` (024-E.6). A
        coincidence of these data alone (typically two zeros) is not registered (024-E.5
        SDC-6). The relations registered before are the *explicit* ones (``suppress``).
        """
        self.explicit = len(self.constraints)
        by_rows: dict[tuple[frozenset[int], frozenset[int]], list[str]] = {}
        empty: frozenset[int] = frozenset()
        for key in sorted(self.members):
            rows = (self.members[key], definitional.get(key, empty))
            by_rows.setdefault(rows, []).append(key)
        for keys in by_rows.values():
            for other in keys[1:]:
                self.constrain(keys[0], [other])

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


@dataclass(frozen=True)
class Suppression:
    primary: frozenset[str]
    suppressed: frozenset[str]
    omitted_groups: frozenset[str]
    # Suppressed cells fixed by the relations alone, without any published value.
    a_priori: frozenset[str] = frozenset()

    def hidden(self, key: str) -> bool:
        return key in self.suppressed


Vector = dict[str, Fraction]
Witness = dict[int, Fraction]


def _signed(ledger: Ledger, index: int) -> Vector:
    """Relation ``index`` as ``total - sum(parts) = 0`` over every cell."""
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


def witnesses(
    ledger: Ledger, suppressed: Iterable[str], explicit_only: bool = False
) -> dict[str, Witness]:
    """Suppressed cells fixed by a linear combination of the relations, with that combination.

    Published values only shift the right-hand side, so a suppressed cell ``x`` is determined
    iff the unit vector of ``x`` lies in the row space of the relations restricted to the
    suppressed cells: in reduced row echelon form, a pivot row with a single entry. Each pivot
    row carries the coefficients of the original relations it comes from (its witness).
    Non-negativity and integrality (interval disclosure) are not considered.
    """
    hidden = set(suppressed)
    pivots: dict[str, tuple[Vector, Witness]] = {}
    where: dict[str, set[str]] = {}  # column -> pivots whose row contains it
    count = len(ledger.constraints)
    if explicit_only and ledger.explicit is not None:
        count = ledger.explicit
    for index in range(count):
        row = {k: v for k, v in _signed(ledger, index).items() if k in hidden}
        origin: Witness = {index: Fraction(1)}
        for col in [c for c in row if c in pivots]:
            factor = row.get(col)
            if factor:
                _subtract(row, pivots[col][0], factor)
                _subtract(origin, pivots[col][1], factor)
        if not row:
            continue
        pivot = min(row)
        scale = row[pivot]
        row = {c: v / scale for c, v in row.items()}
        origin = {i: v / scale for i, v in origin.items()}
        for owner in sorted(where.get(pivot, ())):
            target, target_origin = pivots[owner]
            factor = target[pivot]
            before = set(target)
            _subtract(target, row, factor)
            _subtract(target_origin, origin, factor)
            for col in before - set(target):
                where[col].discard(owner)
            for col in set(target) - before:
                where.setdefault(col, set()).add(owner)
        pivots[pivot] = (row, origin)
        for col in row:
            if col != pivot:
                where.setdefault(col, set()).add(pivot)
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


def suppress(ledger: Ledger) -> Suppression:
    cells: Mapping[str, int] = ledger.cells
    primary = frozenset(key for key, n in cells.items() if n < ledger.k)
    suppressed = set(primary)
    omitted: set[str] = set()
    relations = [tuple(dict.fromkeys((total, *parts))) for total, parts in ledger.constraints]
    rank = _ranking(ledger, relations)
    a_priori: set[str] = set()
    while True:
        _fixpoint(ledger, relations, suppressed, omitted, rank)
        # Targeted complement: the witness combination recovers the cell from published
        # cells; suppressing the smallest of those (see ``_ranking``) breaks that combination.
        # Two audits: (1) every relation, identities included; (2) the explicit relations
        # alone. A combination without published cells fixes the cell by the relations alone,
        # which no suppression can change. Only a zero by definition proven from the
        # instrument's rules (``zero_proof``) stays suppressed as is: anyone knows it. Any
        # other such cell is uncertain (an identity may be a coincidence), so the audit fails
        # closed instead of exempting it (024-E.6).
        added: set[str] = set()
        a_priori.clear()
        for explicit_only in (False, True):
            for cell, witness in sorted(witnesses(ledger, suppressed, explicit_only).items()):
                combined = _combination(ledger, witness)
                if added & set(combined):
                    continue  # already broken by an addition of this round
                candidates = sorted(rank[k] for k in combined if k not in suppressed)
                if candidates:
                    added.add(candidates[0][2])
                elif explicit_only:
                    raise LedgerError(f"celda {cell} fijada por las relaciones explícitas")
                elif ledger.zero_proof is not None and ledger.zero_proof(cell):
                    a_priori.add(cell)
                else:
                    raise LedgerError(
                        f"celda {cell} fijada por las relaciones sin ser un cero demostrado "
                        "por las reglas del instrumento"
                    )
        if not added:
            break
        suppressed |= added
    return Suppression(primary, frozenset(suppressed), frozenset(omitted), frozenset(a_priori))


def _ranking(ledger: Ledger, relations: list[tuple[str, ...]]) -> dict[str, tuple[int, int, str]]:
    """Order of companion cells: the smallest count (author's rule, 024-E.3); among equal
    counts, the cell in fewer relations, which drags less suppression with it; then the key."""
    degree = dict.fromkeys(ledger.cells, 0)
    for members in relations:
        for member in members:
            degree[member] += 1
    return {key: (n, degree[key], key) for key, n in ledger.cells.items()}


def _fixpoint(
    ledger: Ledger,
    relations: list[tuple[str, ...]],
    suppressed: set[str],
    omitted: set[str],
    rank: Mapping[str, tuple[int, int, str]],
) -> None:
    while True:
        changed = False
        for members in relations:
            inside = [m for m in members if m in suppressed]
            if len(inside) == 1:
                candidates = sorted(rank[m] for m in members if m not in suppressed)
                if candidates:
                    suppressed.add(candidates[0][2])
                    changed = True
        for name in sorted(ledger.groups):
            keys = ledger.groups[name]
            if name not in omitted and keys & suppressed:
                omitted.add(name)
                suppressed |= keys
                changed = True
        if not changed:
            return
