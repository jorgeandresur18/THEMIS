"""Operator CLI for test-only logical backup and isolated restoration."""

from __future__ import annotations

import argparse
import json
import os
from dataclasses import asdict
from pathlib import Path

from themis.research.lifecycle.pg_archive import restore_logical_backup, write_logical_backup
from themis.research.lifecycle.restore import BackupManifest, InvalidBackup

HERE = Path(__file__).resolve().parent
COMPOSE = (
    "docker", "compose", "-f", str(HERE / "compose.yaml"),
    "-f", str(HERE / "compose.restore.yaml"),
)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--environment", required=True)
    parser.add_argument("--journal", required=True, type=Path)
    parser.add_argument("--dump", required=True, type=Path)
    parser.add_argument("--manifest", required=True, type=Path)
    subcommands = parser.add_subparsers(dest="action", required=True)
    subcommands.add_parser("backup")
    subcommands.add_parser("restore").add_argument("--journal-head", required=True)
    args = parser.parse_args()
    if os.environ.get("RESEARCH_ARCHIVE_MODE") != "synthetic_test":
        parser.exit(1, "Operación de archivo no autorizada para el perfil científico\n")
    try:
        if args.action == "backup":
            if args.manifest.exists():
                raise InvalidBackup("El manifiesto de salida ya existe")
            manifest = write_logical_backup(
                COMPOSE, args.dump, args.journal, environment=args.environment
            )
            with args.manifest.open("x", encoding="utf-8") as output:
                json.dump(asdict(manifest), output, indent=2)
                output.write("\n")
        else:
            raw = json.loads(args.manifest.read_text(encoding="utf-8"))
            restore_logical_backup(
                COMPOSE, args.dump, args.journal, BackupManifest(**raw),
                environment=args.environment, expected_journal_head=args.journal_head,
            )
    except (TypeError, OSError, ValueError):
        parser.exit(1, "Operación de archivo detenida: no se habilita la restauración\n")


if __name__ == "__main__":
    main()
