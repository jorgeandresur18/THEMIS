"""Local command to import one synthetic channel C batch (HER-05, ADR-0023 §8; MNE-11).

Runs only in the disposable scientific profile, as research_importer. It prints the result,
rule codes, row positions and column ordinals only: never values, digests, keys, consent
versions, file names or paths. Exit status: 0 admitted, already admitted or a simulation;
2 any other result; 1 operation stopped.

MNE-11 (ADR-0026): an import that may admit rows needs ``--codes-out``, a new file (never
overwritten) that receives once the withdrawal code of every admitted row by its position, for
delivery through the channel that collected the batch. The codes are never printed.
"""

from __future__ import annotations

import argparse
import os
from pathlib import Path

from themis.research.intake.manifest import MAX_FILE_BYTES, MAX_MANIFEST_BYTES
from themis.research.intake.report import ImportReport, render
from themis.research.intake.service import CodesMismatch, import_batch
from themis.research.lifecycle.inventory_manifest import load_inventory_manifest
from themis.research.storage.batches import PostgresBatchStorage
from themis.research.storage.postgres import ResearchStorageError


def _read(path: Path, limit: int) -> bytes:
    with path.open("rb") as handle:
        data = handle.read(limit + 1)
    return data  # one extra byte lets L0 refuse an oversized input without reading it all


def write_receipt(path: Path, codes: tuple[tuple[int, str], ...]) -> None:
    """Exclusive creation: an existing receipt is never overwritten."""
    body = "fila,codigo_retiro\n" + "".join(f"{p},{c}\n" for p, c in sorted(codes))
    with path.open("x", encoding="ascii", newline="\n") as handle:
        handle.write(body)
        handle.flush()
        os.fsync(handle.fileno())


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--campaign", required=True)
    parser.add_argument("--manifest", required=True, type=Path)
    parser.add_argument("--file", required=True, type=Path)
    parser.add_argument("--anchors", type=Path, default=Path("/research/anchors.json"))
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--codes-out", type=Path)
    args = parser.parse_args()
    if os.environ.get("RESEARCH_IMPORT_MODE") != "synthetic_test":
        parser.exit(1, "Importación no autorizada para el perfil científico\n")
    if not args.dry_run and (args.codes_out is None or args.codes_out.exists()):
        parser.exit(1, "Importación detenida: falta un recibo nuevo de códigos de retiro\n")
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
            # Written before the commit: without a receipt nothing is admitted.
            deliver=lambda codes: write_receipt(args.codes_out, codes),
        )
    except (KeyError, OSError, ValueError, ResearchStorageError, CodesMismatch):
        parser.exit(1, "Importación detenida: operación no verificada\n")
    finally:
        if storage is not None:
            storage.close()
    if report.withdrawal_codes:
        print(f"codigos_de_retiro={len({c for _, c in report.withdrawal_codes})}")
    for line in render(report):
        print(line)
    if not (report.accepted or report.dry_run):
        raise SystemExit(2)


if __name__ == "__main__":
    main()
