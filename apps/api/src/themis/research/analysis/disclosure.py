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
   (ties by cell key). Iterate to a fixed point, so no single relation recovers a cell.
3. All-or-nothing groups (T-12 province, T-13 canton): if any member is suppressed, the whole
   group is omitted, then step 2 runs again.

4. Exact audit: no suppressed cell may be determined by any linear combination of the
   registered relations (reduced row echelon form over fractions). Each determined cell gets
   one more complementary suppression (smallest nearby companion) and steps 2 to 4 repeat.

Not covered, and declared as residual risk (protocol §15.2 rule 7): bounds from
non-negativity and integrality (interval disclosure), relations that are not registered,
attribute disclosure (PA-23, MNE-10) and comparison with other published snapshots.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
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
    _seen: set[tuple[str, tuple[str, ...]]] = field(default_factory=set, repr=False)

    def cell(self, key: str, n: int) -> str:
        if n < 0:
            raise LedgerError(f"recuento negativo en {key}")
        previous = self.cells.setdefault(key, n)
        if previous != n:
            raise LedgerError(f"celda {key} registrada con {previous} y {n}")
        return key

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


def witnesses(ledger: Ledger, suppressed: Iterable[str]) -> dict[str, Witness]:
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
    for index in range(len(ledger.constraints)):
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


def determined(ledger: Ledger, suppressed: Iterable[str]) -> frozenset[str]:
    return frozenset(witnesses(ledger, suppressed))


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
    while True:
        _fixpoint(ledger, relations, suppressed, omitted)
        exposed = witnesses(ledger, suppressed)
        if not exposed:
            break
        # Targeted complement: the witness combination recovers the cell from published
        # cells; suppressing the smallest of those (ties by key) breaks that combination.
        added: set[str] = set()
        for cell in sorted(exposed):
            combined = _combination(ledger, exposed[cell])
            if added & set(combined):
                continue  # already broken by an addition of this round
            candidates = sorted((cells[k], k) for k in combined if k not in suppressed)
            if not candidates:
                raise LedgerError(f"celda {cell} fijada por la estructura de las relaciones")
            added.add(candidates[0][1])
        suppressed |= added
    return Suppression(primary, frozenset(suppressed), frozenset(omitted))


def _fixpoint(
    ledger: Ledger,
    relations: list[tuple[str, ...]],
    suppressed: set[str],
    omitted: set[str],
) -> None:
    cells = ledger.cells
    while True:
        changed = False
        for members in relations:
            inside = [m for m in members if m in suppressed]
            if len(inside) == 1:
                candidates = sorted((cells[m], m) for m in members if m not in suppressed)
                if candidates:
                    suppressed.add(candidates[0][1])
                    changed = True
        for name in sorted(ledger.groups):
            keys = ledger.groups[name]
            if name not in omitted and keys & suppressed:
                omitted.add(name)
                suppressed |= keys
                changed = True
        if not changed:
            return
