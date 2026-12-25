"""Shared normalisation of names and identifiers (ADR-0011 extended by ADR-0028 D28-06, R0/S0).

The same routine must run in HERMES and, from HER-10, on the participant's device; the shared
vector ``tests/fixtures/ued/normalization-vectors.json`` pins its behaviour.

``UED-NORM-3`` (O-15) is defined only with operations a browser has with the same meaning, so
the device can apply it literally::

    value.toLowerCase().normalize("NFD")
         .replace(/\\p{M}/gu, "")
         .replace(/[\\p{P}\\p{S}\\p{Z}\\p{C}]/gu, " ")
         .split(" ").filter(Boolean).join(" ")

Both sides depend on their Unicode version, which the manifests record.
"""

from __future__ import annotations

import re
import unicodedata

SYNTHETIC_MARKER = "sintetic"
# UED-NORM-1: HER-08 as committed in 93d3705. UED-NORM-2: «SA» and «SAS» without dots (O-10).
# UED-NORM-3: default lower case instead of casefold, and every mark (category M) dropped instead
# of the characters with a combining class, as a browser can do (O-15, HER-10a).
NORMALIZATION_VERSION = "UED-NORM-3"
_IDENTIFIER = re.compile(r"SYN([0-9]{10})([0-9]{3})?")
_IDENTIFIER_NOISE = frozenset(" \t-.")

# Recognised legal-form suffixes on the normalised name, longest first. The list is synthetic
# and provisional: the real forms require legal verification (design §5.2).
LEGAL_FORMS: tuple[tuple[str, str], ...] = (
    ("s a s", "SAS"),
    ("cia ltda", "CIA_LTDA"),
    ("s a", "SA"),
    ("c a", "CA"),
    ("ltda", "LTDA"),
    ("sas", "SAS"),
    ("sa", "SA"),
    ("ep", "EP"),
)


def normalize_name(value: str) -> str:
    """Lower case, drop marks, turn punctuation, symbols, separators and controls into spaces."""
    kept: list[str] = []
    for char in unicodedata.normalize("NFD", value.lower()):
        kind = unicodedata.category(char)[0]
        if kind != "M":
            kept.append(" " if kind in "PSZC" else char)
    return " ".join(part for part in "".join(kept).split(" ") if part)


def legal_form(normalized: str) -> str | None:
    """Legal-form code recognised at the end of a normalised name; the name keeps it."""
    padded = f" {normalized}"
    for suffix, code in LEGAL_FORMS:
        if padded.endswith(f" {suffix}"):
            return code
    return None


def is_synthetic_name(value: str) -> bool:
    """ADR-0010: synthetic names carry «SINTÉTICA» (or «SINTÉTICO»)."""
    return SYNTHETIC_MARKER in normalize_name(value)


def clean(value: str) -> str:
    """Original value as stored: NFC and surrounding whitespace removed, nothing else."""
    return unicodedata.normalize("NFC", value).strip()


def canonical_identifier(raw: str) -> tuple[str, str | None] | None:
    """``SYN`` + 10 digits, tolerating spaces, hyphens, dots, case and an establishment suffix.

    Returns ``(identifier, establishment code or None)`` or ``None`` when malformed. Digits are
    never given a meaning (DU-01).
    """
    compact = "".join(char for char in raw if char not in _IDENTIFIER_NOISE).upper()
    match = _IDENTIFIER.fullmatch(compact)
    if match is None:
        return None
    return f"SYN{match.group(1)}", match.group(2)
