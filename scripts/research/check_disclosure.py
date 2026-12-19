"""MNE-09: independent disclosure checker (ADR-0024, 024-E.5; conditions 2 and 3 of 024-E.4).

It does not reuse the engine's audit. The attacker it models knows only what the published
JSON document shows: counts, the ``n``/``d`` of every proportion and, for "n.c.", a null base.
Its relations are built here:
- the explicit relations the engine declares, each one checked on the rows it counts;
- its own identities: record counts over the same rows of the snapshot *and* of the synthetic
  universe of valid records (`definitional_rows`) are equal (equalities by definition, for
  example CD-3 V and the T-03 crossing cell, the skip patterns, the sensitivity subsets); an
  equality of the snapshot alone is a coincidence the attacker cannot know (024-E.5 SDC-6);
- its own counter invariants: totals by version, CNT-06 = N_val + CNT-10 and, when it holds,
  CNT-01 = sum of CNT-01c.
Elimination is modular (prime 2**61 - 1), not over fractions as in the engine. A hidden cell
is disclosed if the visible values fix it, unless it is a zero by definition: a record count
empty in the snapshot and in the universe (F-01), which anyone knows. The engine exempts
instead the cells fixed by the relations alone; here those must all be zeros by definition.
With the explicit and counter relations alone no hidden cell may be fixed.

Runs on the MNE-08 reference dataset and on reconstruction variants: withdrawals (CNT-10 > 0),
an empty category, two channels. Synthetic data only. Exit code 0 only if nothing leaks.
"""

from __future__ import annotations

import json
import sys
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import replace
from pathlib import Path
from typing import TYPE_CHECKING

_HERE = Path(__file__).resolve()
if not TYPE_CHECKING and len(_HERE.parents) > 2 and (_HERE.parents[2] / "apps/api/src").is_dir():
    ROOT = _HERE.parents[2]
    sys.path[:0] = [
        str(ROOT / "apps/api/src"),
        str(ROOT / "research/mnemosyne"),
        str(_HERE.parent),
    ]

from build_reference_batch import reference_records  # noqa: E402
from check_analysis import reference_snapshot  # noqa: E402

from themis.research.analysis.report import (  # noqa: E402
    NOT_CALCULABLE,
    SUPPRESSED,
    Trace,
    analyse_traced,
    definitional_rows,
)
from themis.research.analysis.snapshot import CounterValue, Snapshot  # noqa: E402

PRIME = (1 << 61) - 1


def traced(snapshot: Snapshot) -> Trace:
    return analyse_traced(
        snapshot, protocol_fingerprint="0" * 64, preregistration_fingerprint="1" * 64
    )


Relation = dict[str, int]  # cell -> coefficient (mod PRIME), sum == 0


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


def secret_cells(trace: Trace) -> set[str]:
    """Cells that must not be recoverable: those the document shows as suppressed and every
    count below k (protocol §15.2 rules 2 and 3), shown or not."""
    document = json.loads(trace.report.document)
    k = document["manifiesto"]["umbral_k"]
    secret = {key for key, n in trace.ledger.cells.items() if n < k}
    for path, key, den in trace.positions:
        if den is None and _at(document, path) == SUPPRESSED:
            secret.add(key)
    return secret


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


def explicit_relations(trace: Trace) -> list[Relation]:
    ledger = trace.ledger
    rows = ledger.members
    out: list[Relation] = []
    for total, parts in ledger.constraints[: ledger.explicit]:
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
            relation[p] = (relation.get(p, 0) - 1) % PRIME
        out.append({k: v for k, v in relation.items() if v})
    return out


def identities(trace: Trace, universe: Mapping[str, frozenset[int]]) -> list[Relation]:
    groups: dict[tuple[frozenset[int], frozenset[int]], list[str]] = {}
    for key, rows in trace.ledger.members.items():
        groups.setdefault((rows, universe.get(key, frozenset())), []).append(key)
    out: list[Relation] = []
    for keys in groups.values():
        keys.sort(reverse=True)
        out.extend({keys[i]: 1, keys[i + 1]: PRIME - 1} for i in range(len(keys) - 1))
    return out


def counter_relations(trace: Trace, snapshot: Snapshot) -> list[Relation]:
    cells = trace.ledger.cells
    versions = sorted({row.instrument_version for row in snapshot.rows})
    out: list[Relation] = []

    def rel(total: str, parts: Iterable[str]) -> None:
        members = [p for p in parts if p in cells]
        if total in cells and members:
            if cells[total] != sum(cells[p] for p in members):
                raise Leak(f"invariante de contadores falso: {total}")
            relation: Relation = {total: 1}
            for p in members:
                relation[p] = (relation.get(p, 0) - 1) % PRIME
            out.append(relation)

    tags = {
        k.split("|")[1] + ("|" + k.split("|")[2] if k.count("|") == 3 else "")
        for k in cells
        if k.startswith("cnt|")
    }
    for tag in sorted(tags):
        rel(f"cnt|{tag}|total", [f"cnt|{tag}|{v}" for v in (*versions, "residual")])
    channels = sorted({k.split("|")[2] for k in cells if k.startswith("cnt|CNT-01c|")})
    for col, n_key in [*((v, f"M01a={v}|n") for v in versions), ("total", "all|n")]:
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
        row = {k: v for k, v in relation.items() if k in unknown}
        for col in sorted((c for c in row if c in pivots), reverse=True):
            factor = row.get(col, 0)
            if factor:
                for c, v in pivots[col].items():
                    row[c] = (row.get(c, 0) - factor * v) % PRIME
                row = {c: v for c, v in row.items() if v}
        if not row:
            continue
        pivot = max(row)  # the engine takes the smallest key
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


def check(trace: Trace, snapshot: Snapshot) -> dict[str, int]:
    """Raise Leak if the published document discloses a hidden cell; return a summary."""
    shown = visible_values(trace)
    secret = secret_cells(trace)
    exposed = secret & set(shown)
    if exposed:
        raise Leak(f"celdas secretas mostradas: {sorted(exposed)[:6]}")
    hidden = set(trace.ledger.cells) - set(shown)
    explicit = explicit_relations(trace) + counter_relations(trace, snapshot)
    universe = definitional_rows(snapshot)
    structural = {
        key
        for key, rows in trace.ledger.members.items()
        if not rows and not universe.get(key)
    }
    full = explicit + identities(trace, universe)
    leaks = fixed(explicit, hidden) & secret
    if leaks:
        raise Leak(f"recuperables con las relaciones explícitas: {sorted(leaks)[:6]}")
    leaks = (fixed(full, hidden) & secret) - structural
    if leaks:
        raise Leak(f"recuperables con las identidades: {sorted(leaks)[:6]}")
    alone = fixed(full, set(trace.ledger.cells))
    if alone - structural:
        raise Leak(f"fijadas por las relaciones sin ser ceros por definición: {sorted(alone)[:6]}")
    if trace.result.a_priori - structural:
        raise Leak("el motor exceptúa celdas que no son ceros por definición")
    return {
        "visibles": len(shown),
        "secretas": len(secret),
        "ceros_por_definicion": len(structural),
        "fijadas_sin_publicar": len(alone),
    }


def variants(base: Snapshot) -> dict[str, Snapshot]:
    version = base.rows[0].instrument_version
    rows = len(base.rows)

    def counters(
        *extra: CounterValue, saved: int, opened: Sequence[CounterValue] = ()
    ) -> tuple[CounterValue, ...]:
        kept = [c for c in base.counters if c.code not in {"CNT-06", *(o.code for o in opened)}]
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


def main() -> None:
    base = reference_snapshot(reference_records())
    for name, snap in variants(base).items():
        trace = traced(snap)
        summary = check(trace, snap)
        print(f"{name}: sin fugas; {summary}")
    print("Verificador independiente de divulgación: conforme.")


if __name__ == "__main__":
    try:
        main()
    except Leak as error:
        print(f"FUGA: {error}")
        sys.exit(1)
