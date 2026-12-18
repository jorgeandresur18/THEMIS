"""Oracle for the isolated S0 form prototype (PROMPT 024-D.8).

Reads a JSON array of synthetic records produced by apps/web/app/research-prototype/flow.ts
(stdin or a file path) and validates every record with the backend validator
themis.research.domain.rules.validate_record. The prototype never validates on its own; this
script only checks that what the form would send is admissible by the existing backend rules.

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
    CONSENT_VERSION,
    PINNED_FINGERPRINT,
    default_registry,
    spec_fingerprint,
)
from themis.research.domain.rules import Rejection, validate_record  # noqa: E402


def main() -> int:
    raw = Path(sys.argv[1]).read_text(encoding="utf-8") if len(sys.argv) > 1 else sys.stdin.read()
    records = json.loads(raw)
    if spec_fingerprint() != PINNED_FINGERPRINT:
        print("backend instrument does not match its pinned fingerprint", file=sys.stderr)
        return 2
    catalog = syn_cat_v1()
    registry = default_registry()
    current = frozenset({CONSENT_VERSION})
    failures = 0
    for index, record in enumerate(records):
        try:
            validate_record(record, catalog, registry, current_consent=current)
        except Rejection as exc:
            failures += 1
            # Rule and detail only: records are synthetic codes, never real answers.
            print(f"record {index}: {exc.rule}: {exc.detail}", file=sys.stderr)
    print(json.dumps({"checked": len(records), "rejected": failures}))
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
