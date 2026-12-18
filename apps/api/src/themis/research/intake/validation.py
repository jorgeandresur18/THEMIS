"""N3 (interpretation) of a channel C batch: E-05 to E-08 with the anchored version.

The admitted consent version is checked by the database under the campaign lock; here only
its explicit affirmation and its syntax. Errors carry positions and rules, never values.
"""

from __future__ import annotations

import hashlib
import re
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Protocol

from ..domain.catalog import syn_cat_v1
from ..domain.instrument import STATE_CODES, Item, VersionEntry
from ..domain.rules import Rejection, validate_record
from .manifest import BatchManifest
from .parser import ParsedBatch, RowError

_SYNTHETIC = re.compile(r"SYN-[A-Za-z0-9][A-Za-z0-9._-]{0,126}", re.ASCII)
_CATALOG = syn_cat_v1()
MAX_REPORTED_ERRORS = 100


class VersionSpec(Protocol):
    """An approved, anchored and representable instrument version (storage.versions)."""

    @property
    def code(self) -> str: ...

    @property
    def items(self) -> Mapping[str, Item]: ...

    @property
    def entry(self) -> VersionEntry: ...

    @property
    def consent_placeholder(self) -> str: ...


def usable(version: VersionSpec | None) -> bool:
    return version is not None and version.entry.catalog_version == _CATALOG.catalog_version


@dataclass(frozen=True)
class ContentVerdict:
    ok: bool
    errors: tuple[RowError, ...]
    rows: tuple[dict[str, object], ...]  # payload for admit_batch; empty if not ok


def _answers(record: Mapping[str, str], items: Mapping[str, Item]) -> dict[str, object]:
    answers: dict[str, object] = {}
    for variable, item in items.items():
        raw = record[variable]
        answers[variable] = tuple(raw.split("+")) if item.multi and raw not in STATE_CODES else raw
    return answers


def validate_content(
    parsed: ParsedBatch, manifest: BatchManifest, version: VersionSpec
) -> ContentVerdict:
    errors: list[RowError] = []
    rows: list[dict[str, object]] = []
    seen: dict[str, tuple[str, ...]] = {}
    registry = {version.code: version.entry}
    for position, record in parsed.records():
        key = record["K02"]
        if record["M01a"] != manifest.instrument_version or record["M01a"] != version.code:
            errors.append(RowError("E-05", position, parsed.header.index("M01a") + 1))
            continue
        if record["consent_affirmed"] != "yes" or not _SYNTHETIC.fullmatch(record["M01b"]):
            errors.append(RowError("E-06", position))
            continue
        if not _SYNTHETIC.fullmatch(key):
            errors.append(RowError("E-08", position, parsed.header.index("K02") + 1))
            continue
        content = tuple(record[column] for column in parsed.header)
        if seen.setdefault(key, content) != content:
            errors.append(RowError("E-08", position, parsed.header.index("K02") + 1))
            continue
        answers = _answers(record, version.items)
        row = {
            **answers,
            "M01a": version.code,
            "M01b": version.consent_placeholder,
            "K01": "SYN-VALIDATION",
            "K02": key,
        }
        try:
            validate_record(row, _CATALOG, registry, items=version.items)
        except Rejection as rejection:
            errors.append(RowError(f"E-07 {rejection.rule}", position))
            continue
        rows.append(
            {
                "k02_digest": hashlib.sha256(key.encode("ascii")).hexdigest(),
                "consent_affirmed": True,
                "consent_version": record["M01b"],
                "instrument_version": version.code,
                "answers": {k: list(v) if isinstance(v, tuple) else v for k, v in answers.items()},
            }
        )
    if errors:
        return ContentVerdict(False, tuple(errors[:MAX_REPORTED_ERRORS]), ())
    return ContentVerdict(True, (), tuple(rows))
