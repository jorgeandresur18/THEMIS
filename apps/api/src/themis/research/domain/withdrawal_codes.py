"""Withdrawal codes (ADR-0021 §8.1, ADR-0026).

A code carries 128 bits and a 16-bit check group, so that a typing error is detected locally
without asking the database (which never says whether a code exists). Only ``sha256`` of the
canonical code crosses the database boundary; the code is never stored or logged.

Channel C codes are random (``new_code``). Channel A codes are derived from the K02 with a
secret of the scientific profile (``derived_code``, ADR-0027 D27-03, Proposed): a retry with
the same K02 gets the same code back, while the database, which keeps only ``sha256(K02)`` and
``sha256(code)``, cannot rebuild any code even with that secret.
"""

from __future__ import annotations

import hashlib
import hmac
import re
import secrets

PREFIX = "SYN-RET-"
# Domain separation of the derivation; a new label is a new derivation (never reuse one).
DERIVATION_LABEL = b"SYN-RET-v1|"
CODE_KEY_BYTES = 32
_COMPACT_PREFIX = "SYNRET"
_GROUPS = 9  # eight groups of random bits and one check group, four hex digits each
_INPUT = re.compile(r"[0-9A-Fa-f]{36}", re.ASCII)
_SEPARATORS = re.compile(r"[\s-]+")


def _check(body: str) -> str:
    return hashlib.sha256(f"{PREFIX}{body}".encode("ascii")).hexdigest()[:4]


def _format(hex36: str) -> str:
    return PREFIX + "-".join(hex36[i : i + 4] for i in range(0, 4 * _GROUPS, 4))


def new_code() -> str:
    body = secrets.token_hex(16)
    return _format(body + _check(body))


def derived_code(key: bytes, k02: str) -> str:
    """The channel A code of a K02: the first 128 bits of HMAC-SHA256(key, label + K02)."""
    if len(key) != CODE_KEY_BYTES:
        raise ValueError("Clave de derivación no válida")
    body = hmac.new(key, DERIVATION_LABEL + k02.encode("ascii"), hashlib.sha256).hexdigest()[:32]
    return _format(body + _check(body))


def canonical_code(value: object) -> str | None:
    """The canonical form of a typed code, or None if its shape or check group is wrong.

    Case, spaces and hyphens are ignored; the prefix may be omitted.
    """
    if not isinstance(value, str) or len(value) > 128:
        return None
    compact = _SEPARATORS.sub("", value)
    if compact.upper().startswith(_COMPACT_PREFIX):
        compact = compact[len(_COMPACT_PREFIX) :]
    if not _INPUT.fullmatch(compact):
        return None
    compact = compact.lower()
    body, check = compact[:32], compact[32:]
    if not secrets.compare_digest(check, _check(body)):
        return None
    return _format(compact)


def code_digest(code: str) -> bytes:
    """SHA-256 of the ASCII bytes of a canonical code."""
    return hashlib.sha256(code.encode("ascii")).digest()
