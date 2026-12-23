"""Shared normalisation of names and identifiers (ADR-0011 extended by ADR-0028 D28-06, R0/S0).

The same routine must run in HERMES and, from HER-10, on the participant's device; the shared
vector ``tests/fixtures/ued/normalization-vectors.json`` pins its behaviour.
"""

from __future__ import annotations

import re
import unicodedata

SYNTHETIC_MARKER = "sintetic"
# UED-NORM-1: HER-08 as committed in 93d3705. UED-NORM-2: «SA» and «SAS» without dots (O-10).
NORMALIZATION_VERSION = "UED-NORM-2"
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
    """Case-fold, drop combining marks, turn punctuation, symbols and controls into spaces."""
    decomposed = unicodedata.normalize("NFD", value.casefold())
    kept: list[str] = []
    for char in decomposed:
        if unicodedata.combining(char):
            continue
        kept.append(" " if unicodedata.category(char)[0] in "PSZC" else char)
    return " ".join("".join(kept).split())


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
