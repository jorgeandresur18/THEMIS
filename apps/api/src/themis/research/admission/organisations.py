"""Stable internal organisation reference of channel A (029, ADR-0031, Proposed; R0/S0 only).

Only on the «selected» route of Q16, and only in a campaign of S1 v0.2 that pins an H11 snapshot,
the browser sends the identifier (RUC) of the organisation it confirmed. This module:

- accepts it only if it belongs to that pinned snapshot (the minimised and authorised SRI list,
  whose bytes must reproduce the campaign's SHA-256) AND its third digit is that of a company
  (6 public, 9 private): never a natural person's RUC;
- derives ``ORG-<128 bits of HMAC-SHA256>`` with an independent key (``RESEARCH_FORM_ORG_KEY``),
  stable across campaigns, versions and snapshots;
- never stores, logs or returns the RUC. The reference goes outside the scientific answers
  (``corpus.responses.organisation_ref``), readable by no application or analysis role.

Linking a reference back to the SRI needs the key and the list: no function does it, and no
organisation-level publication, ranking or analysis is enabled (ADR-0031 D31-05).
"""

from __future__ import annotations

import hashlib
import hmac
import re
from pathlib import Path

ORG_KEY_BYTES = 32
_LABEL = b"THEMIS-ORG-REF-v1\x00"
_RUC = re.compile(r"[0-9]{13}", re.ASCII)
_COMPANY_THIRD_DIGIT = frozenset("69")
# Keys of the snapshot are sorted and JSON escapes quotes inside strings, so this sequence only
# matches the ``id`` member of an entry, never text inside a name.
_ENTRY_ID = re.compile(rb'"id":"(?:SYN)?([0-9]{13})"')
_CHUNK = 1 << 22


def organisation_ref(key: bytes, ruc: str) -> str:
    """The pseudonymous reference; the RUC is only an input to the keyed hash."""
    if len(key) != ORG_KEY_BYTES:
        raise ValueError("Clave de referencia empresarial no válida")
    digest = hmac.new(key, _LABEL + ruc.encode("ascii"), hashlib.sha256).hexdigest()
    return f"ORG-{digest[:32]}"


def company_ruc(value: object, members: frozenset[str]) -> str | None:
    """The RUC if it is a company identifier of the pinned list; otherwise ``None``."""
    if (
        isinstance(value, str)
        and _RUC.fullmatch(value)
        and value[2] in _COMPANY_THIRD_DIGIT
        and value in members
    ):
        return value
    return None


def load_members(path: Path, fingerprint: str) -> frozenset[str] | None:
    """Identifiers of the pinned snapshot, read by blocks; ``None`` if the bytes differ.

    The SHA-256 of the whole file must equal the campaign's pin (AC28-14), so the list that
    validates is exactly the one participants searched. Only identifiers are kept in memory.
    """
    digest = hashlib.sha256()
    members: set[str] = set()
    tail = b""
    try:
        with path.open("rb") as handle:
            while chunk := handle.read(_CHUNK):
                digest.update(chunk)
                data = tail + chunk
                cut = data.rfind(b"}") + 1
                members.update(m.group(1).decode("ascii") for m in _ENTRY_ID.finditer(data, 0, cut))
                tail = data[cut:]
    except OSError:
        return None
    if not hmac.compare_digest(digest.hexdigest(), fingerprint) or not members:
        return None
    return frozenset(members)
