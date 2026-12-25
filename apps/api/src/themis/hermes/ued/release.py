"""Reproducible release files with SHA-256 fingerprints (ADR-0028 D28-01, accepted for R0/S0).

Canonical JSON (sorted keys, no spaces, UTF-8, LF) and no wall-clock value: the same inputs give
byte-identical files on any machine with the same Unicode version, which the manifest records.
The original source files are never copied, only their SHA-256.

Writing is atomic: files go to a temporary directory next to the target, are flushed to disk and
the directory is renamed in one step. :func:`publish` keeps immutable versions under a catalogue
root and moves the ``CURRENT`` pointer only after the new version is complete, so any failure
leaves the previous version current and intact. Errors carry closed codes, never paths.
"""

from __future__ import annotations

import json
import os
import shutil
import tempfile
import unicodedata
from hashlib import sha256
from pathlib import Path

from themis.hermes.ued.canonical import CANONICAL_VERSION
from themis.hermes.ued.normalize import NORMALIZATION_VERSION
from themis.hermes.ued.pipeline import (
    HISTORY_EVENTS,
    MAPPING_VERSION,
    RELEASE_CODE,
    V18_GROUPS,
    V20_RULE,
    CatalogRelease,
    JSONValue,
    PreviousRelease,
    SourceSummary,
)

FORMAT = "UED-RELEASE v2"
DATA_FILES = ("organizations.jsonl", "claims.jsonl")
MANIFEST = "manifest.json"
CHECKSUMS = "SHA256SUMS"
RELEASES = "releases"
CURRENT = "CURRENT"


class ReleaseWriteError(Exception):
    CODES = frozenset({"target_exists", "write_failed", "invalid_release", "no_current"})

    def __init__(self, code: str) -> None:
        if code not in self.CODES:
            raise ValueError("unknown release write code")
        super().__init__(code)
        self.code = code


def dumps(value: JSONValue) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def lines(rows: tuple[dict[str, JSONValue], ...]) -> bytes:
    return b"".join(dumps(row) + b"\n" for row in rows)


_lines = lines


def _source(source: SourceSummary) -> dict[str, JSONValue]:
    descriptor = source.descriptor
    contract = descriptor.contract
    verified = descriptor.terms_verified_on
    return {
        "source_code": descriptor.source_code,
        "descriptor": {
            "institution": descriptor.institution,
            "dataset": descriptor.dataset,
            "mode": descriptor.mode.value,
            "license_status": descriptor.license_status.value,
            "terms_reference": descriptor.terms_reference,
            "terms_verified_on": verified.isoformat() if verified is not None else None,
            "origin": descriptor.origin,
        },
        "contract": {
            "version": contract.version,
            "sha256": contract.fingerprint(),
            "minimized": contract.minimized,
        },
        "published_version": source.published_version,
        "obtained_on": source.obtained_on.isoformat(),
        "input_sha256": source.input_sha256,
        "rows_read": source.rows_read,
        "rows_admitted": source.rows_admitted,
        "organizations": source.organizations,
        "rejections": source.rejections,
        # H11 only (025-E): organisations kept with the activity undetermined.
        **(
            {
                "activity_undetermined": source.activity_undetermined,
                "trade_name_undetermined": source.trade_name_undetermined,
            }
            if source.activity_undetermined is not None
            else {}
        ),
    }


def counts(
    organizations: tuple[dict[str, JSONValue], ...],
    claims: tuple[dict[str, JSONValue], ...],
    with_history: bool,
) -> dict[str, JSONValue]:
    """The ``counts`` section of a manifest, from the organisation views and claims."""
    result: dict[str, JSONValue] = {
        "organizations": len(organizations),
        "establishments": sum(len(item["establishments"]) for item in organizations),
        "organizations_with_conflicts": sum(1 for item in organizations if item["conflicts"]),
        "claims": len(claims),
    }
    if with_history:
        result["history"] = {
            event: sum(1 for item in organizations if event in item["history"])
            for event in HISTORY_EVENTS
        }
    return result


def render(release: CatalogRelease) -> dict[str, bytes]:
    data = {
        "organizations.jsonl": _lines(release.organizations),
        "claims.jsonl": _lines(release.claims),
    }
    manifest: dict[str, JSONValue] = {
        "format": FORMAT,
        "canonical_version": CANONICAL_VERSION,
        "release": release.code,
        "normalization": {
            "version": NORMALIZATION_VERSION,
            "unicode": unicodedata.unidata_version,
        },
        "precedence": {
            "version": release.precedence.version,
            "order": release.precedence.as_json(),
        },
        "mapping": {"version": MAPPING_VERSION, "v18": V18_GROUPS, "v20": V20_RULE},
        # Ordered by source code: input order never changes the fingerprint (O-1).
        "sources": [
            _source(source)
            for source in sorted(release.sources, key=lambda item: item.descriptor.source_code)
        ],
        # Only releases built on a previous one count history events and carry ``previous``, so
        # a first release keeps the same bytes as before HER-09.
        "counts": counts(release.organizations, release.claims, release.previous is not None),
        "files": {name: sha256(content).hexdigest() for name, content in data.items()},
    }
    if release.previous is not None:
        manifest["previous"] = {
            "release": release.previous.code,
            "fingerprint": release.previous.fingerprint,
        }
    files = {**data, MANIFEST: dumps(manifest) + b"\n"}
    files[CHECKSUMS] = "".join(
        f"{sha256(files[name]).hexdigest()}  {name}\n" for name in sorted(files)
    ).encode()
    return files


def fingerprint(files: dict[str, bytes]) -> str:
    """Release fingerprint: the SHA-256 of its manifest, which pins every data file."""
    return sha256(files[MANIFEST]).hexdigest()


def _durable(path: Path, content: bytes) -> None:
    with path.open("xb") as handle:
        handle.write(content)
        handle.flush()
        os.fsync(handle.fileno())


def _write_files(files: dict[str, bytes], target: Path) -> None:
    """Atomic directory write; raises :class:`ReleaseWriteError` with a closed code only."""
    partial: Path | None = None
    failure: str | None = None
    try:
        partial = Path(tempfile.mkdtemp(prefix=".ued-partial-", dir=target.parent))
        for name in sorted(files):
            _durable(partial / name, files[name])
        if target.exists():
            # Narrows the window in which a concurrent writer could create the target.
            failure = "target_exists"
        else:
            os.rename(partial, target)
            partial = None
    except OSError:
        failure = "target_exists" if target.exists() else "write_failed"
    finally:
        if partial is not None:
            shutil.rmtree(partial, ignore_errors=True)
    if failure is not None:
        raise ReleaseWriteError(failure)


def write(release: CatalogRelease, target: Path) -> str:
    """Write the release into a new directory; refuse to overwrite. Returns the fingerprint."""
    if target.exists():
        raise ReleaseWriteError("target_exists")
    files = render(release)
    _write_files(files, target)
    return fingerprint(files)


def verify(directory: Path) -> str:
    """Check every file of a written release against its checksums; return its fingerprint."""
    try:
        listed: dict[str, str] = {}
        for line in (directory / CHECKSUMS).read_text("utf-8").splitlines():
            checksum, name = line.split("  ", 1)
            listed[name] = checksum
        names = sorted(path.name for path in directory.iterdir())
        valid = names == sorted([*listed, CHECKSUMS]) and all(
            sha256((directory / name).read_bytes()).hexdigest() == digest
            for name, digest in listed.items()
        )
        digest = sha256((directory / MANIFEST).read_bytes()).hexdigest() if valid else None
    except (OSError, ValueError):
        digest = None
    if digest is None:
        raise ReleaseWriteError("invalid_release")
    return digest


def load_previous(directory: Path) -> PreviousRelease:
    """A written release, verified against its checksums, as the base of the next one."""
    digest = verify(directory)
    previous: PreviousRelease | None = None
    try:
        manifest = json.loads((directory / MANIFEST).read_bytes())
        rows = (directory / "organizations.jsonl").read_text("utf-8").splitlines()
        code = manifest["release"]
        if isinstance(code, str) and RELEASE_CODE.fullmatch(code):
            previous = PreviousRelease(code, digest, tuple(json.loads(row) for row in rows))
    except (OSError, ValueError, KeyError, TypeError):
        previous = None
    if previous is None:
        raise ReleaseWriteError("invalid_release")
    return previous


def current(root: Path) -> tuple[str, str]:
    """``(release code, fingerprint)`` of the current version, verified against its files."""
    try:
        pointer = json.loads((root / CURRENT).read_bytes())
        code, digest = pointer["release"], pointer["fingerprint"]
        valid = isinstance(code, str) and bool(RELEASE_CODE.fullmatch(code))
    except (OSError, ValueError, KeyError, TypeError):
        valid = False
    if not valid:
        raise ReleaseWriteError("no_current")
    if verify(root / RELEASES / code) != digest:
        raise ReleaseWriteError("invalid_release")
    return code, digest


def publish(release: CatalogRelease, root: Path) -> str:
    """Add an immutable version under ``root`` and make it current, or change nothing.

    The version directory is written atomically; then ``CURRENT`` is replaced atomically. If
    either step fails, the new version is removed and the previous one stays current.
    """
    files = render(release)
    digest = fingerprint(files)
    versions = root / RELEASES
    target = versions / release.code
    failure: str | None = None
    try:
        root.mkdir(exist_ok=True)
        versions.mkdir(exist_ok=True)
    except OSError:
        failure = "write_failed"
    if failure is None and target.exists():
        failure = "target_exists"
    if failure is not None:
        raise ReleaseWriteError(failure)
    _write_files(files, target)
    pointer: Path | None = None
    try:
        handle, name = tempfile.mkstemp(prefix=".ued-current-", dir=root)
        pointer = Path(name)
        with os.fdopen(handle, "wb") as stream:
            stream.write(dumps({"fingerprint": digest, "release": release.code}) + b"\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(pointer, root / CURRENT)
        pointer = None
    except OSError:
        failure = "write_failed"
    finally:
        if pointer is not None:
            pointer.unlink(missing_ok=True)
    if failure is not None:
        shutil.rmtree(target, ignore_errors=True)
        raise ReleaseWriteError(failure)
    return digest
