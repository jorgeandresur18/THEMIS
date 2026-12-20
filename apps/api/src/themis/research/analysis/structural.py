"""Zeros by definition, proven from the rules of the instrument (024-E.6, SDC-6).

A record count is a *zero by definition* when no valid record can satisfy its definition. Only
such zeros are known to anyone without the publication, so only they may be exempted from the
disclosure audit (``disclosure.suppress``). An equality observed on data or on a sample of
synthetic records is never taken as proof: here the proof is an exhaustive enumeration.

- **Definition of a count** (``Where``): the conditions that ``tables.py`` uses to select its
  records, each with the variables it reads. A condition on a derivation (CD-1 to CD-5, IL-1,
  V01, ...) declares the item variables that ``rules.derive`` reads for it
  (``DERIVED_INPUTS``).
- **Valid records:** those that ``rules.validate_record`` admits for the snapshot's versions.
  Its rules couple variables only inside two blocks: territory (V17, V02, V16: RL-04 (c), (e)
  and (f)) and skips (V06a, V06b, V06c: RL-04 (c)). Every other variable is valid on its own,
  with any code or state of its item. The valid assignments of each block are computed with
  the validator itself.
- **Proof:** every combination of the variables a definition reads (whole blocks when it reads
  part of one) is enumerated over the complete domains of the version; the rest of the record
  takes fixed valid values, which the definition does not read. If no combination satisfies
  every condition, the count is a zero by definition.

Anything that cannot be enumerated (an unknown variable, an excessive domain, an error) is not
proven: the cell keeps no exemption and the audit fails closed. Never output; standard library.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable, Iterator, Mapping, Sequence
from dataclasses import dataclass
from itertools import combinations, product

from ..domain.catalog import Catalog
from ..domain.instrument import SE, V13_EXCLUSIVE, Item, VersionEntry
from ..domain.rules import Derived, Rejection, derive, validate_record

Record = Mapping[str, object]

TERRITORY: tuple[str, ...] = ("V17", "V02", "V16")
SKIPS: tuple[str, ...] = ("V06a", "V06b", "V06c")
VERSION = "M01a"
MAX_COMBINATIONS = 200_000  # beyond this a definition is not enumerated (not proven)
_CONSENT = "SYN-CONSENT-PROOF"

# Item variables that ``rules.derive`` reads for each derivation (fields of ``Derived``).
DERIVED_INPUTS: Mapping[str, frozenset[str]] = {
    "V01": frozenset({"V02"}),
    "E1": frozenset({"V05"}),
    "E2": frozenset({"V06a"}),
    "E3": frozenset({"V06b"}),
    "E4": frozenset({"V06c"}),
    "CD1": frozenset({"V04", "V10", "V11"}),
    "CD2": frozenset({"V04", "V10", "V11", "V08"}),
    "JV": frozenset({"V04", "V10", "V11", "V08"}),
    "CD3": frozenset({"V04", "V05"}),
    "CD4": frozenset({"V06a", "V06b", "V06c"}),
    "P": frozenset({"V06a", "V06b", "V06c"}),
    "D13": frozenset({"V13"}),
    "CD5": frozenset({"V13", "V06a"}),
    "IL1": frozenset({"V05", "V06a"}),
    "G07": frozenset({"V07"}),
    "G12": frozenset({"V12"}),
}


@dataclass(frozen=True)
class Cond:
    """One selection condition of a count and the variables it reads."""

    variables: frozenset[str]
    test: Callable[[Record, Derived | None], bool]
    derived: bool = False  # reads ``Derived`` (its inputs are in ``variables``)


Where = tuple[Cond, ...]


def derived_in(name: str, values: Iterable[object]) -> Cond:
    """The derivation ``name`` takes one of ``values``."""
    accepted = frozenset(values)

    def test(r: Record, d: Derived | None) -> bool:
        return d is not None and getattr(d, name) in accepted

    return Cond(DERIVED_INPUTS[name], test, True)


def negate(cond: Cond) -> Cond:
    return Cond(cond.variables, lambda r, d: not cond.test(r, d), cond.derived)


class ZeroProver:
    """Decides, by exhaustive enumeration, whether a definition admits a valid record."""

    def __init__(self, items: Mapping[str, Item], catalog: Catalog, versions: Sequence[str]):
        self.items = items
        self.catalog = catalog
        self.versions = tuple(versions)
        self.registry = {
            ver: VersionEntry(ver, frozenset({_CONSENT}), catalog.catalog_version, "", "")
            for ver in self.versions
        }
        self.domains: dict[str, list[object]] = {v: self._domain(v, i) for v, i in items.items()}
        self.domains[VERSION] = list(self.versions)
        self.base: dict[str, object] | None = self._base()
        self.choices: dict[tuple[str, ...], list[dict[str, object]]] = {}
        if self.base is not None:
            for block in (TERRITORY, SKIPS):
                self.choices[block] = self._valid(block)
            for var in self.domains:
                if var not in TERRITORY and var not in SKIPS:
                    self.choices[(var,)] = self._valid((var,))

    # ---- domains and valid assignments ---------------------------------------------------

    def _domain(self, var: str, item: Item) -> list[object]:
        states: list[object] = list(sorted(item.states))
        units: list[object] = list(sorted(u.unit_code for u in self.catalog.units))
        if item.territorial:
            # Every unit of the catalogue and every code; the validator keeps the valid ones.
            return [*units, *item.codes, *states]
        if item.multi:
            plain = [c for c in item.codes if c != V13_EXCLUSIVE]
            subsets: list[object] = [
                list(s) for size in range(1, len(plain) + 1) for s in combinations(plain, size)
            ]
            exclusive: list[object] = [[V13_EXCLUSIVE]] if V13_EXCLUSIVE in item.codes else []
            return [*subsets, *exclusive, *states]
        return [*item.codes, *states]

    def _record(self, values: Mapping[str, object]) -> dict[str, object]:
        rec: dict[str, object] = {"K01": "SYN-PROOF", "K02": "SYN-PROOF", "M01b": _CONSENT}
        rec.update(values)
        return rec

    def _accepts(self, rec: Mapping[str, object]) -> bool:
        try:
            validate_record(self._record(rec), self.catalog, self.registry, items=self.items)
        except Rejection:
            return False
        return True

    def _base(self) -> dict[str, object] | None:
        """A valid record: the first value of each free variable, V06a = no with its skips
        (SE), and the first territorial combination the validator accepts. None if there is
        none: then nothing is proven."""
        if not self.versions or any(v not in self.domains for v in (*TERRITORY, *SKIPS)):
            return None
        base: dict[str, object] = {VERSION: self.versions[0]}
        for var, values in self.domains.items():
            if var != VERSION and var not in TERRITORY and var not in SKIPS:
                base[var] = values[0]
        base.update({"V06a": "no", "V06b": SE, "V06c": SE})
        for combo in product(*(self.domains[v] for v in TERRITORY)):
            trial = {**base, **dict(zip(TERRITORY, combo, strict=True))}
            if self._accepts(trial):
                return trial
        return None

    def _valid(self, block: tuple[str, ...]) -> list[dict[str, object]]:
        assert self.base is not None
        out: list[dict[str, object]] = []
        for combo in product(*(self.domains[v] for v in block)):
            values = dict(zip(block, combo, strict=True))
            if self._accepts({**self.base, **values}):
                out.append(values)
        return out

    # ---- proof ---------------------------------------------------------------------------

    def _assignments(self, variables: frozenset[str]) -> Iterator[dict[str, object]] | None:
        unknown = variables - set(self.domains)
        if unknown or self.base is None:
            return None
        groups: list[list[dict[str, object]]] = []
        for block in (TERRITORY, SKIPS):
            if variables & set(block):
                groups.append(self.choices[block])
        for var in sorted(variables - set(TERRITORY) - set(SKIPS)):
            groups.append(self.choices[(var,)])
        size = 1
        for group in groups:
            size *= len(group)
        if size > MAX_COMBINATIONS:
            return None
        base = self.base

        def generate() -> Iterator[dict[str, object]]:
            for parts in product(*groups):
                rec = dict(base)
                for part in parts:
                    rec.update(part)
                yield rec

        return generate()

    def _closure(self, variables: frozenset[str]) -> frozenset[str]:
        out = set(variables)
        for block in (TERRITORY, SKIPS):
            if out & set(block):
                out |= set(block)
        return frozenset(out)

    def impossible(self, where: Where) -> bool:
        """True only if it is proven that no valid record satisfies every condition.

        Conditions that share no variable (whole blocks counted) are independent: valid
        records are a product over the blocks and the free variables, so the conjunction is
        satisfiable iff each group of connected conditions is. A group with no satisfying
        assignment proves the zero."""
        if not where:
            return False
        groups: list[tuple[frozenset[str], list[Cond]]] = []
        for cond in where:
            variables, members = self._closure(cond.variables), [cond]
            for other in [g for g in groups if g[0] & variables]:
                groups.remove(other)
                variables, members = variables | other[0], [*other[1], *members]
            groups.append((variables, members))
        return any(self._unsatisfiable(variables, conds) for variables, conds in groups)

    def _unsatisfiable(self, variables: frozenset[str], conds: list[Cond]) -> bool:
        assignments = self._assignments(variables)
        if assignments is None:
            return False
        needs_derived = any(c.derived for c in conds)
        try:
            for rec in assignments:
                d = derive(rec, self.catalog, self.items) if needs_derived else None
                if all(c.test(rec, d) for c in conds):
                    return False
        except (KeyError, TypeError, ValueError):
            return False
        return True


def zero_proof(
    prover: ZeroProver,
    definitions: Mapping[str, Where],
    cells: Mapping[str, int],
) -> Callable[[str], bool]:
    """Whether a cell is a zero by definition: a record count, 0 here, proven impossible."""
    cache: dict[str, bool] = {}

    def proven(key: str) -> bool:
        if key not in cache:
            where = definitions.get(key)
            cache[key] = cells.get(key) == 0 and where is not None and prover.impossible(where)
        return cache[key]

    return proven


__all__ = [
    "DERIVED_INPUTS",
    "Cond",
    "Where",
    "ZeroProver",
    "derived_in",
    "negate",
    "zero_proof",
]
