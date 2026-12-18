"""L0 (S0 v0.4 §5.1): batch manifest and file integrity at byte level only (N0).

Nothing here decodes or splits the CSV. A refusal happens before the campaign is consulted
and is never counted (NC-07); its message never repeats any received value.
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import re
from dataclasses import dataclass

MANIFEST_FORMAT = "SYN-BATCH-MANIFEST-v1"
MAX_FILE_BYTES = 2 * 1024 * 1024
MAX_MANIFEST_BYTES = 16 * 1024
MAX_ROWS = 1000
MAX_COLUMNS = 128
UTF8_BOM = b"\xef\xbb\xbf"
_KEYS = frozenset(
    {
        "format",
        "campaign",
        "batch_code",
        "instrument_version",
        "file_sha256",
        "file_bytes",
        "rows",
        "columns",
        "dataset_kind",
    }
)
_CAMPAIGN = re.compile(r"SYN-[A-Za-z0-9][A-Za-z0-9._-]{0,126}", re.ASCII)
_BATCH = re.compile(r"SYN-BATCH-[A-Za-z0-9._-]{1,64}", re.ASCII)
_SHA256 = re.compile(r"[0-9a-f]{64}", re.ASCII)


class ManifestRejected(ValueError):
    """L0 refusal: the attempt does not reach the campaign and is not counted."""

    def __init__(self) -> None:
        super().__init__("Manifiesto del lote rechazado por integridad")


@dataclass(frozen=True)
class BatchManifest:
    campaign: str
    batch_code: str
    instrument_version: str
    file_sha256: str
    file_bytes: int
    rows: int
    columns: tuple[str, ...]

    @property
    def file_digest(self) -> bytes:
        return bytes.fromhex(self.file_sha256)


def _unique_pairs(pairs: list[tuple[str, object]]) -> dict[str, object]:
    keys = [key for key, _ in pairs]
    if len(set(keys)) != len(keys):
        raise ManifestRejected()
    return dict(pairs)


def _no_constant(_: str) -> object:
    raise ManifestRejected()  # NaN, Infinity and -Infinity


def _integer(value: object, low: int, high: int) -> int:
    if type(value) is not int or not low <= value <= high:
        raise ManifestRejected()
    return value


def _text(value: object, pattern: re.Pattern[str]) -> str:
    if not isinstance(value, str) or not pattern.fullmatch(value):
        raise ManifestRejected()
    return value


def read_manifest(raw: bytes, *, campaign: str) -> BatchManifest:
    """Parse and check the manifest; ``campaign`` is the target given to the command."""
    if not _CAMPAIGN.fullmatch(campaign) or len(raw) > MAX_MANIFEST_BYTES:
        raise ManifestRejected()
    if raw.startswith(UTF8_BOM):
        raise ManifestRejected()
    try:
        data = json.loads(
            raw.decode("utf-8"), object_pairs_hook=_unique_pairs, parse_constant=_no_constant
        )
    except (UnicodeDecodeError, json.JSONDecodeError, RecursionError):
        raise ManifestRejected() from None
    if not isinstance(data, dict) or data.keys() != _KEYS:
        raise ManifestRejected()
    if data["format"] != MANIFEST_FORMAT or data["dataset_kind"] != "synthetic":
        raise ManifestRejected()
    if _text(data["campaign"], _CAMPAIGN) != campaign:
        raise ManifestRejected()
    version = data["instrument_version"]
    # Its recognition is decided under the campaign lock (E-01), never here.
    if not isinstance(version, str) or not 1 <= len(version) <= 128:
        raise ManifestRejected()
    columns = data["columns"]
    if (
        not isinstance(columns, list)
        or not 1 <= len(columns) <= MAX_COLUMNS
        or any(not isinstance(c, str) or not 1 <= len(c) <= 64 for c in columns)
        or len(set(columns)) != len(columns)
    ):
        raise ManifestRejected()
    # Only the shape of `columns` is checked here; comparing it with the header is N1 (L7).
    return BatchManifest(
        campaign=campaign,
        batch_code=_text(data["batch_code"], _BATCH),
        instrument_version=version,
        file_sha256=_text(data["file_sha256"], _SHA256),
        file_bytes=_integer(data["file_bytes"], 1, MAX_FILE_BYTES),
        rows=_integer(data["rows"], 1, MAX_ROWS),
        columns=tuple(columns),
    )


def verify_file(manifest: BatchManifest, data: bytes) -> None:
    """Size and SHA-256 of the raw bytes (N0); computing the digest interprets nothing."""
    if (
        len(data) > MAX_FILE_BYTES
        or len(data) != manifest.file_bytes
        or hashlib.sha256(data).hexdigest() != manifest.file_sha256
    ):
        raise ManifestRejected()


def build_manifest(
    data: bytes, *, campaign: str, batch_code: str, instrument_version: str, columns: list[str]
) -> bytes:
    """Canonical manifest for synthetic fixtures and the reference batch (sorted keys).

    Used by the producer of a synthetic file, never by the import path.
    """
    rows = len(list(csv.reader(io.StringIO(data.decode("utf-8"), newline="")))) - 1
    body = {
        "format": MANIFEST_FORMAT,
        "campaign": campaign,
        "batch_code": batch_code,
        "instrument_version": instrument_version,
        "file_sha256": hashlib.sha256(data).hexdigest(),
        "file_bytes": len(data),
        "rows": rows,
        "columns": columns,
        "dataset_kind": "synthetic",
    }
    return json.dumps(body, sort_keys=True, ensure_ascii=True, separators=(",", ":")).encode()
