"""Synthetic universe of valid records, to tell equalities by definition from coincidences.

Two record counts over the same rows of a snapshot are equal there, but only an equality
that holds for every valid set of answers is known to whoever reads the published tables
(ADR-0024, 024-E.5 SDC-6). Such an equality also holds on this universe: records drawn
with a fixed seed from the codes and states of the snapshot's items and the catalogue,
each one accepted only if the admission validator (``validate_record``, RL-03 and RL-04:
skip conditions, multi_province, canton within its province) and ``derive`` accept it. An
equality the universe breaks is a coincidence of the data and is not registered.

Never output; deterministic; standard library only.
"""

from __future__ import annotations

import random
from collections.abc import Mapping, Sequence

from ..domain.catalog import Catalog
from ..domain.instrument import MULTI_PROVINCE, SE, V13_EXCLUSIVE, Item, VersionEntry
from ..domain.rules import Rejection, derive, presentation_condition, validate_record

Record = dict[str, object]
SEED = 20261219
SIZE = 20000
ATTEMPTS = 20  # draws per accepted record before giving up (an item set nobody can answer)
_LATE = ("V02", "V16", "V06b", "V06c")  # their condition depends on other variables
_CONSENT = "SYN-CONSENT-UNIVERSE"


class UniverseError(ValueError):
    """No valid record could be drawn: the universe cannot certify any equality."""


def _states(item: Item) -> list[str]:
    return sorted(s for s in item.states if s != SE)


def _value(item: Item, rec: Record, cat: Catalog, rng: random.Random) -> object:
    if item.variable in _LATE and not presentation_condition(item.variable, rec, cat):
        return SE
    if item.variable == "V02":
        provinces = sorted(u.unit_code for u in cat.units if cat.is_regular_province(u.unit_code))
        codes = [c for c in item.codes if c != MULTI_PROVINCE]
        if rec.get("V17") in ("itinerant", "no_fixed_site") and MULTI_PROVINCE in item.codes:
            codes.append(MULTI_PROVINCE)
        return rng.choice([*provinces, *codes, *_states(item)])
    if item.variable == "V16":
        cantons = sorted(u.unit_code for u in cat.cantons_of(str(rec["V02"])))
        return rng.choice([*cantons, *_states(item)])
    if item.multi:
        plain = [c for c in item.codes if c != V13_EXCLUSIVE]
        draw = rng.random()
        if draw < 0.15 and _states(item):
            return rng.choice(_states(item))
        if (draw < 0.25 or not plain) and V13_EXCLUSIVE in item.codes:
            return [V13_EXCLUSIVE]
        return sorted(rng.sample(plain, rng.randint(1, min(3, len(plain)))))
    return rng.choice([*item.codes, *_states(item)])


def synthetic_universe(
    items: Mapping[str, Item],
    catalog: Catalog,
    versions: Sequence[str],
    size: int = SIZE,
    seed: int = SEED,
) -> list[Record]:
    """``size`` valid records, the versions in turn; the same arguments give the same list."""
    rng = random.Random(seed)
    order = [v for v in items if v not in _LATE] + [v for v in _LATE if v in items]
    registry = {
        ver: VersionEntry(ver, frozenset({_CONSENT}), catalog.catalog_version, "", "")
        for ver in versions
    }
    out: list[Record] = []
    failures = 0
    while len(out) < size:
        version = versions[len(out) % len(versions)]
        rec: Record = {"K01": "SYN-UNIVERSE", "K02": "SYN-UNIVERSE", "M01a": version}
        rec["M01b"] = _CONSENT
        for variable in order:
            rec[variable] = _value(items[variable], rec, catalog, rng)
        try:
            validate_record(rec, catalog, registry, items=items)
            derive(rec, catalog, items)
        except (Rejection, KeyError, TypeError, ValueError):
            failures += 1
            if failures > ATTEMPTS * size:
                raise UniverseError("no se pudo generar un universo válido") from None
            continue
        out.append({k: v for k, v in rec.items() if k not in ("K01", "K02", "M01b")})
    return out
