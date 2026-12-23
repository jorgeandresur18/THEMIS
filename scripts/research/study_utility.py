"""E0.2 (024-F.1): statistical utility of the S0 analysis by pilot size, with and without canton.

Synthetic data only (MNE-08 generator, ``SYN`` identifiers); no database, network or
persistence besides the optional ``--out`` directory. It does not change the engine, its
thresholds, the fail-closed rule or ``MAX_AUDIT_WORK``: it measures what the engine of
MNE-09 to MNE-11 publishes for 300, 400 and 500 valid synthetic responses (nested prefixes of
one generated campaign), and re-checks every document with the independent disclosure checker
(``check_disclosure.single``), so a leak stops the study with exit code 1.

"Without canton" is an approximation of an instrument without V16: every substantive canton
of V16 is replaced by PNR (nobody reports a canton); skips and other states are kept. The
instrument, the catalogue and the rules are not modified.

Usage (repository root): python -B scripts/research/study_utility.py [--out DIR] [--sizes ...]
Progress goes to stderr with the elapsed seconds; the summary is printed as JSON.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import TYPE_CHECKING, Any

_HERE = Path(__file__).resolve()
if not TYPE_CHECKING and len(_HERE.parents) > 2 and (_HERE.parents[2] / "apps/api/src").is_dir():
    ROOT = _HERE.parents[2]
    sys.path[:0] = [str(ROOT / "apps/api/src"), str(ROOT / "research/mnemosyne"), str(_HERE.parent)]

from check_analysis import reference_snapshot  # noqa: E402
from check_disclosure import Leak, check, single  # noqa: E402
from mnemosyne_synth.catalog import syn_cat_v1 as oracle_catalog  # noqa: E402
from mnemosyne_synth.generator import generate  # noqa: E402

from themis.research.analysis.report import (  # noqa: E402
    NOT_CALCULABLE,
    SUPPRESSED,
    AnalysisError,
    Trace,
    analyse_traced,
)
from themis.research.domain.instrument import ITEM_BY_VAR  # noqa: E402

SEED = 20261216  # the MNE-08 seed; more sessions so that 500 responses exist
SESSIONS = 640
SIZES = (300, 400, 500)
FP: dict[str, Any] = {"protocol_fingerprint": "0" * 64, "preregistration_fingerprint": "1" * 64}
_START = time.perf_counter()


def progress(message: str) -> None:
    print(f"  [{time.perf_counter() - _START:7.1f} s] {message}", file=sys.stderr, flush=True)


def without_canton(records: Sequence[Mapping[str, object]]) -> list[dict[str, object]]:
    states = ITEM_BY_VAR["V16"].states
    return [{**r, "V16": "PNR"} if str(r["V16"]) not in states else dict(r) for r in records]


def _at(document: Any, path: Sequence[object]) -> Any:
    node = document
    for step in path:
        node = node[step]
    return node


def metrics(trace: Trace) -> dict[str, Any]:
    document = json.loads(trace.report.document)
    counts = {"publicadas": 0, "suprimidas": 0}
    ratios = {"publicadas": 0, "suprimidas": 0, "no_calculables": 0}
    principal = {"publicadas": 0, "total": 0}
    by_table: dict[str, dict[str, int]] = {}
    for path, _key, den in trace.positions:
        value = _at(document, path)
        table = "declaraciones"
        if path[0] == "tablas":
            entry = document["tablas"][path[1]]
            table = str(entry.get("id") or entry.get("tabla") or path[1])
        slot = by_table.setdefault(table, {"publicadas": 0, "suprimidas": 0})
        if den is None:
            shown = value != SUPPRESSED
            counts["publicadas" if shown else "suprimidas"] += 1
        else:
            shown = isinstance(value, dict)
            if value == NOT_CALCULABLE:
                ratios["no_calculables"] += 1
            else:
                ratios["publicadas" if shown else "suprimidas"] += 1
            if "principal" in path:
                principal["total"] += 1
                principal["publicadas"] += shown
        slot["publicadas" if shown else "suprimidas"] += 1
    n_val = document["declaraciones"].get("tamano_N_val")
    tables_complete = sum(1 for s in by_table.values() if s["suprimidas"] == 0)
    return {
        "cifras": counts,
        "proporciones": ratios,
        "principales": principal,
        "N_val_publicado": n_val if isinstance(n_val, int) else None,
        "tablas": len(by_table),
        "tablas_sin_supresion": tables_complete,
        "por_tabla": by_table,
        "documento_sha256": hashlib.sha256(trace.report.document).hexdigest(),
    }


def run(name: str, records: Sequence[Mapping[str, object]]) -> dict[str, Any]:
    snapshot = reference_snapshot([dict(r) for r in records])
    progress(f"{name}: análisis de {len(records)} respuestas")
    started = time.perf_counter()
    try:
        trace = analyse_traced(snapshot, **FP)
    except AnalysisError as error:  # fail closed: nothing is published, nothing leaks
        progress(f"{name}: el motor no publica nada ({error})")
        return {
            "escenario": name,
            "respuestas": len(records),
            "publicado": False,
            "motivo": str(error),
            "segundos_analisis": time.perf_counter() - started,
        }
    analysis_seconds = time.perf_counter() - started
    progress(f"{name}: verificación independiente")
    started = time.perf_counter()
    summary = check(single(trace, snapshot), trace)
    check_seconds = time.perf_counter() - started
    progress(f"{name}: sin fugas")
    return {
        "escenario": name,
        "respuestas": len(records),
        "publicado": True,
        "segundos_analisis": round(analysis_seconds, 1),
        "segundos_verificacion": round(check_seconds, 1),
        "verificador": summary,
        **metrics(trace),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path)
    parser.add_argument("--sizes", type=int, nargs="*", default=list(SIZES))
    args = parser.parse_args()
    data = generate(SEED, SESSIONS, oracle_catalog())
    records = list(data.records)
    if len(records) < max(args.sizes):
        raise SystemExit(f"el generador produjo {len(records)} respuestas; faltan sesiones")
    progress(f"generadas {len(records)} respuestas sintéticas ({SESSIONS} sesiones)")
    results = []
    try:
        for size in args.sizes:
            subset = records[:size]
            results.append(run(f"{size} con cantón", subset))
            results.append(run(f"{size} sin cantón", without_canton(subset)))
    except Leak as error:
        print(f"FUGA: {error}")
        return 1
    output = {
        "semilla": SEED,
        "sesiones": SESSIONS,
        "generador_sha256": data.manifest["records_sha256"],
        "resultados": results,
    }
    text = json.dumps(output, ensure_ascii=False, indent=2, sort_keys=True)
    if args.out:
        args.out.mkdir(parents=True, exist_ok=False)
        (args.out / "utility.json").write_text(text + "\n", encoding="utf-8")
    print(text)
    progress("fin")
    return 0


if __name__ == "__main__":
    sys.exit(main())
