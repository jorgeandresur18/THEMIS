"""Microdata commands of the panel process, run on the server by deploy/pilot-s1/microdata.sh (057).

``python -m themis.admin.microdata export | dictionary | exports``, inside the panel container
(``docker exec``), with research_microdata and the account ``operator`` (the responsable at the
server's shell). Never a web route.

- export: the plain CSV of every response to stdout, for gpg on the host, never to a file; the
  manifest (export id, rows, SHA-256 of the CSV, withdrawal watermark, versions; no answer) as one
  line on stderr prefixed ``THEMIS-MICRODATA-META``. Read and sealed in one transaction.
- dictionary: the dictionary of variables (no answer) to stdout.
- exports: the sealed exports and which ones a later withdrawal made obsolete (no answer).
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

from themis.research.domain.profile import profile_for_mode
from themis.research.microdata.dataset import dictionary_bytes
from themis.research.microdata.postgres import (
    MicrodataReader,
    MicrodataUnavailable,
    manifest_line,
)

from .names import catalogue_names
from .settings import MICRODATA_CREDENTIAL

META_PREFIX = "THEMIS-MICRODATA-META "
OPERATOR = "operator"


def _path(variable: str) -> Path | None:
    value = os.environ.get(variable, "")
    return Path(value) if value else None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("export", "dictionary", "exports"))
    args = parser.parse_args(argv)
    if args.command == "dictionary":
        names = catalogue_names(_path("THEMIS_ADMIN_NAMES"), _path("THEMIS_ADMIN_OCCUPATIONS"))
        sys.stdout.buffer.write(dictionary_bytes(names))
        return 0
    profile = profile_for_mode(os.environ.get("RESEARCH_ADMIN_MODE"))
    password = os.environ.get(MICRODATA_CREDENTIAL, "")
    # The same switch as the panel view: no listed account, no microdata (ADR-0036).
    enabled = os.environ.get("THEMIS_ADMIN_MICRODATA_ACCOUNTS", "").strip()
    if profile is None or password in ("", "none") or not enabled:
        print("Microdatos no habilitados en este panel", file=sys.stderr)
        return 1
    reader = MicrodataReader.connect(password, profile)
    try:
        if args.command == "export":
            payload, manifest = reader.export(OPERATOR)
            sys.stdout.buffer.write(payload)
            sys.stdout.flush()
            print(META_PREFIX + manifest_line(manifest), file=sys.stderr)
            return 0
        exports = reader.exports()
    except MicrodataUnavailable:
        print("Microdatos no disponibles: no se leyo ni se exporto nada", file=sys.stderr)
        return 1
    finally:
        reader.close()
    print("Exportaciones selladas (la mas reciente primero):")
    for e in exports:
        state = "OBSOLETA: destruya todas sus copias" if e.obsolete else "vigente"
        print(
            f"  exportacion {e.id}: {e.occurred_at:%Y-%m-%d %H:%M UTC}, {e.account}, "
            f"{e.rows} respuestas, SHA-256 del CSV {e.digest}, {state}"
        )
    if not exports:
        print("  ninguna")
    print("obsoletas:" + " ".join(str(e.id) for e in exports if e.obsolete))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
