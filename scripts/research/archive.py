"""Operator CLI for test-only logical backup and isolated restoration (ADR-0021 §8.4).

Evidence lives only in the external volumes of scripts/research/compose.archive.yaml:
the journal in research-lifecycle-data and dumps/manifests in research-backup. Their names
are parameters (O-1); the defaults are the HER-04 names.
"""

from __future__ import annotations

import argparse
import os
import re

from themis.research.domain.profile import profile_for_mode
from themis.research.lifecycle.pg_archive import (
    BACKUP_VOLUME,
    LIFECYCLE_VOLUME,
    EvidenceVolumes,
    append_test_intent,
    initialize_evidence,
    restore_logical_backup,
    write_logical_backup,
)
from themis.research.lifecycle.restore import InvalidBackup

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = re.compile(r"themis-research-[a-z0-9-]{1,40}", re.ASCII)


def _compose(project: str, overlay: str) -> tuple[str, ...]:
    if not PROJECT.fullmatch(project):
        raise InvalidBackup("Proyecto científico no válido")
    return (
        "docker",
        "compose",
        "--project-name",
        project,
        "-f",
        os.path.join(HERE, "compose.yaml"),
        "-f",
        os.path.join(HERE, overlay),
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--environment", required=True)
    parser.add_argument("--source-project", default="themis-research-test")
    parser.add_argument("--lifecycle-volume", default=LIFECYCLE_VOLUME)
    parser.add_argument("--backup-volume", default=BACKUP_VOLUME)
    subcommands = parser.add_subparsers(dest="action", required=True)
    init = subcommands.add_parser("init")
    init.add_argument("--run-label")
    subcommands.add_parser("backup")
    restore = subcommands.add_parser("restore")
    restore.add_argument("--backup", required=True)
    restore.add_argument("--journal-head", required=True)
    restore.add_argument("--target-project", required=True)
    inject = subcommands.add_parser("inject-test-intent")
    inject.add_argument("--response-digest", required=True)
    args = parser.parse_args()
    # ADR-0033: a real profile only initialises its own evidence volumes (the withdrawal
    # journal); its backups go through deploy/pilot-s1/backup.sh, never through this tool.
    profile = profile_for_mode(os.environ.get("RESEARCH_ARCHIVE_MODE"))
    if profile is None or (profile.real and args.action != "init"):
        parser.exit(1, "Operación de archivo no autorizada para el perfil científico\n")
    try:
        volumes = EvidenceVolumes(args.lifecycle_volume, args.backup_volume)
        source = _compose(args.source_project, "compose.archive.yaml")
        if args.action == "init":
            initialize_evidence(source, volumes=volumes, run_label=args.run_label)
        elif args.action == "backup":
            name, _ = write_logical_backup(source, environment=args.environment, volumes=volumes)
            print(name)
        elif args.action == "inject-test-intent":
            # The printed head is the custody record; keep it outside the evidence volumes.
            sequence, head = append_test_intent(
                source,
                environment=args.environment,
                response_digest=args.response_digest,
                volumes=volumes,
            )
            print(sequence, head)
        else:
            if args.target_project == args.source_project:
                raise InvalidBackup("El destino debe ser un proyecto de restauración aislado")
            restore_logical_backup(
                source,
                _compose(args.target_project, "compose.restore.yaml"),
                args.backup,
                environment=args.environment,
                expected_journal_head=args.journal_head,
                volumes=volumes,
            )
    except (TypeError, OSError, ValueError):
        parser.exit(1, "Operación de archivo detenida: no se habilita la restauración\n")


if __name__ == "__main__":
    main()
