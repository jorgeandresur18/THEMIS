"""Operator command of the scientific profile (027): review signals and time-based purges.

Runs only in the disposable scientific profile, as research_operator, in the one-shot service
``research-operate`` (scripts/research/compose.archive.yaml, profile ``operate``):

- ``review``: reads the aggregated window lines of the API (``research_window``) from standard
  input, adds the database signal of unknown withdrawal codes and applies the PP-10 thresholds
  U1 to U8 (R-E2-1). It prints a record for the CP-12 approver: the SHA-256 of the input, the
  windows read and each signal. A signal asks a person to look; nothing is paused or excluded.
- ``purge-failures``: deletes hourly counts of unknown codes older than one day (R-E2-2).
- ``close-withdrawals``: at the end of a campaign's withdrawal term (D-24), deletes the code
  digests of that closed campaign; refused while a requested withdrawal is pending.

Prints counts, dates and thresholds only: never codes, digests, keys or answers.
Exit status: 0 done (signals included); 1 stopped.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from datetime import UTC, datetime

from themis.research.admission.review import evaluate
from themis.research.domain.profile import profile_for_mode
from themis.research.storage.postgres import ResearchStorageError
from themis.research.withdrawal.postgres import PostgresWithdrawals


def windows(data: bytes) -> list[dict[str, object]]:
    """The ``research_window`` entries of a log, whatever prefix each line carries."""
    entries = []
    for raw in data.decode("utf-8", errors="replace").splitlines():
        start = raw.find("{")
        if start < 0:
            continue
        try:
            entry = json.loads(raw[start:])
        except ValueError:
            continue
        if isinstance(entry, dict) and entry.get("event") == "research_window":
            entries.append(entry)
    return entries


def main() -> None:
    parser = argparse.ArgumentParser()
    actions = parser.add_subparsers(dest="action", required=True)
    actions.add_parser("review")
    actions.add_parser("purge-failures")
    close = actions.add_parser("close-withdrawals")
    close.add_argument("--campaign", required=True)
    close.add_argument("--confirm-term-expired", action="store_true", required=True)
    args = parser.parse_args()
    # ADR-0033: synthetic_test, real_check or real_r1; each profile its own database.
    profile = profile_for_mode(os.environ.get("RESEARCH_OPERATE_MODE"))
    if profile is None:
        parser.exit(1, "Operación no autorizada para el perfil científico\n")
    database = PostgresWithdrawals.disposable(os.environ["RESEARCH_DB_OPERATOR_PASSWORD"], profile)
    try:
        if args.action == "review":
            data = sys.stdin.buffer.read()
            entries = windows(data)
            failures = database.failure_windows()
            signals = evaluate(entries, entries, failures)
            print(f"revisión PP-10: {datetime.now(UTC):%Y-%m-%dT%H:%MZ}")
            print(f"entrada sha256={hashlib.sha256(data).hexdigest()}")
            hours = sum(1 for e in entries if e.get("window") == "hour" and not e.get("partial"))
            days = sum(1 for e in entries if e.get("window") == "day" and not e.get("partial"))
            print(f"ventanas: horas={hours} días={days} fallos_de_código={len(failures)}")
            for signal in signals:
                print(
                    f"señal {signal.threshold} {signal.level} {signal.window} valor={signal.value}"
                )
            print(f"señales={len(signals)}")
        elif args.action == "purge-failures":
            print(f"ventanas_purgadas={database.purge_failed_attempts()}")
        else:
            print(f"códigos_eliminados={database.close_campaign(args.campaign)}")
    except (ResearchStorageError, ValueError, KeyError):
        parser.exit(1, "Operación detenida\n")
    finally:
        database.close()


if __name__ == "__main__":
    main()
