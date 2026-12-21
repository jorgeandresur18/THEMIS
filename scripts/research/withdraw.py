"""Local MNE-11 command: apply the requested synthetic withdrawals (ADR-0026, ADR-0021 §8.3).

Runs only in the disposable scientific profile, as research_operator, in the one-shot service
``research-withdraw``, the only one that mounts the journal volume besides its helper. For
each requested withdrawal: intent in the journal (synchronised), deletion in one database
transaction, ``applied`` in the journal. Pending intents of an interrupted run are reconciled
first. It prints counts only, never digests or codes. Exit status: 0 done; 1 stopped.
"""

from __future__ import annotations

import argparse
import os
from pathlib import Path

from themis.research.lifecycle.journal import InvalidJournal
from themis.research.storage.postgres import ResearchStorageError
from themis.research.withdrawal.journal_file import DEFAULT_PATH, FileJournal
from themis.research.withdrawal.postgres import PostgresWithdrawals
from themis.research.withdrawal.service import process


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--environment", required=True)
    parser.add_argument("--journal", type=Path, default=DEFAULT_PATH)
    args = parser.parse_args()
    if os.environ.get("RESEARCH_WITHDRAW_MODE") != "synthetic_test":
        parser.exit(1, "Retiro no autorizado para el perfil científico\n")
    database: PostgresWithdrawals | None = None
    try:
        database = PostgresWithdrawals.disposable(os.environ["RESEARCH_DB_OPERATOR_PASSWORD"])
        report = process(database, FileJournal(args.journal, environment=args.environment))
    except (KeyError, InvalidJournal, ResearchStorageError):
        parser.exit(1, "Retiro detenido: las intenciones pendientes se reconcilian al repetir\n")
    finally:
        if database is not None:
            database.close()
    print(f"reconciliados={report.reconciled} aplicados={report.applied} ausentes={report.absent}")


if __name__ == "__main__":
    main()
