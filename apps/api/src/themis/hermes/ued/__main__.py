"""Local commands of the synthetic UED (HER-08, HER-09; ADR-0028 accepted in part for R0/S0).

    python -m themis.hermes.ued build --release SYN-UED-1.0.0 \
        --input SYN-TAX tax.csv SYN-TAX-1 2026-12-23 \
        --input SYN-SOC soc.csv SYN-SOC-1 2026-12-23 (--out ./release | --root ./catalogue) \
        [--precedence SYN-PREC-0.2] [--previous ./catalogue/releases/SYN-UED-1.0.0]
    python -m themis.hermes.ued generate --size 1000 --edition 1.0.0 --out ./sources
    python -m themis.hermes.ued measure --size 10000
    python -m themis.hermes.ued snapshot --release ./catalogue/releases/SYN-UED-1.0.0 \
        --code SYN-UED-SEL-1.0.0 --out ./SYN-UED-SEL-1.0.0.json [--seed HEX32] [--max-bytes N]
    python -m themis.hermes.ued verify-snapshot --file ./SYN-UED-SEL-1.0.0.json \
        [--fingerprint SHA256]

``--out`` writes one new directory; ``--root`` adds an immutable version under a catalogue root
and moves its ``CURRENT`` pointer only on success.

H11 mode (ADR-0029, disabled by default) needs ``--h11-act ID`` and ``THEMIS_H11_ACT=ID``::

    python -m themis.hermes.ued build --h11-act ID --release H11-UED-0.1.0 \
        --input SRI-RUC delivery.csv VERSION YYYY-MM-DD --vocabulary vocabulary.json --out DIR
    python -m themis.hermes.ued snapshot --h11-act ID --release DIR --code H11-UED-SEL-0.1.0 \
        --out FILE
    python -m themis.hermes.ued verify-snapshot --h11-act ID --file FILE [--fingerprint SHA256]

It accepts only the ``SRI-RUC`` source, no ``--root``, ``--previous`` or ``--precedence``, and
refuses any path inside the repository. Prints only codes, counts, sizes and
fingerprints; never paths, names or identifiers. No network, no database. Exit status: 0 done,
2 rejected, 3 output refused or failed (closed code, no path).
"""

from __future__ import annotations

import argparse
import gzip
import json
import os
import secrets
import sys
from collections.abc import Sequence
from datetime import date
from hashlib import sha256
from pathlib import Path

from themis.hermes.ued import h11 as h11_mode
from themis.hermes.ued.generator import EDITIONS, GENERATOR_VERSION, MAX_SIZE, generate
from themis.hermes.ued.h11 import H11, H11Refused, activate, outside_repository
from themis.hermes.ued.measure import measure
from themis.hermes.ued.pipeline import (
    PREC_H11,
    PRECEDENCE_SETS,
    ImportRejected,
    PreviousRelease,
    SourceInput,
    build,
)
from themis.hermes.ued.provider import FileRequest
from themis.hermes.ued.release import ReleaseWriteError, load_previous, publish, write
from themis.hermes.ued.snapshot import (
    DEFAULT_MAX_BYTES,
    SnapshotError,
    from_release,
    verify_snapshot,
    write_snapshot,
)
from themis.hermes.ued.sources import PROVIDERS


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="python -m themis.hermes.ued")
    commands = parser.add_subparsers(dest="command", required=True)
    command = commands.add_parser("build", help="build a synthetic release from local files")
    command.add_argument("--release", required=True)
    command.add_argument(
        "--input",
        action="append",
        nargs=4,
        required=True,
        metavar=("SOURCE", "PATH", "PUBLISHED_VERSION", "OBTAINED_ON"),
    )
    target = command.add_mutually_exclusive_group(required=True)
    target.add_argument("--out", type=Path, help="new directory for this release")
    target.add_argument(
        "--root", type=Path, help="catalogue root: add an immutable version and make it current"
    )
    command.add_argument("--precedence", default="SYN-PREC-0.1", choices=sorted(PRECEDENCE_SETS))
    command.add_argument("--previous", type=Path, help="previous release directory (history)")
    command.add_argument("--h11-act", help="H11 mode: act identifier, also in THEMIS_H11_ACT")
    command.add_argument("--vocabulary", type=Path, help="H11 mode: enabled vocabulary file")
    generator = commands.add_parser("generate", help="write synthetic source files")
    generator.add_argument("--size", type=int, required=True)
    generator.add_argument("--edition", choices=EDITIONS, required=True)
    generator.add_argument("--out", type=Path, required=True)
    measurement = commands.add_parser("measure", help="measure the pipeline in memory")
    measurement.add_argument("--size", type=int, required=True)
    snapshot = commands.add_parser("snapshot", help="project a release to a selector snapshot")
    snapshot.add_argument("--release", type=Path, required=True, help="written release directory")
    snapshot.add_argument("--code", required=True)
    snapshot.add_argument("--out", type=Path, required=True, help="new snapshot file")
    snapshot.add_argument("--seed", help="32 hexadecimal digits; random when omitted")
    snapshot.add_argument("--max-bytes", type=int, help="32 MiB; 160 MiB in H11 mode")
    snapshot.add_argument("--h11-act", help="H11 mode: act identifier, also in THEMIS_H11_ACT")
    check = commands.add_parser("verify-snapshot", help="check a snapshot before using it")
    check.add_argument("--file", type=Path, required=True)
    check.add_argument("--fingerprint")
    check.add_argument("--max-bytes", type=int, help="32 MiB; 160 MiB in H11 mode")
    check.add_argument("--h11-act", help="H11 mode: act identifier, also in THEMIS_H11_ACT")
    return parser


def _snapshot(arguments: argparse.Namespace, h11: H11 | None) -> int:
    seed: str = arguments.seed or secrets.token_hex(16)
    try:
        content = from_release(arguments.release, arguments.code, seed, arguments.max_bytes, h11)
        header = verify_snapshot(content, None, h11)  # checked before writing (R10-02)
        digest = write_snapshot(content, arguments.out)
    except SnapshotError as error:
        print(f"rejected: {error.code}", file=sys.stderr)
        return 3 if error.code in ("target_exists", "write_failed") else 2
    summary = {
        **header,
        "fingerprint": digest,
        "seed": seed,
        "bytes": len(content),
        "gzip_bytes": len(gzip.compress(content, mtime=0)),
    }
    print(json.dumps(summary, sort_keys=True))
    return 0


def _verify_snapshot(arguments: argparse.Namespace, h11: H11 | None) -> int:
    try:
        if arguments.file.stat().st_size > arguments.max_bytes:
            raise SnapshotError("too_large")
        content = arguments.file.read_bytes()
        header = verify_snapshot(content, arguments.fingerprint, h11)
    except OSError:
        print("rejected: unreadable", file=sys.stderr)
        return 2
    except SnapshotError as error:
        print(f"rejected: {error.code}", file=sys.stderr)
        return 2
    print(json.dumps({**header, "fingerprint": sha256(content).hexdigest()}, sort_keys=True))
    return 0


def _h11_inputs(arguments: argparse.Namespace) -> list[SourceInput]:
    """The only H11 input: one minimised ``SRI-RUC`` delivery and its enabled vocabulary."""
    if (
        len(arguments.input) != 1
        or arguments.input[0][0] not in h11_mode.SOURCES
        or arguments.root is not None
        or arguments.previous is not None
        or arguments.precedence != "SYN-PREC-0.1"
        or arguments.vocabulary is None
    ):
        raise H11Refused("h11_arguments")
    _, path, version, obtained = arguments.input[0]
    outside_repository(arguments.out)
    vocabulary = h11_mode.load_vocabulary(arguments.vocabulary)
    request = FileRequest(outside_repository(Path(path)), version, date.fromisoformat(obtained))
    return [SourceInput(h11_mode.provider(vocabulary), request)]


def _build(arguments: argparse.Namespace, h11: H11 | None) -> int:
    inputs: list[SourceInput] = []
    if h11 is not None:
        try:
            inputs = _h11_inputs(arguments)
        except ValueError:
            print("rejected: obtained_on", file=sys.stderr)
            return 2
    elif arguments.vocabulary is not None:
        print("rejected: h11_arguments", file=sys.stderr)
        return 2
    for source, path, version, obtained in arguments.input if h11 is None else []:
        factory = PROVIDERS.get(source)
        if factory is None:
            print("rejected: unknown_source", file=sys.stderr)
            return 2
        try:
            obtained_on = date.fromisoformat(obtained)
        except ValueError:
            print("rejected: obtained_on", file=sys.stderr)
            return 2
        inputs.append(SourceInput(factory(), FileRequest(Path(path), version, obtained_on)))
    precedence = PREC_H11 if h11 is not None else PRECEDENCE_SETS[arguments.precedence]
    try:
        previous: PreviousRelease | None = None
        if arguments.previous is not None:
            previous = load_previous(arguments.previous)
        release = build(arguments.release, inputs, precedence, previous, h11)
        if arguments.root is not None:
            digest = publish(release, arguments.root)
        else:
            digest = write(release, arguments.out)
    except ImportRejected as error:
        print(f"rejected: {error}", file=sys.stderr)
        return 2
    except ReleaseWriteError as error:
        print(f"refused: {error.code}", file=sys.stderr)
        return 3
    summary = {
        "release": release.code,
        "fingerprint": digest,
        "precedence": release.precedence.version,
        "previous": release.previous.code if release.previous else None,
        "organizations": len(release.organizations),
        "carried": len(release.carried),
        "sources": [
            {
                "source_code": source.descriptor.source_code,
                "rows_read": source.rows_read,
                "rows_admitted": source.rows_admitted,
                "rejections": source.rejections,
                **(
                    {
                        "activity_undetermined": source.activity_undetermined,
                        "trade_name_undetermined": source.trade_name_undetermined,
                    }
                    if source.activity_undetermined is not None
                    else {}
                ),
            }
            for source in release.sources
        ],
    }
    print(json.dumps(summary, ensure_ascii=False, sort_keys=True))
    return 0


def _generate(arguments: argparse.Namespace) -> int:
    if not 1 <= arguments.size <= MAX_SIZE:
        print("rejected: size", file=sys.stderr)
        return 2
    target: Path = arguments.out
    if target.exists():
        print("refused: target_exists", file=sys.stderr)
        return 3
    files = generate(arguments.size, arguments.edition)
    try:
        target.mkdir()
        for code, content in sorted(files.items()):
            (target / f"{code.lower()}.csv").write_bytes(content)
    except OSError:
        print("refused: write_failed", file=sys.stderr)
        return 3
    sizes = {code: len(content) for code, content in sorted(files.items())}
    print(
        json.dumps({"generator": GENERATOR_VERSION, "edition": arguments.edition, "bytes": sizes})
    )
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    arguments = _parser().parse_args(argv)
    if arguments.command == "generate":
        return _generate(arguments)
    if arguments.command == "measure":
        if not 1 <= arguments.size <= MAX_SIZE:
            print("rejected: size", file=sys.stderr)
            return 2
        print(json.dumps(measure(arguments.size), sort_keys=True))
        return 0
    try:
        # Ordinary synthetic mode unless an act is given and matches THEMIS_H11_ACT.
        h11 = activate(getattr(arguments, "h11_act", None), os.environ)
        if h11 is not None and arguments.command == "snapshot":
            outside_repository(arguments.release)
            outside_repository(arguments.out)
        if h11 is not None and arguments.command == "verify-snapshot":
            outside_repository(arguments.file)
        if arguments.command == "build":
            return _build(arguments, h11)
    except H11Refused as error:
        print(f"refused: {error.code}", file=sys.stderr)
        return 3
    if arguments.max_bytes is None:
        arguments.max_bytes = h11_mode.SNAPSHOT_MAX_BYTES if h11 is not None else DEFAULT_MAX_BYTES
    if arguments.command == "snapshot":
        return _snapshot(arguments, h11)
    return _verify_snapshot(arguments, h11)


if __name__ == "__main__":
    raise SystemExit(main())
