"""Dataset profiles of a scientific cluster (Puerta B, ADR-0033, Proposed).

Every scientific cluster holds exactly one kind of data, fixed when it is migrated from the name
of its database (r0010_dataset_profile) and enforced by the database itself:

- ``synthetic``: ``themis_research_test``, codes ``SYN-``; the only profile of R0/S0.
- ``real_check``: ``themis_research_realcheck``, codes ``THM-CHECK-``. Real profile rules with
  fabricated test answers only, in a disposable cluster that is never promoted or restored into
  production (verification of the real profile; no person ever answers it).
- ``real``: ``themis_research_real``, codes ``THM-`` (never ``THM-CHECK-``). Real responses, only
  through a campaign whose opening the database refuses without a recorded R1 authorisation.

A process states its profile with the value of its mode variable (``RESEARCH_*_MODE``); anything
else disables it. Standard library only.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Literal

Kind = Literal["synthetic", "real"]
Purpose = Literal["test", "verification", "production"]


@dataclass(frozen=True)
class DatasetProfile:
    mode: str
    kind: Kind
    purpose: Purpose
    database: str
    # Namespace of every scientific code stored in the cluster (domain instrument.synthetic_code).
    code_prefix: str
    # Visible withdrawal codes and their derivation label (never stored: only their digest).
    withdrawal_namespace: str

    def is_code(self, value: object) -> bool:
        return isinstance(value, str) and _CODE[self.mode].fullmatch(value) is not None

    def code(self, value: object) -> str | None:
        return value if isinstance(value, str) and self.is_code(value) else None

    @property
    def campaign(self) -> re.Pattern[str]:
        return _CAMPAIGN[self.mode]

    @property
    def real(self) -> bool:
        return self.kind == "real"


SYNTHETIC = DatasetProfile(
    "synthetic_test", "synthetic", "test", "themis_research_test", "SYN-", "SYN"
)
REAL_CHECK = DatasetProfile(
    "real_check", "real", "verification", "themis_research_realcheck", "THM-CHECK-", "THM"
)
REAL = DatasetProfile("real_r1", "real", "production", "themis_research_real", "THM-", "THM")
PROFILES: tuple[DatasetProfile, ...] = (SYNTHETIC, REAL_CHECK, REAL)

_TAIL = r"[A-Za-z0-9][A-Za-z0-9._-]{0,126}"
# The two fingerprint algorithms keep their historical names in every profile: they name the
# hashing procedure, never data (ADR-0033 D33-04).
_ALGORITHM = r"SYN-FP-[12]"
_CODE: dict[str, re.Pattern[str]] = {
    SYNTHETIC.mode: re.compile(rf"SYN-{_TAIL}", re.ASCII),
    REAL_CHECK.mode: re.compile(rf"THM-CHECK-{_TAIL}|{_ALGORITHM}", re.ASCII),
    REAL.mode: re.compile(rf"THM-(?!CHECK-){_TAIL}|{_ALGORITHM}", re.ASCII),
}
_CAMPAIGN: dict[str, re.Pattern[str]] = {
    p.mode: re.compile(
        rf"{re.escape(p.code_prefix)}CAMP-[A-Za-z0-9][A-Za-z0-9._-]{{0,63}}", re.ASCII
    )
    for p in PROFILES
}


def profile_for_mode(value: object) -> DatasetProfile | None:
    """The profile a mode variable selects, or ``None`` (the process stays disabled)."""
    return next((p for p in PROFILES if p.mode == value), None)


def profile_for_database(name: object) -> DatasetProfile | None:
    return next((p for p in PROFILES if p.database == name), None)
