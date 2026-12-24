"""Forbidden-pattern scan of scientific cluster logs (ADR-0021 AC-18, test 10; AC22-03).

Reads log text from standard input, for example::

    docker logs themis-research-test-research-db-1 2>&1 | python -B scripts/research/scan_logs.py

Exits with status 1 and prints only the pattern names and counts, never the matched text.
Synthetic data only.
"""

from __future__ import annotations

import re
import sys

PATTERNS = {
    "synthetic code or key (SYN-…)": re.compile(r"SYN-[A-Za-z0-9]"),
    "hex digest or payload": re.compile(r"[0-9a-fA-F]{32}"),
    "bytea literal": re.compile(r"\\x[0-9a-fA-F]{4}"),
    "row or key detail": re.compile(r"DETAIL:|Failing row contains|Key \("),
    "statement or query text": re.compile(
        r"STATEMENT:|QUERY:|\bLOG:\s+(statement|execute|duration)"
    ),
    "bound parameter": re.compile(r"parameters?: \$\d|parameter \$\d+ = '[^.]"),
    "answers payload": re.compile(r'"V\d{2}[A-Za-z0-9_]*"\s*:'),
    # HER-05 (N23-06): batch row envelopes and synthetic identifying-column fixtures.
    "batch row payload": re.compile(r'"(k02_digest|consent_affirmed|consent_version)"\s*:'),
    "identifying column fixture": re.compile(r"\b(ruc|cedula|nombre)\b", re.IGNORECASE),
    # HER-10b (AC28-22): UED identifiers and synthetic organisation names.
    "UED identifier": re.compile(r"SYN[0-9]{10}"),
    "synthetic organisation name": re.compile(r"SINT[EÉ]TIC", re.IGNORECASE),
}


def main() -> None:
    hits = dict.fromkeys(PATTERNS, 0)
    lines = 0
    for line in sys.stdin:
        lines += 1
        for name, pattern in PATTERNS.items():
            if pattern.search(line):
                hits[name] += 1
    found = {name: count for name, count in hits.items() if count}
    print(f"scanned_lines={lines}")
    for name, count in found.items():
        print(f"FORBIDDEN {name}: {count}")
    if lines == 0 or found:
        sys.exit(1)
    print("no forbidden patterns")


if __name__ == "__main__":
    main()
