"""Transformation T of the MNE-08 reference batch into a HER-05 lot (S0 v0.4 §9.2, B-06).

Without a database it checks, row by row, that the HER-05 path (N1 to N3) reproduces the
verdicts of the untouched MNE-08 oracle except for the declared divergences DV-01 to DV-13,
and prints the digest of the transformed file. With ``--out`` it also writes the lot and its
manifest into a new directory. Synthetic data only; MNE-08 is not modified.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import sys
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

_HERE = Path(__file__).resolve()
# From the repository; inside the test image both trees come from PYTHONPATH instead.
if not TYPE_CHECKING and len(_HERE.parents) > 2 and (_HERE.parents[2] / "apps/api/src").is_dir():
    ROOT = _HERE.parents[2]
    sys.path[:0] = [str(ROOT / "apps/api/src"), str(ROOT / "research/mnemosyne")]

from mnemosyne_synth.catalog import syn_cat_v1 as oracle_catalog  # noqa: E402
from mnemosyne_synth.generator import GENERATOR_VERSION, ImportLedger, generate, to_csv  # noqa: E402
from mnemosyne_synth.generator import import_batch as oracle_import  # noqa: E402
from mnemosyne_synth.instrument import default_registry as oracle_registry  # noqa: E402

from themis.research.domain.instrument import (  # noqa: E402
    INSTRUMENT_VERSION,
    ITEM_BY_VAR,
    VARIABLES,
    Item,
    VersionEntry,
    default_registry,
)
from themis.research.intake.manifest import build_manifest, read_manifest, verify_file  # noqa: E402
from themis.research.intake.parser import expected_columns, parse_structure  # noqa: E402
from themis.research.intake.validation import validate_content  # noqa: E402

SEED, SESSIONS = 20261216, 500
GOLDEN_RECORDS = "276e217c224fcaf1b492d7808aca4cd9e437f35876fca198de50f04e0330aa49"
EXPECTED_GENERATOR = "SYN-GEN-MNE08-v0.2.0"
# Golden digest of the transformed HER-05 file (S0 v0.4 §9.2, point 5), fixed in 024-D.6 with
# Python 3.13.17; it must be reproduced unchanged in 3.12 and in the 3.13 test image.
HER05_GOLDEN = "9bffd2912a92d9e1590d29cd27700ce27a746b1d595beadd60ea102fc2d9b8b9"
CAMPAIGN, BATCH = "SYN-CAMP-REF-H05", "SYN-BATCH-REF-01"
COLUMNS = list(expected_columns(VARIABLES))


@dataclass(frozen=True)
class PortedVersion:
    """The ported S0 v0.2 definition, standing in for the anchored version offline."""

    code: str
    items: Mapping[str, Item]
    entry: VersionEntry
    consent_placeholder: str


def ported_version() -> PortedVersion:
    entry = default_registry()[INSTRUMENT_VERSION]
    return PortedVersion(INSTRUMENT_VERSION, ITEM_BY_VAR, entry, sorted(entry.consent_versions)[0])


def transform(records: Sequence[Mapping[str, object]]) -> bytes:
    """T, step 3: drop K01, add consent_affirmed = yes, join V13 with +, keep order."""
    buffer = io.StringIO(newline="")
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(COLUMNS)
    for record in records:
        row = {**record, "consent_affirmed": "yes"}
        writer.writerow(
            ["+".join(v) if isinstance(v, (tuple, list)) else v for v in (row[c] for c in COLUMNS)]
        )
    return buffer.getvalue().encode("utf-8")


def reference_records() -> list[dict[str, object]]:
    data = generate(SEED, SESSIONS, oracle_catalog())
    if GENERATOR_VERSION != EXPECTED_GENERATOR or data.manifest["records_sha256"] != GOLDEN_RECORDS:
        raise SystemExit("La huella de oro del generador MNE-08 no coincide; se detiene")
    return data.records


def reference_lot(records: Sequence[Mapping[str, object]]) -> tuple[bytes, bytes]:
    data = transform(records)
    manifest = build_manifest(
        data,
        campaign=CAMPAIGN,
        batch_code=BATCH,
        instrument_version=INSTRUMENT_VERSION,
        columns=COLUMNS,
    )
    return manifest, data


def her05_verdicts(manifest_bytes: bytes, data: bytes) -> tuple[bool, list[tuple[int, str]]]:
    manifest = read_manifest(manifest_bytes, campaign=CAMPAIGN)
    verify_file(manifest, data)
    parsed = parse_structure(data, manifest, VARIABLES)
    verdict = validate_content(parsed, manifest, ported_version())
    return verdict.ok, [(e.position or 0, e.rule) for e in verdict.errors]


def oracle_verdicts(
    records: Sequence[Mapping[str, object]],
) -> tuple[int, int, list[tuple[int, str]]]:
    result = oracle_import(to_csv(records), oracle_catalog(), oracle_registry(), ImportLedger())
    return len(result.accepted), len(result.duplicates), list(result.rejected)


def check() -> dict[str, object]:
    records = reference_records()
    manifest, data = reference_lot(records)
    accepted, duplicates, rejected = oracle_verdicts(records)
    ok, errors = her05_verdicts(manifest, data)
    distinct = len({r["K02"] for r in records})
    summary: dict[str, object] = {
        "records": len(records),
        "distinct_k02": distinct,
        "oracle": {"accepted": accepted, "duplicates": duplicates, "rejected": rejected},
        "her05": {"content_ok": ok, "errors": errors},
        "expected_decision": {
            "declared_rows": len(records),
            "admitted_rows": distinct,
            "duplicate_rows": len(records) - distinct,
        },
        "file_bytes": len(data),
        "file_sha256": hashlib.sha256(data).hexdigest(),
    }
    # Equivalence on the reference batch: every oracle row valid, the lot valid (DV-01 aside).
    if rejected or not ok or accepted != distinct or duplicates != len(records) - distinct:
        raise SystemExit("La transformación T no reproduce los veredictos del oráculo")
    if summary["file_sha256"] != HER05_GOLDEN:
        raise SystemExit("La huella de oro del lote HER-05 no coincide")
    # Row mutations: same (position, rule) in the oracle and in HER-05, lot rejected (DV-01).
    mutations: list[dict[str, object]] = []
    for field, value in (("V05", "maybe"), ("V03", "act_g99"), ("V13", "none+ss_contribution")):
        mutated = [dict(r) for r in records]
        mutated[0][field] = tuple(value.split("+")) if field == "V13" else value
        _, _, oracle_rows = oracle_verdicts(mutated)
        lot_manifest, lot_data = reference_lot(mutated)
        lot_ok, lot_errors = her05_verdicts(lot_manifest, lot_data)
        ported = [(position, rule.removeprefix("E-07 ")) for position, rule in lot_errors]
        if lot_ok or oracle_rows[:1] != ported[:1]:
            raise SystemExit(f"Mutación {field} sin equivalencia por fila")
        mutations.append({"field": field, "oracle": oracle_rows[:1], "her05": lot_errors[:1]})
    summary["mutations"] = mutations
    return summary


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, help="new directory for the lot and its manifest")
    args = parser.parse_args()
    summary = check()
    if args.out is not None:
        args.out.mkdir(parents=False, exist_ok=False)
        manifest, data = reference_lot(reference_records())
        (args.out / "reference.csv").write_bytes(data)
        (args.out / "reference.json").write_bytes(manifest)
    print(json.dumps(summary, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
