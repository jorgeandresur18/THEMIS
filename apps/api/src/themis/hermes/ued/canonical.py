"""UED-CANON v1: the only shape in which data enters the directory (ADR-0028 D28-12, R0/S0).

Natural persons cannot be represented: :class:`OrganizationClass` has no such member. Invariants
fail with a closed :class:`Reason` and never echo the offending value.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from enum import StrEnum

from themis.hermes.ued.normalize import is_synthetic_name

CANONICAL_VERSION = "UED-CANON v1"
SYNTHETIC_ID = re.compile(r"SYN[0-9]{10}")
# H11 mode only (ADR-0029 D29-07): the whole RUC, opaque; ``SYN`` keeps the tests synthetic.
H11_ID = re.compile(r"(?:SYN)?[0-9]{13}")
ID_PATTERNS = {"synthetic": SYNTHETIC_ID, "h11_ruc": H11_ID}
ESTABLISHMENT_CODE = re.compile(r"[0-9]{3}")
PROVINCE = re.compile(r"SYN-PROV-[0-9]{2}")
CANTON = re.compile(r"SYN-CANT-[0-9]{4}")
ACTIVITY = re.compile(r"[A-U][0-9]{4}(?:\.[0-9]{2})?")
NATURE_CODE = re.compile(r"[A-Z0-9_]{1,16}")
ACTIVITY_SCHEME = "CIIU 4.1"
MAX_NAME = 300
# 025-H: the SRI catastro has legal names of up to 812 characters (104 RUC nationally, all of
# whose rows would be lost at 300). H11 records only; the ordinary limit does not change.
MAX_NAME_H11 = 1000
MAX_FORMER_NAMES = 5


class OrganizationClass(StrEnum):
    COMPANY = "company"
    PUBLIC_ENTITY = "public_entity"
    EPS_ORGANIZATION = "eps_organization"
    NONPROFIT = "nonprofit"
    OTHER_NON_NATURAL = "other_non_natural"


class RegistryStatus(StrEnum):
    ACTIVE = "active"
    SUSPENDED = "suspended"
    CLOSED = "closed"
    # 025-H: not active, without the source stating a suspension or a closure (SRI «PASIVO»).
    # Only the H11 vocabulary maps to it; no ordinary source does.
    INACTIVE = "inactive"


class EstablishmentKind(StrEnum):
    MAIN = "main"
    BRANCH = "branch"
    OTHER = "other"


class Reason(StrEnum):
    """Closed list of row rejection reasons; only their counts are ever recorded."""

    NATURAL_PERSON = "natural_person"
    UNKNOWN_CLASS = "unknown_class"
    MISSING_IDENTIFIER = "missing_identifier"
    INVALID_IDENTIFIER = "invalid_identifier"
    INVALID_VALUE = "invalid_value"
    NOT_SYNTHETIC = "not_synthetic"
    MALFORMED_ROW = "malformed_row"
    CONFLICTING_DUPLICATE = "conflicting_duplicate"
    # Row of an identifier excluded in this release because some row of some source declared it a
    # natural person or an unknown class (verification of HER-08, O-3).
    EXCLUDED_IDENTIFIER = "excluded_identifier"
    # Establishment of a registry without the owner's identifier: never linked (AC28-10).
    UNLINKED_ESTABLISHMENT = "unlinked_establishment"
    # Identifier stated only by sources that are neither minimised nor the declared classifier
    # of the release: it has no positive classification it can be trusted with (V-01).
    UNCLASSIFIED_IDENTIFIER = "unclassified_identifier"


# Reasons whose identifier is excluded from the whole release, in every source.
EXCLUDING_REASONS = frozenset({Reason.NATURAL_PERSON, Reason.UNKNOWN_CLASS})


class CanonicalError(ValueError):
    def __init__(self, reason: Reason) -> None:
        super().__init__(reason.value)
        self.reason = reason


@dataclass(frozen=True)
class Rejection:
    reason: Reason
    # Only for EXCLUDING_REASONS: the canonical identifier to exclude. Kept in memory during one
    # build, never compared, printed, logged or written.
    excluded_id: str | None = field(default=None, repr=False, compare=False)


@dataclass(frozen=True)
class Establishment:
    code: str
    kind: EstablishmentKind
    status: RegistryStatus
    province: str | None = None
    canton: str | None = None

    def __post_init__(self) -> None:
        if (
            not ESTABLISHMENT_CODE.fullmatch(self.code)
            or (self.province is not None and not PROVINCE.fullmatch(self.province))
            or (self.canton is not None and not CANTON.fullmatch(self.canton))
        ):
            raise CanonicalError(Reason.INVALID_VALUE)


@dataclass(frozen=True)
class CanonicalRecord:
    id: str
    organization_class: OrganizationClass
    legal_name: str
    registry_status: RegistryStatus
    trade_name: str | None = None
    former_names: tuple[str, ...] = ()
    source_nature_code: str | None = None
    activity_code: str | None = None
    activity_scheme: str | None = None
    registry_province: str | None = None
    establishments: tuple[Establishment, ...] = ()
    id_kind: str = "synthetic"

    def __post_init__(self) -> None:
        pattern = ID_PATTERNS.get(self.id_kind)
        if pattern is None or not pattern.fullmatch(self.id):
            raise CanonicalError(Reason.INVALID_IDENTIFIER)
        names = [self.legal_name, *self.former_names]
        if self.trade_name is not None:
            names.append(self.trade_name)
        limit = MAX_NAME_H11 if self.id_kind == "h11_ruc" else MAX_NAME
        if len(self.former_names) > MAX_FORMER_NAMES or any(
            not name or len(name) > limit or name != name.strip() for name in names
        ):
            raise CanonicalError(Reason.INVALID_VALUE)
        # Only H11 records (accepted only by an activated H11 build) may carry real names.
        if self.id_kind == "synthetic" and not all(is_synthetic_name(name) for name in names):
            raise CanonicalError(Reason.NOT_SYNTHETIC)
        if (self.activity_code is None) != (self.activity_scheme is None) or (
            self.activity_code is not None and not ACTIVITY.fullmatch(self.activity_code)
        ):
            raise CanonicalError(Reason.INVALID_VALUE)
        if self.source_nature_code is not None and not NATURE_CODE.fullmatch(
            self.source_nature_code
        ):
            raise CanonicalError(Reason.INVALID_VALUE)
        if self.registry_province is not None and not PROVINCE.fullmatch(self.registry_province):
            raise CanonicalError(Reason.INVALID_VALUE)
        codes = [establishment.code for establishment in self.establishments]
        if codes != sorted(set(codes)):
            raise CanonicalError(Reason.INVALID_VALUE)
