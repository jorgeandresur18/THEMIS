"""Oracle for the isolated S0 form prototype (PROMPT 024-D.8).

Reads a JSON array of synthetic records produced by apps/web/app/research-prototype/flow.ts
(stdin or a file path) and validates every record with the backend validator
themis.research.domain.rules.validate_record. The prototype never validates on its own; this
script only checks that what the form would send is admissible by the existing backend rules.
HER-10b: records of the synthetic S1 variant (M01a = SYN-INSTR-S1-v0.1) are validated with the
S1 items and their pinned fingerprint. 030: records of S1 v0.3 (RC1) are validated with the
S1 v0.3 items (035: S1 v0.4 with its own); the synthetic catalogue stands in for DPA 2026, kept in custody outside the repo.

Usage (from the repository root):
    node --test apps/web/tests/research-prototype.test.mjs   # spawns this script if Python exists
    python -B scripts/research/check_form_prototype.py records.json

Standard library only; no database, network or persistence.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "apps" / "api" / "src"))

from themis.research.domain.catalog import syn_cat_v1  # noqa: E402
from themis.research.domain.instrument import (  # noqa: E402
    CATALOG_VERSION,
    CONSENT_VERSION,
    FP_V2,
    PINNED_FINGERPRINT,
    S1_DICTIONARY_VERSION,
    S1_INSTRUMENT_VERSION,
    S1_ITEMS,
    S1_PINNED_FINGERPRINT,
    S1_V03_INSTRUMENT_VERSION,
    S1_V03_ITEMS,
    S1_V03_PINNED_FINGERPRINT,
    S1_V04_INSTRUMENT_VERSION,
    S1_V04_ITEMS,
    S1_V04_PINNED_FINGERPRINT,
    VersionEntry,
    default_registry,
    fingerprint_of,
    spec_fingerprint,
)
from themis.research.domain.rules import Rejection, validate_record  # noqa: E402


def main() -> int:
    raw = Path(sys.argv[1]).read_text(encoding="utf-8") if len(sys.argv) > 1 else sys.stdin.read()
    records = json.loads(raw)
    if spec_fingerprint() != PINNED_FINGERPRINT:
        print("backend instrument does not match its pinned fingerprint", file=sys.stderr)
        return 2
    s1 = fingerprint_of(
        S1_ITEMS,
        version=S1_INSTRUMENT_VERSION,
        catalog=CATALOG_VERSION,
        dictionary=S1_DICTIONARY_VERSION,
        algorithm=FP_V2,
    )
    if s1 != S1_PINNED_FINGERPRINT:
        print("backend S1 instrument does not match its pinned fingerprint", file=sys.stderr)
        return 2
    catalog = syn_cat_v1()
    current = frozenset({CONSENT_VERSION})
    registry = {
        **default_registry(),
        S1_INSTRUMENT_VERSION: VersionEntry(
            S1_INSTRUMENT_VERSION, current, CATALOG_VERSION, S1_PINNED_FINGERPRINT, FP_V2
        ),
        S1_V03_INSTRUMENT_VERSION: VersionEntry(
            S1_V03_INSTRUMENT_VERSION, current, CATALOG_VERSION, S1_V03_PINNED_FINGERPRINT, FP_V2
        ),
        S1_V04_INSTRUMENT_VERSION: VersionEntry(
            S1_V04_INSTRUMENT_VERSION, current, CATALOG_VERSION, S1_V04_PINNED_FINGERPRINT, FP_V2
        ),
    }
    s1_items = {item.variable: item for item in S1_ITEMS}
    v03_items = {item.variable: item for item in S1_V03_ITEMS}
    v04_items = {item.variable: item for item in S1_V04_ITEMS}
    failures = 0
    for index, record in enumerate(records):
        version = record.get("M01a")
        items = (
            s1_items
            if version == S1_INSTRUMENT_VERSION
            else v03_items
            if version == S1_V03_INSTRUMENT_VERSION
            else v04_items
            if version == S1_V04_INSTRUMENT_VERSION
            else None
        )
        try:
            validate_record(record, catalog, registry, current_consent=current, items=items)
        except Rejection as exc:
            failures += 1
            # Rule and detail only: records are synthetic codes, never real answers.
            print(f"record {index}: {exc.rule}: {exc.detail}", file=sys.stderr)
    print(json.dumps({"checked": len(records), "rejected": failures}))
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
