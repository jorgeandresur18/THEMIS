"""Local command to import one synthetic channel C batch (HER-05, ADR-0023 §8).

Runs only in the disposable scientific profile, as research_importer. It prints the result,
rule codes, row positions and column ordinals only: never values, digests, keys, consent
versions, file names or paths. Exit status: 0 admitted, already admitted or a simulation;
2 any other result; 1 operation stopped.
"""

from __future__ import annotations

import argparse
import os
from pathlib import Path

from themis.research.intake.manifest import MAX_FILE_BYTES, MAX_MANIFEST_BYTES
from themis.research.intake.report import ImportReport, render
from themis.research.intake.service import import_batch
from themis.research.lifecycle.inventory_manifest import load_inventory_manifest
from themis.research.storage.batches import PostgresBatchStorage
from themis.research.storage.postgres import ResearchStorageError


def _read(path: Path, limit: int) -> bytes:
    with path.open("rb") as handle:
        data = handle.read(limit + 1)
    return data  # one extra byte lets L0 refuse an oversized input without reading it all


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--campaign", required=True)
    parser.add_argument("--manifest", required=True, type=Path)
    parser.add_argument("--file", required=True, type=Path)
    parser.add_argument("--anchors", type=Path, default=Path("/research/anchors.json"))
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    if os.environ.get("RESEARCH_IMPORT_MODE") != "synthetic_test":
        parser.exit(1, "Importación no autorizada para el perfil científico\n")
    storage: PostgresBatchStorage | None = None
    try:
        manifest = _read(args.manifest, MAX_MANIFEST_BYTES)
        data = _read(args.file, MAX_FILE_BYTES)
        pinned, _ = load_inventory_manifest(args.anchors)
        storage = PostgresBatchStorage.disposable(os.environ["RESEARCH_DB_IMPORTER_PASSWORD"])
        report: ImportReport = import_batch(
            storage,
            storage.anchored_versions(pinned),
            campaign=args.campaign,
            manifest_bytes=manifest,
            data=data,
            dry_run=args.dry_run,
        )
    except (KeyError, OSError, ValueError, ResearchStorageError):
        parser.exit(1, "Importación detenida: operación no verificada\n")
    finally:
        if storage is not None:
            storage.close()
    for line in render(report):
        print(line)
    if not (report.accepted or report.dry_run):
        raise SystemExit(2)


if __name__ == "__main__":
    main()
