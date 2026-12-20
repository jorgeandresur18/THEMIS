"""Every linear identity between record counts that holds on the data and the universe (MNE-10).

An attacker knows every linear relation between published record counts that holds for every
valid set of answers: margins, related tables, nested and equivalent geographies, skips,
configurations and sums such as ``SE(V06b) + yes(V06a) = n`` (024-E.6 O-E6-2). Each record
contributes to a count vector its *signature*: the indicator of the counts that contain it.
A relation ``r`` holds for every valid set of answers iff ``r · s = 0`` for the signature of
every valid record. Here it is required on every row of the snapshot and of the synthetic
universe (``universe.py``): that includes every identity by definition (both are valid
records) and, at most, coincidences of the sample. A coincidence only adds a relation, and
therefore suppression; it never exempts anything (the exemptions are the structural zeros
proven by ``structural.py``).

Method (exact and complete):
1. Reduced row echelon form of the distinct signatures modulo a prime ``P``. Its rank over
   ``P`` never exceeds the rank over the rationals.
2. One relation per free column: ``r[f] = 1`` and ``r[p] = -row_p[f]`` for every pivot ``p``.
   Coefficients are lifted to the integers of least absolute value.
3. Each lifted relation is checked exactly on every signature. If all hold, they are
   independent (one free column each) and their number equals ``cells - rank_P``, which is at
   least the dimension of the rational solution space: they are a complete basis. If any
   fails, the computation stops (``IdentityError``) and nothing is published.

Never output; deterministic; standard library only.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping

P = (1 << 61) - 1  # Mersenne prime


class IdentityError(ValueError):
    """The identities cannot be established exactly: the analysis fails closed."""


Relation = dict[str, int]


def _signatures(
    cells: list[str], sources: Iterable[Mapping[str, frozenset[int]]]
) -> list[tuple[int, ...]]:
    index = {key: i for i, key in enumerate(cells)}
    distinct: set[tuple[int, ...]] = set()
    for source in sources:
        by_row: dict[int, list[int]] = {}
        for key, rows in source.items():
            position = index.get(key)
            if position is None:
                continue
            for row in rows:
                by_row.setdefault(row, []).append(position)
        distinct.update(tuple(sorted(found)) for found in by_row.values())
    return sorted(distinct)


def _eliminate(signatures: list[tuple[int, ...]]) -> dict[int, dict[int, int]]:
    """Fully reduced echelon form (mod P) of the span of the signatures."""
    pivots: dict[int, dict[int, int]] = {}
    for signature in signatures:
        row = dict.fromkeys(signature, 1)
        pending = [c for c in row if c in pivots]
        while pending:
            for col in pending:
                factor = row.get(col)
                if not factor:
                    continue
                for c, v in pivots[col].items():
                    value = (row.get(c, 0) - factor * v) % P
                    if value:
                        row[c] = value
                    else:
                        row.pop(c, None)
            pending = [c for c in row if c in pivots]
        if not row:
            continue
        pivot = min(row)
        inverse = pow(row[pivot], P - 2, P)
        row = {c: v * inverse % P for c, v in row.items()}
        for other in pivots.values():
            factor = other.get(pivot)
            if factor:
                for c, v in row.items():
                    value = (other.get(c, 0) - factor * v) % P
                    if value:
                        other[c] = value
                    else:
                        other.pop(c, None)
        pivots[pivot] = row
    return pivots


def _lift(value: int) -> int:
    return value if value <= P // 2 else value - P


def identity_basis(
    members: Mapping[str, frozenset[int]], universe: Mapping[str, frozenset[int]]
) -> list[Relation]:
    """A basis of the relations ``sum(r[c] * count(c)) = 0`` that hold on every row of the
    data (``members``) and of the universe, over the record counts of ``members``."""
    cells = sorted(members)
    signatures = _signatures(cells, (members, universe))
    pivots = _eliminate(signatures)
    entries: dict[int, list[tuple[int, int]]] = {}
    for pivot, row in pivots.items():
        for col, value in row.items():
            if col != pivot:
                entries.setdefault(col, []).append((pivot, value))
    relations: list[dict[int, int]] = []
    for free in range(len(cells)):
        if free in pivots:
            continue
        relation = {free: 1}
        for pivot, value in entries.get(free, ()):
            relation[pivot] = -_lift(value)
        relations.append(relation)
    _verify(relations, signatures)
    return [{cells[c]: v for c, v in sorted(r.items())} for r in relations]


def _verify(relations: list[dict[int, int]], signatures: list[tuple[int, ...]]) -> None:
    involved: dict[int, list[tuple[int, int]]] = {}
    for number, relation in enumerate(relations):
        for col, value in relation.items():
            involved.setdefault(col, []).append((number, value))
    for signature in signatures:
        totals: dict[int, int] = {}
        for col in signature:
            for number, value in involved.get(col, ()):
                totals[number] = totals.get(number, 0) + value
        if any(totals.values()):
            raise IdentityError("identidad no verificada de forma exacta")


__all__ = ["P", "IdentityError", "Relation", "identity_basis"]
