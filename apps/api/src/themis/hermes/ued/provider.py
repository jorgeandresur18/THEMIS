"""Common provider interface (ADR-0028 D28-12, accepted for R0/S0; design §13).

Every provider, whatever its mode, only describes itself, acquires one raw delivery and maps it
into canonical records or rejections. Providers never write to the directory: the common pipeline
does. P1 (legitimately obtained file) is enabled for synthetic files. Since HER-09, P2 and P3
are enabled only against the local simulators (synthetic licence, loopback origin); any other
origin keeps them disabled and the descriptor is refused here.
"""

from __future__ import annotations

import re
from collections.abc import Iterator
from dataclasses import dataclass, field
from datetime import date
from enum import StrEnum
from pathlib import Path
from typing import Protocol

from themis.hermes.ued.canonical import CanonicalRecord, Rejection
from themis.hermes.ued.contract import Contract

SOURCE_CODE = re.compile(r"SYN-[A-Z0-9]{2,16}")
PUBLISHED_VERSION = re.compile(r"[A-Za-z0-9._-]{1,40}")


class Mode(StrEnum):
    FILE = "P1_file"
    DISTRIBUTION = "P2_distribution"
    SERVICE = "P3_service"


# P1 is enabled for synthetic files. P2 and P3 are enabled only against the local simulators of
# HER-09: a synthetic licence and a loopback origin (``SIMULATED_ORIGIN``). Any other origin,
# HTTPS included, keeps them disabled; a real P2 or P3 needs written authorisation of the
# source, D-40, legal review, external network authorisation and a revision of ADR-0028.
ENABLED_MODES = frozenset({Mode.FILE, Mode.DISTRIBUTION, Mode.SERVICE})
SIMULATED_ORIGIN = re.compile(r"http://127\.0\.0\.1:([1-9][0-9]{3,4})(/[A-Za-z0-9/_.-]{0,120})")


class LicenseStatus(StrEnum):
    UNVERIFIED = "unverified"
    PERMITTED = "permitted"
    SYNTHETIC = "synthetic"
    REVOKED = "revoked"


@dataclass(frozen=True)
class Descriptor:
    source_code: str
    institution: str
    dataset: str
    mode: Mode
    license_status: LicenseStatus
    terms_reference: str
    contract: Contract
    terms_verified_on: date | None = None
    origin: str | None = None

    def violations(self, h11_sources: frozenset[str] = frozenset()) -> tuple[str, ...]:
        """Closed codes that keep the provider disabled (fail closed, AC28-31).

        ``h11_sources`` is non-empty only in an activated H11 build (ADR-0029): then the source
        must be one of them, with a permitted licence, a minimised contract and a P1 file.
        """
        if h11_sources:
            return self._h11_violations(h11_sources)
        found: list[str] = []
        if not SOURCE_CODE.fullmatch(self.source_code):
            found.append("source_code")
        if self.license_status is not LicenseStatus.SYNTHETIC:
            found.append("license")
        if self.contract.source_code != self.source_code:
            found.append("contract")
        if self.mode not in ENABLED_MODES:
            found.append("mode_not_enabled")
        if not self.terms_reference.strip():
            found.append("terms")
        if not self.institution.strip() or not self.dataset.strip():
            found.append("identity")
        if self.license_status is not LicenseStatus.SYNTHETIC and not self.contract.minimized:
            # A real source is only admissible already minimised (D28-04; HER-08 verification §5).
            found.append("not_minimized")
        if self.mode is Mode.FILE and self.origin is not None:
            found.append("origin")
        if self.mode is not Mode.FILE and not SIMULATED_ORIGIN.fullmatch(self.origin or ""):
            # Only the loopback simulators: no external network in R0 (HER-09, condition 6).
            found.append("mode_not_enabled")
        return tuple(found)

    def _h11_violations(self, sources: frozenset[str]) -> tuple[str, ...]:
        checks = (
            ("source_code", self.source_code in sources),
            ("license", self.license_status is LicenseStatus.PERMITTED),
            ("contract", self.contract.source_code == self.source_code),
            ("not_minimized", self.contract.minimized),
            ("mode_not_enabled", self.mode is Mode.FILE),
            ("origin", self.origin is None),
            ("terms", bool(self.terms_reference.strip())),
            ("identity", bool(self.institution.strip() and self.dataset.strip())),
        )
        return tuple(code for code, passed in checks if not passed)


@dataclass(frozen=True)
class FileRequest:
    """P1: a file the operator obtained legitimately. The path is never recorded."""

    path: Path
    published_version: str
    obtained_on: date


@dataclass(frozen=True)
class DistributionRequest:
    """P2: download of the whole distribution declared in the descriptor."""

    published_version: str
    obtained_on: date


@dataclass(frozen=True)
class ServiceBatchRequest:
    """P3: identifiers already in the directory, sent in batches; never search text."""

    identifiers: tuple[str, ...] = field(repr=False)
    published_version: str
    obtained_on: date


AcquireRequest = FileRequest | DistributionRequest | ServiceBatchRequest


@dataclass(frozen=True, repr=False)
class Delivery:
    source_code: str
    content: bytes
    sha256: str
    published_version: str
    obtained_on: date
    origin: str

    def __repr__(self) -> str:
        return f"Delivery(source_code={self.source_code!r}, sha256={self.sha256!r})"


Mapped = CanonicalRecord | Rejection


class Provider(Protocol):
    def describe(self) -> Descriptor: ...

    def acquire(self, request: AcquireRequest) -> Delivery: ...

    def map(self, delivery: Delivery) -> Iterator[Mapped]: ...


class ProviderError(Exception):
    """Provider-side failure with a closed code; never carries a value."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code
