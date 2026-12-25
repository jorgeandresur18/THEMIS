"""Selector snapshot ``SYN-UED-SEL`` (HER-10a; ADR-0028 D28-07 and D28-10 in part, R0/S0).

A static, minimised projection of one verified catalogue release, the same for everybody, that
the participant's browser downloads whole and searches locally (HER-10b). It holds only what the
search and the derivation need (design §6.2): names with their normalised forms, the ``SYN``
identifier, the V18 and V20 groups, the registry province and an active or inactive label. No
internal key, establishment, canton, date, source, claim or conflict.

The snapshot is one canonical JSON file whose SHA-256 is its fingerprint: a campaign pins its
code and fingerprint (D28-10), and the browser checks the bytes before using them. Entries are
ordered by ``SHA-256(seed ‖ identifier)`` with a seed recorded in the file, so the position of
an entry changes with every snapshot and is never an identifier. Only formats listed in
:data:`FORMATS` are accepted; any other fails closed (DU-10, AC28-40).

While V-06 and V-07 are open, only releases built from P1 deliveries can be projected. Pure
standard library; errors carry closed codes, never values.
"""

from __future__ import annotations

import json
import os
import re
import unicodedata
from collections.abc import Mapping, Sequence
from hashlib import sha256
from pathlib import Path

from themis.hermes.ued.canonical import H11_ID, PROVINCE, SYNTHETIC_ID
from themis.hermes.ued.h11 import H11
from themis.hermes.ued.h11 import SNAPSHOT_CODE as H11_SNAPSHOT_CODE
from themis.hermes.ued.normalize import NORMALIZATION_VERSION, is_synthetic_name, normalize_name
from themis.hermes.ued.pipeline import V18_GROUPS, V20_RULE, JSONValue, release_code_rule
from themis.hermes.ued.provider import Mode
from themis.hermes.ued.release import DATA_FILES, MANIFEST, ReleaseWriteError, dumps, verify

FORMAT = "UED-SEL v1"
FORMATS = frozenset({FORMAT})
SNAPSHOT_CODE = re.compile(r"SYN-UED-SEL-[0-9]+\.[0-9]+\.[0-9]+")
SEED = re.compile(r"[0-9a-f]{32}")
V20_GROUP = re.compile(r"SYN-V20-[A-U]")
FINGERPRINT = re.compile(r"[0-9a-f]{64}")
UNICODE_VERSION = re.compile(r"[0-9]+\.[0-9]+\.[0-9]+")
# Technical ceiling of the generator, not the DU-02 decision, which stays open.
DEFAULT_MAX_BYTES = 32 * 1024 * 1024
HEADER_KEYS = frozenset(
    {"catalog", "counts", "entries", "format", "groups", "normalization", "seed", "snapshot"}
)
ENTRY_KEYS = frozenset(
    {"former", "id", "name", "name_norm", "province", "status", "trade", "trade_norm", "v18", "v20"}
)
GROUPS: dict[str, JSONValue] = {"v18": sorted(V18_GROUPS.values()), "v20_rule": V20_RULE}
V18 = frozenset(V18_GROUPS.values())


class SnapshotError(Exception):
    CODES = frozenset(
        {
            "snapshot_code",
            "seed",
            "invalid_release",
            "not_p1",
            "not_synthetic",
            "duplicate_identifier",
            "too_large",
            "fingerprint_mismatch",
            "malformed",
            "unknown_format",
            "target_exists",
            "write_failed",
        }
    )

    def __init__(self, code: str) -> None:
        if code not in self.CODES:
            raise ValueError("unknown snapshot code")
        super().__init__(code)
        self.code = code


def _position(seed: str, identifier: str) -> bytes:
    return sha256(bytes.fromhex(seed) + identifier.encode()).digest()


def _snapshot_code(h11: H11 | None) -> re.Pattern[str]:
    return H11_SNAPSHOT_CODE if h11 is not None else SNAPSHOT_CODE


def _acceptable(identifier: JSONValue, names: Sequence[JSONValue], h11: H11 | None) -> bool:
    """RB-14 in ordinary mode; in H11 mode (ADR-0029) opaque identifiers and any names."""
    if not isinstance(identifier, str) or not all(isinstance(n, str) and n for n in names):
        return False
    if h11 is not None:
        return bool(H11_ID.fullmatch(identifier))
    return bool(SYNTHETIC_ID.fullmatch(identifier)) and all(map(is_synthetic_name, names))


def _entry(organization: Mapping[str, JSONValue], h11: H11 | None) -> dict[str, JSONValue]:
    name: str = organization["legal_name"]
    former: list[str] = organization["former_names"]
    trade: str | None = organization["trade_name"]
    names = [name, *former, *([trade] if trade is not None else [])]
    expected_kind = "h11_ruc" if h11 is not None else "synthetic"
    if organization["id_kind"] != expected_kind or not _acceptable(organization["id"], names, h11):
        raise SnapshotError("not_synthetic")  # RB-14: nothing but synthetic entries
    return {
        "former": [{"name": item, "norm": normalize_name(item)} for item in former],
        "id": organization["id"],
        "name": name,
        "name_norm": normalize_name(name),
        "province": organization["registry_province"],
        # Inactive organisations stay, labelled, because the question says «trabaja o trabajó».
        "status": "active" if organization["registry_status"] == "active" else "inactive",
        "trade": trade,
        "trade_norm": normalize_name(trade) if trade is not None else None,
        "v18": organization["v18_group"],
        "v20": organization["v20_group"],
    }


def project(
    fingerprint: str,
    manifest: Mapping[str, JSONValue],
    organizations: Sequence[Mapping[str, JSONValue]],
    code: str,
    seed: str,
    max_bytes: int = DEFAULT_MAX_BYTES,
    h11: H11 | None = None,
) -> bytes:
    """Snapshot bytes of one verified catalogue release (pure and deterministic for a seed).

    Expects organisation views as the pipeline writes them; rows of another shape may raise
    ``KeyError`` or ``AttributeError`` here and are translated to closed codes by
    :func:`from_release`, the entry point for files (R10-09).
    """
    if not _snapshot_code(h11).fullmatch(code):
        raise SnapshotError("snapshot_code")
    if not SEED.fullmatch(seed):
        raise SnapshotError("seed")
    sources = manifest["sources"]
    if not sources or any(source["descriptor"]["mode"] != Mode.FILE.value for source in sources):
        # P2 and P3 results may be partial or truncated until V-06 and V-07 are resolved.
        raise SnapshotError("not_p1")
    entries = [_entry(organization, h11) for organization in organizations]
    if not entries or not all(_valid_entry(entry, V18, True, h11) for entry in entries):
        raise SnapshotError("invalid_release")  # R10-02, R10-05: only what the consumer accepts
    if len({entry["id"] for entry in entries}) != len(entries):
        raise SnapshotError("duplicate_identifier")
    entries.sort(key=lambda entry: _position(seed, entry["id"]))
    document: dict[str, JSONValue] = {
        "catalog": {"fingerprint": fingerprint, "release": manifest["release"]},
        "counts": {
            "entries": len(entries),
            "former_names": sum(len(entry["former"]) for entry in entries),
            "inactive": sum(1 for entry in entries if entry["status"] == "inactive"),
        },
        "entries": entries,
        "format": FORMAT,
        "groups": GROUPS,
        "normalization": {"unicode": unicodedata.unidata_version, "version": NORMALIZATION_VERSION},
        "seed": seed,
        "snapshot": code,
    }
    content = dumps(document) + b"\n"
    if len(content) > max_bytes:
        raise SnapshotError("too_large")
    return content


def from_release(
    directory: Path,
    code: str,
    seed: str,
    max_bytes: int = DEFAULT_MAX_BYTES,
    h11: H11 | None = None,
) -> bytes:
    """Snapshot of a written catalogue release.

    The directory must match its checksums, and the manifest (whose SHA-256 is the catalogue
    fingerprint recorded in the snapshot) must match the data files and their row count (R10-01).
    """
    content: bytes | None = None
    try:
        digest = verify(directory)
        manifest = json.loads((directory / MANIFEST).read_bytes())
        data = {name: (directory / name).read_bytes() for name in DATA_FILES}
        rows = [json.loads(row) for row in data["organizations.jsonl"].decode().splitlines()]
        if (
            release_code_rule(h11).fullmatch(manifest["release"])
            and manifest["files"] == {name: sha256(body).hexdigest() for name, body in data.items()}
            and manifest["counts"]["organizations"] == len(rows)
        ):
            content = project(digest, manifest, rows, code, seed, max_bytes, h11)
    except (ReleaseWriteError, OSError, ValueError, LookupError, TypeError, AttributeError):
        content = None  # translated below, never chained (ValueError covers UnicodeError)
    except RecursionError:
        content = None
    if content is None:
        raise SnapshotError("invalid_release")
    return content


def _valid_entry(
    entry: JSONValue, v18: frozenset[str], same_rules: bool, h11: H11 | None = None
) -> bool:
    def name_pair(name: JSONValue, norm: JSONValue) -> bool:
        if not isinstance(norm, str) or not _acceptable(entry["id"], [name], h11):
            return False
        if same_rules:
            return norm == normalize_name(name)
        # With another Unicode version at least the synthetic marker must survive (R10-04).
        return bool(norm) and (h11 is not None or "sintetic" in norm)

    return bool(
        isinstance(entry, dict)
        and set(entry) == ENTRY_KEYS
        and _acceptable(entry["id"], [entry["name"]], h11)
        and name_pair(entry["name"], entry["name_norm"])
        and (
            (entry["trade"] is None and entry["trade_norm"] is None)
            or name_pair(entry["trade"], entry["trade_norm"])
        )
        and isinstance(entry["former"], list)
        and all(
            isinstance(item, dict)
            and set(item) == {"name", "norm"}
            and name_pair(item["name"], item["norm"])
            for item in entry["former"]
        )
        and entry["v18"] in v18
        and (
            entry["v20"] is None
            or isinstance(entry["v20"], str)
            and V20_GROUP.fullmatch(entry["v20"])
        )
        and (
            entry["province"] is None
            or isinstance(entry["province"], str)
            and PROVINCE.fullmatch(entry["province"])
        )
        and entry["status"] in ("active", "inactive")
    )


def verify_snapshot(
    content: bytes, fingerprint: str | None = None, h11: H11 | None = None
) -> dict[str, JSONValue]:
    """Check a snapshot as its consumer must before using it; return its header.

    Fails closed: a fingerprint that differs, a format not in :data:`FORMATS` (AC28-40), a
    structure, group, name or normalisation version that is not the expected one, or bytes that
    are not the canonical rendering of their own content. Normalised forms are recomputed and
    compared only when this runtime has the snapshot's Unicode version.
    """
    if fingerprint is not None and sha256(content).hexdigest() != fingerprint:
        raise SnapshotError("fingerprint_mismatch")
    document: JSONValue = None
    try:
        document = json.loads(content.decode("utf-8"))
    except (ValueError, RecursionError):  # R10-03: deep nesting fails closed too
        document = None
    if not isinstance(document, dict) or not isinstance(document.get("format"), str):
        raise SnapshotError("malformed")
    if document["format"] not in FORMATS:
        raise SnapshotError("unknown_format")
    valid = False
    try:
        rules = document["normalization"]
        # Another Unicode version may normalise a few characters differently: the structure is
        # still checked, the normalised forms only with the same version.
        same_rules = rules["unicode"] == unicodedata.unidata_version
        entries = document["entries"]
        seed = document["seed"]
        valid = bool(
            set(document) == HEADER_KEYS
            and set(rules) == {"unicode", "version"}
            and rules["version"] == NORMALIZATION_VERSION
            and isinstance(rules["unicode"], str)
            and UNICODE_VERSION.fullmatch(rules["unicode"])
            and _snapshot_code(h11).fullmatch(document["snapshot"])
            and SEED.fullmatch(seed)
            and release_code_rule(h11).fullmatch(document["catalog"]["release"])
            and FINGERPRINT.fullmatch(document["catalog"]["fingerprint"])
            and set(document["catalog"]) == {"fingerprint", "release"}
            and document["groups"] == GROUPS
            and isinstance(entries, list)
            and entries
            and all(_valid_entry(entry, V18, same_rules, h11) for entry in entries)
            and len({entry["id"] for entry in entries}) == len(entries)
            and [entry["id"] for entry in entries]
            == sorted((entry["id"] for entry in entries), key=lambda item: _position(seed, item))
            and document["counts"]
            == {
                "entries": len(entries),
                "former_names": sum(len(entry["former"]) for entry in entries),
                "inactive": sum(1 for entry in entries if entry["status"] == "inactive"),
            }
            and all(type(value) is int for value in document["counts"].values())  # not 3.0 or True
            and dumps(document) + b"\n" == content
        )
    except (LookupError, TypeError, ValueError, AttributeError, RecursionError):
        valid = False
    if not valid:
        raise SnapshotError("malformed")
    return {key: document[key] for key in ("catalog", "counts", "format", "snapshot")}


def write_snapshot(content: bytes, target: Path) -> str:
    """Write the snapshot to a new file, never overwriting; returns its fingerprint."""
    failure: str | None = None
    created = False
    try:
        with target.open("xb") as handle:
            created = True
            handle.write(content)
            handle.flush()
            os.fsync(handle.fileno())
    except FileExistsError:
        failure = "target_exists"
    except OSError:
        failure = "write_failed"
    if failure is not None:
        if created:
            target.unlink(missing_ok=True)  # never leave a partial snapshot behind
        raise SnapshotError(failure)
    return sha256(content).hexdigest()
