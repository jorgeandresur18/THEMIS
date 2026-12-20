"""MNE-09: contrast the analysis engine with the untouched MNE-08 oracles (ADR-0024).

Runs on the golden reference dataset of MNE-08 (seed 20261216, 433 synthetic responses):
denominators, E1-E4, SA-03, CD-1 to CD-5, V05 x X contingencies, HE-4 and TS-10 against
``mnemosyne_synth.analysis``; then byte-for-byte reproducibility and the exact disclosure
audit. Synthetic data only; no database, no network. Exit code 0 only if everything holds.
"""

from __future__ import annotations

import hashlib
import json
import sys
from collections.abc import Mapping
from pathlib import Path
from typing import TYPE_CHECKING

_HERE = Path(__file__).resolve()
if not TYPE_CHECKING and len(_HERE.parents) > 2 and (_HERE.parents[2] / "apps/api/src").is_dir():
    ROOT = _HERE.parents[2]
    sys.path[:0] = [str(ROOT / "apps/api/src"), str(ROOT / "research/mnemosyne"), str(_HERE.parent)]

from build_reference_batch import reference_records  # noqa: E402
from mnemosyne_synth import analysis as oracle  # noqa: E402
from mnemosyne_synth.catalog import syn_cat_v1 as oracle_catalog  # noqa: E402

from themis.research.analysis.disclosure import Ledger, determined, suppress  # noqa: E402
from themis.research.analysis.report import (  # noqa: E402
    analyse,
    build_tables,
    definitional_rows,
)
from themis.research.analysis.snapshot import (  # noqa: E402
    CounterValue,
    Snapshot,
    SnapshotRow,
    VersionRef,
    ordered_rows,
)
from themis.research.analysis.tables import FACTUAL_HE4, LEGAL_HE4, NONSUBSTANTIVE  # noqa: E402
from themis.research.domain.catalog import syn_cat_v1  # noqa: E402
from themis.research.domain.instrument import INSTRUMENT_VERSION, ITEM_BY_VAR  # noqa: E402
from themis.research.domain.inventory import scientific_inventory  # noqa: E402

HE4_NAMES = {
    "coherent": "coherente",
    "not_coherent": "no_coherente",
    "mixed": "mixto",
    "no_evaluable": "no_evaluable",
}
TECHNICAL = ("K01", "K02", "M01a", "M01b")


class Mismatch(AssertionError):
    pass


def expect(what: str, ours: object, theirs: object) -> None:
    if ours != theirs:
        raise Mismatch(f"{what}: motor {ours!r} != oráculo {theirs!r}")


def reference_snapshot(records: list[dict[str, object]]) -> Snapshot:
    versions = tuple(
        VersionRef(a.code, a.kind, a.algorithm, a.digest, a.payload) for a in scientific_inventory()
    )
    rows = tuple(
        SnapshotRow(
            hashlib.sha256(b"SYN-SALT-check" + str(r["K01"]).encode()).hexdigest(),
            str(r["M01a"]),
            str(r["M01b"]),
            {k: v for k, v in r.items() if k not in TECHNICAL},
        )
        for r in records
    )
    counters = (
        CounterValue("CNT-01", INSTRUMENT_VERSION, None, 500),
        CounterValue("CNT-01c", INSTRUMENT_VERSION, "CH-01", 500),
        CounterValue("CNT-02", INSTRUMENT_VERSION, None, 470),
        CounterValue("CNT-06", INSTRUMENT_VERSION, None, len(rows)),
    )
    return Snapshot(
        "SYN-SNAP-check",
        "SYN-CAMP-check",
        "closed",
        "2026-12-01",
        "2026-12-31",
        "2026-12-19",
        versions,
        rows,
        counters,
    )


def main() -> None:
    records = reference_records()
    expect("respuestas de referencia", len(records), 433)
    snap = reference_snapshot(records)
    ledger = Ledger()
    analysed = [{**r.answers, "M01a": r.instrument_version} for r in ordered_rows(snap)]
    build_tables(ledger, analysed, snap, syn_cat_v1(), definitional_rows(snap))
    cells: Mapping[str, int] = ledger.cells
    checks = 0

    for var, item in ITEM_BY_VAR.items():
        d = oracle.denominators(records, var)
        expect(f"{var} N_val", cells["all|n"], d.N_val)
        expect(f"{var} N_apl", cells[f"all|{var}|N_apl"], d.N_apl)
        expect(f"{var} N_sus", cells[f"all|{var}|N_sus"], d.N_sus)
        marginal = oracle.marginal(records, var)
        for state in ("NS", "PNR", "OM", "AB", "NA", "SE"):
            if state in item.states:
                expect(f"{var} {state}", cells[f"all|{var}|{state}"], marginal[state])
        if not item.territorial and not item.multi:
            for code in item.codes:
                expect(f"{var}={code}", cells[f"all|{var}|{code}"], marginal[code])
        if item.multi:
            for code in item.codes:
                chosen = sum(
                    1 for r in records if isinstance(r[var], (list, tuple)) and code in r[var]
                )
                expect(f"{var}∋{code}", cells[f"all|{var}|{code}"], chosen)
        checks += 1

    for var, positive in (("V05", "no"), ("V06a", "no"), ("V06b", "after_start"), ("V06c", "yes")):
        rate = oracle.outcome_rate(records, var, positive)
        expect(f"{var} positivo", cells[f"all|{var}|{positive}"], rate["positive"])
        low, high = oracle.sa03_bounds(records, var, positive)
        upper = cells[f"all|{var}|{positive}+unk"]
        base = cells[f"all|{var}|N_apl"]
        expect(
            f"{var} SA-03", (cells[f"all|{var}|{positive}"], upper, base), _terms(low, high, base)
        )
        checks += 2

    for name in ("CD1", "CD2", "CD3", "CD4", "CD5"):
        summary = oracle.configuration(records, oracle_catalog(), name)
        ours = tuple(cells[f"all|{name}|{s}"] for s in ("V", "F", "I", "NAp"))
        expect(name, ours, (summary.V, summary.F, summary.IND, summary.NAp))
        if name == "CD2":
            expect("CD2 JV", cells["all|CD2|JV"], summary.JV)
        checks += 1

    for x in ("V04", "V03", "V08", "V09", "V12"):
        table = oracle.contingency_e1(records, x)
        note = table.pop("nota")
        assert isinstance(note, dict)
        for label, rate in table.items():
            assert isinstance(rate, dict)
            scope = f"{x}={label}|V05"
            expect(
                f"V05×{x}={label}",
                (cells[f"{scope}|no"], cells[f"{scope}|N_apl"], cells[f"{scope}|N_sus"]),
                (rate["positive"], rate["N_apl"], rate["N_sus"]),
            )
        for state, count in note.items():
            expect(f"nota {x}={state}", cells[f"{x}={state}|n"], count)
        if NONSUBSTANTIVE in table:
            checks += 1
        checks += 1

    legal = [*LEGAL_HE4, *sorted(v for v in ITEM_BY_VAR if v.startswith("V14"))]
    theirs = oracle.he4_state(
        oracle.he4_inputs(records, legal), oracle.he4_inputs(records, FACTUAL_HE4)
    )
    report = analyse(snap, protocol_fingerprint="0" * 64, preregistration_fingerprint="1" * 64)
    document = json.loads(report.document)
    t11 = next(t for t in document["tablas"] if t["id"] == "T-11")
    expect("HE-4", t11["valores"]["HE-4"], HE4_NAMES[theirs])
    checks += 1

    # TS-10: wherever the oracle sees primary suppression among cantons of a province, the
    # engine never publishes the child table (T-13 is all-or-nothing): stronger than TS-10.
    result = suppress(ledger)
    t13 = next(t for t in document["tablas"] if t["id"] == "T-13")
    for province in sorted(syn_cat_v1().region_mapping):
        children = {
            key.split("=", 1)[1].split("|")[0]: n
            for key, n in cells.items()
            if key.startswith(f"T13:V16={province}-C") and key.endswith("|V05|N_apl")
        }
        if oracle.check_child_table(children).primary:
            expect(f"TS-10 {province}", t13["estado"], "omitida")
    checks += 1

    # Consistency of the engine's own audit; the independent audit is check_disclosure.py.
    # MNE-10: cells never shown are unknowns too; constants (structural zeros) are published.
    hidden = result.suppressed | ledger.hidden
    protected = result.suppressed | ledger.guarded
    expect(
        "auditoría lineal (relaciones explícitas)",
        determined(ledger, hidden, explicit_only=True) & protected,
        frozenset(),
    )
    expect(
        "auditoría lineal (con identidades)", determined(ledger, hidden) & protected, frozenset()
    )
    expect(
        "INT-1 en las celdas primarias",
        sorted(key for key in result.primary if not result.intervals[key].wide(ledger.k)),
        [],
    )
    again = analyse(snap, protocol_fingerprint="0" * 64, preregistration_fingerprint="1" * 64)
    expect("reproducibilidad JSON", again.document, report.document)
    expect("reproducibilidad Markdown", again.markdown, report.markdown)
    checks += 2
    print(
        f"MNE-09 conforme con los oráculos de MNE-08: {checks} grupos de comprobaciones; "
        f"JSON {report.document_fingerprint}; Markdown {report.markdown_fingerprint}; "
        f"instantánea {report.snapshot_fingerprint}"
    )


def _terms(low: object, high: object, base: int) -> tuple[int, int, int]:
    from fractions import Fraction

    assert isinstance(low, Fraction) and isinstance(high, Fraction)
    return int(low * base), int(high * base), base


if __name__ == "__main__":
    main()
