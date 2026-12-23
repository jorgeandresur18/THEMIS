"""Local command: build one synthetic UED release from P1 files (HER-08; ADR-0028 R0/S0).

    python -m themis.hermes.ued build --release SYN-UED-1.0.0 \
        --input SYN-TAX tax.csv SYN-TAX-1 2026-12-23 \
        --input SYN-SOC soc.csv SYN-SOC-1 2026-12-23 (--out ./release | --root ./catalogue)

``--out`` writes one new directory; ``--root`` adds an immutable version under a catalogue root
and moves its ``CURRENT`` pointer only on success. Prints only codes, counts and the fingerprint;
never paths, names or identifiers. No network, no database. Exit status: 0 written, 2 rejected,
3 output refused or failed (closed code, no path).
"""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Sequence
from datetime import date
from pathlib import Path

from themis.hermes.ued.pipeline import ImportRejected, SourceInput, build
from themis.hermes.ued.provider import FileRequest
from themis.hermes.ued.release import ReleaseWriteError, publish, write
from themis.hermes.ued.sources import PROVIDERS


def main(argv: Sequence[str] | None = None) -> int:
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
    arguments = parser.parse_args(argv)
    inputs: list[SourceInput] = []
    for source, path, version, obtained in arguments.input:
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
    try:
        release = build(arguments.release, inputs)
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
        "organizations": len(release.organizations),
        "sources": [
            {
                "source_code": source.descriptor.source_code,
                "rows_read": source.rows_read,
                "rows_admitted": source.rows_admitted,
                "rejections": source.rejections,
            }
            for source in release.sources
        ],
    }
    print(json.dumps(summary, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
