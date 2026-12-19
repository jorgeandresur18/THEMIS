"""Local MNE-09 commands: freeze a synthetic campaign, analyse a frozen snapshot (ADR-0024).

``freeze`` runs as research_operator; ``analyse`` runs as research_analyst and writes only
the aggregated, suppressed outputs (canonical JSON and its derived Markdown) to an output
directory, never microdata. Each runs in its own one-shot service of the disposable
scientific profile, with only its own credential. Existing outputs are never overwritten.
Exit status: 0 done; 1 stopped (nothing written).
"""

from __future__ import annotations

import argparse
import hashlib
import os
from pathlib import Path

from themis.research.analysis.report import AnalysisError, analyse
from themis.research.analysis.snapshot import SnapshotError
from themis.research.storage.postgres import ResearchStorageError
from themis.research.storage.snapshots import SnapshotFreezer, SnapshotReader


def _digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _write_all_or_nothing(targets: tuple[tuple[Path, bytes], ...]) -> None:
    """Create every output exclusively (never overwrite); on any failure remove the files this
    run created, so a stop never leaves a partial output behind (024-E.4 DB-3)."""
    created: list[Path] = []
    try:
        for path, data in targets:
            with path.open("xb") as handle:
                created.append(path)
                handle.write(data)
                handle.flush()
                os.fsync(handle.fileno())
    except BaseException:
        for path in created:
            path.unlink(missing_ok=True)
        raise


def freeze(args: argparse.Namespace) -> None:
    freezer = SnapshotFreezer.disposable(os.environ["RESEARCH_DB_OPERATOR_PASSWORD"])
    try:
        rows = freezer.freeze(args.campaign, args.code)
    finally:
        freezer.close()
    print(f"Instantánea {args.code} congelada: {rows} respuestas")


def run_analysis(args: argparse.Namespace) -> None:
    reader = SnapshotReader.disposable(os.environ["RESEARCH_DB_ANALYST_PASSWORD"])
    try:
        snapshot = reader.load(args.code)
    finally:
        reader.close()
    report = analyse(
        snapshot,
        protocol_fingerprint=_digest(args.protocol),
        preregistration_fingerprint=_digest(args.preregistration),
    )
    args.out.mkdir(parents=True, exist_ok=True)
    targets = (
        (args.out / f"{args.code}.json", report.document),
        (args.out / f"{args.code}.md", report.markdown),
    )
    for path, _ in targets:
        if path.exists():
            raise FileExistsError(path.name)
    _write_all_or_nothing(targets)
    print(f"Instantánea {snapshot.code}: huella {report.snapshot_fingerprint}")
    print(f"{args.code}.json {report.document_fingerprint}")
    print(f"{args.code}.md {report.markdown_fingerprint}")


def main() -> None:
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="command", required=True)
    frozen = commands.add_parser("freeze")
    frozen.add_argument("--campaign", required=True)
    frozen.add_argument("--code", required=True)
    analysed = commands.add_parser("analyse")
    analysed.add_argument("--code", required=True)
    analysed.add_argument("--out", type=Path, default=Path("/research/out"))
    analysed.add_argument(
        "--protocol", type=Path, default=Path("/research/docs/MNEMOSYNE-RESEARCH-PROTOCOL-v0.1.md")
    )
    analysed.add_argument(
        "--preregistration",
        type=Path,
        default=Path("/research/docs/MNEMOSYNE-PREREGISTRATION-DRAFT-v0.1.md"),
    )
    args = parser.parse_args()
    if os.environ.get("RESEARCH_ANALYSIS_MODE") != "synthetic_test":
        parser.exit(1, "Análisis no autorizado para el perfil científico\n")
    try:
        freeze(args) if args.command == "freeze" else run_analysis(args)
    except (KeyError, OSError, ResearchStorageError, SnapshotError, AnalysisError, ValueError):
        parser.exit(1, "Operación detenida: no verificada; no se escribió ninguna salida\n")


if __name__ == "__main__":
    main()
