"""Local MNE-09/MNE-10/MNE-11 commands: freeze a synthetic campaign, analyse a frozen
snapshot (ADR-0024, ADR-0025), register a verified publication (ADR-0026), assess its
re-identification risk (PA-23, internal).

``freeze`` runs as research_operator; ``analyse`` runs as research_analyst and writes only
the aggregated, suppressed outputs (canonical JSON and its derived Markdown) to an output
directory, never microdata. ``publish`` (research_analyst) reproduces a document and records
it in the immutable registry of publications; only registered documents are publications.
Each runs in its own one-shot service of the disposable scientific profile, with only its own
credential. Existing outputs are never overwritten.
Exit status: 0 done; 1 stopped (nothing written).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path

from themis.research.analysis.reidentification import assess, render
from themis.research.analysis.report import (
    MAX_PUBLICATIONS,
    AnalysisError,
    Previous,
    analyse,
)
from themis.research.analysis.snapshot import Snapshot, SnapshotError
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


def _registered_previous(
    reader: SnapshotReader, code: str, paths: list[Path]
) -> tuple[Snapshot, list[Previous]]:
    """MNE-11 (LIM-M10-2): the immutable registry says which snapshots of the campaign were
    published, in order. ``--previous`` supplies their documents (any order); each must match
    a registered fingerprint and every registered one must be supplied. Nothing else."""
    snapshot, publications = reader.load_with_campaign(code)
    if any(p.snapshot == code for p in publications):
        raise ValueError("la instantánea ya está publicada")
    if len(publications) >= MAX_PUBLICATIONS:  # 024-E.10.6, ADR-0026 D11-10
        raise ValueError("MNE-11 (R0/S0): la campaña ya tiene dos publicaciones")
    supplied: dict[str, bytes] = {}
    for path in paths:
        data = path.read_bytes()
        supplied[hashlib.sha256(data).hexdigest()] = data
    registered = [p.document_fingerprint for p in publications]
    if len(supplied) != len(paths) or set(supplied) != set(registered):
        raise ValueError("publicaciones previas distintas de las registradas")
    earlier = reader.load_many(tuple(p.snapshot for p in publications))
    return snapshot, [
        Previous(snap, supplied[p.document_fingerprint])
        for snap, p in zip(earlier, publications, strict=True)
    ]


def run_analysis(args: argparse.Namespace) -> None:
    """Every registered publication of the campaign is audited together with this one (MNE-10,
    MNE-11); an unregistered snapshot was never published. Nothing is written on any stop."""
    reader = SnapshotReader.disposable(os.environ["RESEARCH_DB_ANALYST_PASSWORD"])
    try:
        snapshot, previous = _registered_previous(reader, args.code, args.previous)
    finally:
        reader.close()
    report = analyse(
        snapshot,
        protocol_fingerprint=_digest(args.protocol),
        preregistration_fingerprint=_digest(args.preregistration),
        previous=previous,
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


def run_publication(args: argparse.Namespace) -> None:
    """MNE-11: register a publication only if it is verified. The document is reproduced
    byte for byte from the frozen snapshot, with the protocol, preregistration and threshold
    its manifest states, and audited together with every registered publication; its
    Markdown must be the one derived from it. The database refuses it if another publication
    of the campaign was registered meanwhile. Anything else: nothing is registered."""
    document, markdown = args.document.read_bytes(), args.markdown.read_bytes()
    try:
        manifest = json.loads(document)["manifiesto"]
        stated = (
            str(manifest["protocolo_huella_sha256"]),
            str(manifest["preregistro_huella_sha256"]),
            int(manifest["umbral_k"]),
        )
    except (ValueError, KeyError, TypeError):
        raise ValueError("documento ilegible") from None
    reader = SnapshotReader.disposable(os.environ["RESEARCH_DB_ANALYST_PASSWORD"])
    try:
        snapshot, previous = _registered_previous(reader, args.code, args.previous)
        report = analyse(
            snapshot,
            protocol_fingerprint=stated[0],
            preregistration_fingerprint=stated[1],
            k=stated[2],
            previous=previous,
        )
        if report.document != document or report.markdown != markdown:
            raise ValueError("la publicación no se reproduce")
        position = reader.record_publication(
            args.code,
            report.document_fingerprint,
            report.markdown_fingerprint,
            tuple(hashlib.sha256(p.document).hexdigest() for p in previous),
        )
    finally:
        reader.close()
    print(f"Publicación {position} de la campaña registrada: {report.document_fingerprint}")


def run_assessment(args: argparse.Namespace) -> None:
    """PA-23 (internal, never published): aggregated re-identification indicators."""
    reader = SnapshotReader.disposable(os.environ["RESEARCH_DB_ANALYST_PASSWORD"])
    try:
        snapshot = reader.load(args.code)
    finally:
        reader.close()
    body, markdown = render(assess(snapshot))
    internal = args.out / "interno-no-publicar"
    internal.mkdir(parents=True, exist_ok=True)
    targets = (
        (internal / f"{args.code}-PA23-interno.json", body),
        (internal / f"{args.code}-PA23-interno.md", markdown),
    )
    for path, _ in targets:
        if path.exists():
            raise FileExistsError(path.name)
    _write_all_or_nothing(targets)
    print(f"{targets[0][0].name} {hashlib.sha256(body).hexdigest()}")


COMMANDS = {
    "freeze": freeze,
    "analyse": run_analysis,
    "publish": run_publication,
    "assess": run_assessment,
}


def main() -> None:
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="command", required=True)
    frozen = commands.add_parser("freeze")
    frozen.add_argument("--campaign", required=True)
    frozen.add_argument("--code", required=True)
    analysed = commands.add_parser("analyse")
    analysed.add_argument("--code", required=True)
    analysed.add_argument("--out", type=Path, default=Path("/research/out"))
    analysed.add_argument("--previous", action="append", default=[], type=Path, metavar="PATH")
    analysed.add_argument(
        "--protocol", type=Path, default=Path("/research/docs/MNEMOSYNE-RESEARCH-PROTOCOL-v0.1.md")
    )
    analysed.add_argument(
        "--preregistration",
        type=Path,
        default=Path("/research/docs/MNEMOSYNE-PREREGISTRATION-DRAFT-v0.1.md"),
    )
    published = commands.add_parser("publish")
    published.add_argument("--code", required=True)
    published.add_argument("--document", required=True, type=Path)
    published.add_argument("--markdown", required=True, type=Path)
    published.add_argument("--previous", action="append", default=[], type=Path, metavar="PATH")
    assessed = commands.add_parser("assess")
    assessed.add_argument("--code", required=True)
    assessed.add_argument("--out", type=Path, default=Path("/research/out"))
    args = parser.parse_args()
    if os.environ.get("RESEARCH_ANALYSIS_MODE") != "synthetic_test":
        parser.exit(1, "Análisis no autorizado para el perfil científico\n")
    try:
        COMMANDS[args.command](args)
    except (KeyError, OSError, ResearchStorageError, SnapshotError, AnalysisError, ValueError):
        parser.exit(1, "Operación detenida: no verificada; no se escribió ninguna salida\n")


if __name__ == "__main__":
    main()
