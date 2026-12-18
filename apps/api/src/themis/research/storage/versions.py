"""Resolve the instrument version to validate against: approved, immutable and anchored."""

from __future__ import annotations

import hashlib
from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType

from sqlalchemy import Engine, text
from sqlalchemy.exc import SQLAlchemyError

from ..domain.instrument import Item, VersionEntry, instrument_from_payload
from ..domain.rules import require_supported_items

_APPROVED = text("""
    SELECT code, kind, algorithm, canonical_payload, fingerprint, dictionary_code, catalog_code
    FROM instrument.approved_versions WHERE code = :code
""")
# Placeholder consent for the validator only; the database checks the declared consent and its
# binding to the campaign under the campaign lock.
_CONSENT_PLACEHOLDER = "SYN-CONSENT-validation"


@dataclass(frozen=True)
class AnchoredInstrument:
    code: str
    items: Mapping[str, Item]
    entry: VersionEntry
    consent_placeholder: str = _CONSENT_PLACEHOLDER


class AnchoredVersions:
    """Look up a version in ``instrument.approved_versions`` (readable by research_app).

    A version is usable only if it is approved now, is an instrument, appears in the anchors
    pinned when the process started, and its stored payload reproduces the pinned fingerprint
    and re-encodes canonically. Draft, retired, unknown or unanchored versions, and versions
    whose rules the validator cannot represent, resolve to ``None``; the database then
    applies the admission matrix without any answers. There is no fallback to S0 v0.2.
    """

    def __init__(self, engine: Engine, pinned: Mapping[str, tuple[str, str]]) -> None:
        self._engine = engine
        self._pinned = MappingProxyType(dict(pinned))

    def resolve(self, code: str | None) -> AnchoredInstrument | None:
        if code is None or code.startswith("algorithm:") or code not in self._pinned:
            return None
        algorithm, fingerprint = self._pinned[code]
        try:
            with self._engine.connect() as connection:
                row = connection.execute(_APPROVED, {"code": code}).one_or_none()
        except SQLAlchemyError:
            return None
        if row is None:
            return None
        payload = bytes(row.canonical_payload)
        if (
            row.kind != "instrument"
            or row.algorithm != algorithm
            or row.fingerprint != fingerprint
            or hashlib.sha256(payload).hexdigest() != fingerprint
        ):
            return None
        try:
            parsed = instrument_from_payload(payload, algorithm=algorithm)
            # Never validate a version whose rules this validator cannot represent.
            require_supported_items(parsed.items)
        except ValueError:  # includes UnsupportedInstrument
            return None
        if (
            parsed.version != code
            or parsed.catalog != row.catalog_code
            or parsed.dictionary != row.dictionary_code
        ):
            return None
        return AnchoredInstrument(
            code,
            MappingProxyType({item.variable: item for item in parsed.items}),
            VersionEntry(
                code, frozenset({_CONSENT_PLACEHOLDER}), parsed.catalog, fingerprint, algorithm
            ),
        )
