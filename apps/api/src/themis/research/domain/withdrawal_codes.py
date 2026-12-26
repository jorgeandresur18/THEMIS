"""Withdrawal codes (ADR-0021 §8.1, ADR-0026).

A code carries 128 bits and a 16-bit check group, so that a typing error is detected locally
without asking the database (which never says whether a code exists). Only ``sha256`` of the
canonical code crosses the database boundary; the code is never stored or logged.

Channel C codes are random (``new_code``). Channel A codes are derived from the K02 with a
secret of the scientific profile (``derived_code``, ADR-0027 D27-03, Proposed): a retry with
the same K02 gets the same code back, while the database, which keeps only ``sha256(K02)`` and
``sha256(code)``, cannot rebuild any code even with that secret.

ADR-0033 (Proposed): each dataset kind has its own namespace. Synthetic codes keep ``SYN-RET-``
and their derivation label byte for byte; codes shown to real participants read ``THM-RET-`` and
use their own label, so no code of one kind is ever valid in the other.
"""

from __future__ import annotations

import hashlib
import hmac
import re
import secrets

NAMESPACES = ("SYN", "THM")
PREFIX = "SYN-RET-"
# Domain separation of the derivation; a new label is a new derivation (never reuse one).
DERIVATION_LABEL = b"SYN-RET-v1|"
CODE_KEY_BYTES = 32
_GROUPS = 9  # eight groups of random bits and one check group, four hex digits each
_INPUT = re.compile(r"[0-9A-Fa-f]{36}", re.ASCII)
_SEPARATORS = re.compile(r"[\s-]+")


def _prefix(namespace: str) -> str:
    if namespace not in NAMESPACES:
        raise ValueError("Espacio de códigos de retiro desconocido")
    return f"{namespace}-RET-"


def _check(body: str, namespace: str = "SYN") -> str:
    return hashlib.sha256(f"{_prefix(namespace)}{body}".encode("ascii")).hexdigest()[:4]


def _format(hex36: str, namespace: str = "SYN") -> str:
    return _prefix(namespace) + "-".join(hex36[i : i + 4] for i in range(0, 4 * _GROUPS, 4))


def new_code(namespace: str = "SYN") -> str:
    body = secrets.token_hex(16)
    return _format(body + _check(body, namespace), namespace)


def derived_code(key: bytes, k02: str, namespace: str = "SYN") -> str:
    """The channel A code of a K02: the first 128 bits of HMAC-SHA256(key, label + K02)."""
    if len(key) != CODE_KEY_BYTES:
        raise ValueError("Clave de derivación no válida")
    label = f"{_prefix(namespace)}v1|".encode("ascii")
    body = hmac.new(key, label + k02.encode("ascii"), hashlib.sha256).hexdigest()[:32]
    return _format(body + _check(body, namespace), namespace)


def canonical_code(value: object, namespace: str = "SYN") -> str | None:
    """The canonical form of a typed code, or None if its shape or check group is wrong.

    Case, spaces and hyphens are ignored; the prefix of this namespace may be omitted.
    """
    if not isinstance(value, str) or len(value) > 128:
        return None
    compact = _SEPARATORS.sub("", value)
    marker = _prefix(namespace).replace("-", "")
    if compact.upper().startswith(marker):
        compact = compact[len(marker) :]
    if not _INPUT.fullmatch(compact):
        return None
    compact = compact.lower()
    body, check = compact[:32], compact[32:]
    if not secrets.compare_digest(check, _check(body, namespace)):
        return None
    return _format(compact, namespace)


def code_digest(code: str) -> bytes:
    """SHA-256 of the ASCII bytes of a canonical code."""
    return hashlib.sha256(code.encode("ascii")).digest()
