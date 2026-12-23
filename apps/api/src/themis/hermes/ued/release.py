"""Reproducible release files with SHA-256 fingerprints (HER-08; ADR-0028 D28-01, Proposed).

Canonical JSON (sorted keys, no spaces, UTF-8, LF) and no wall-clock value: the same inputs give
byte-identical files on any machine. The original source files are never copied, only their
SHA-256. The output directory is written next to its target and renamed in one step, so a failed
write leaves nothing behind.
"""

from __future__ import annotations

import json
import os
import shutil
import tempfile
from hashlib import sha256
from pathlib import Path

from themis.hermes.ued.canonical import CANONICAL_VERSION
from themis.hermes.ued.pipeline import (
    MAPPING_VERSION,
    PRECEDENCE,
    PRECEDENCE_VERSION,
    V18_GROUPS,
    V20_RULE,
    CatalogRelease,
    JSONValue,
)

FORMAT = "UED-RELEASE v1"
DATA_FILES = ("organizations.jsonl", "claims.jsonl")
MANIFEST = "manifest.json"
CHECKSUMS = "SHA256SUMS"


class ReleaseWriteError(Exception):
    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def dumps(value: JSONValue) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def _lines(rows: tuple[dict[str, JSONValue], ...]) -> bytes:
    return b"".join(dumps(row) + b"\n" for row in rows)


def render(release: CatalogRelease) -> dict[str, bytes]:
    data = {
        "organizations.jsonl": _lines(release.organizations),
        "claims.jsonl": _lines(release.claims),
    }
    manifest = {
        "format": FORMAT,
        "canonical_version": CANONICAL_VERSION,
        "release": release.code,
        "precedence": {"version": PRECEDENCE_VERSION, "order": PRECEDENCE},
        "mapping": {"version": MAPPING_VERSION, "v18": V18_GROUPS, "v20": V20_RULE},
        "sources": [
            {
                "source_code": source.descriptor.source_code,
                "institution": source.descriptor.institution,
                "dataset": source.descriptor.dataset,
                "mode": source.descriptor.mode.value,
                "license_status": source.descriptor.license_status.value,
                "terms_reference": source.descriptor.terms_reference,
                "contract_version": source.descriptor.contract.version,
                "published_version": source.published_version,
                "obtained_on": source.obtained_on.isoformat(),
                "input_sha256": source.input_sha256,
                "rows_read": source.rows_read,
                "rows_admitted": source.rows_admitted,
                "organizations": source.organizations,
                "rejections": source.rejections,
            }
            for source in release.sources
        ],
        "counts": {
            "organizations": len(release.organizations),
            "establishments": sum(len(item["establishments"]) for item in release.organizations),
            "organizations_with_conflicts": sum(
                1 for item in release.organizations if item["conflicts"]
            ),
            "claims": len(release.claims),
        },
        "files": {name: sha256(content).hexdigest() for name, content in data.items()},
    }
    files = {**data, MANIFEST: dumps(manifest) + b"\n"}
    files[CHECKSUMS] = "".join(
        f"{sha256(files[name]).hexdigest()}  {name}\n" for name in sorted(files)
    ).encode()
    return files


def fingerprint(files: dict[str, bytes]) -> str:
    """Release fingerprint: the SHA-256 of its manifest, which pins every data file."""
    return sha256(files[MANIFEST]).hexdigest()


def write(release: CatalogRelease, target: Path) -> str:
    """Write the release into a new directory; refuse to overwrite. Returns the fingerprint."""
    if target.exists():
        raise ReleaseWriteError("target_exists")
    files = render(release)
    partial = Path(tempfile.mkdtemp(prefix=".ued-partial-", dir=target.parent))
    try:
        for name, content in files.items():
            (partial / name).write_bytes(content)
        os.rename(partial, target)
    except BaseException:
        shutil.rmtree(partial, ignore_errors=True)
        raise
    return fingerprint(files)
