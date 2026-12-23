"""Common pipeline (ADR-0028 D28-03 to D28-06 and D28-12, accepted for R0/S0; design §5, §13.2).

Identical for every provider mode: descriptor check, acquisition, contract mapping, rejection
counts, within-source duplicates, release-wide exclusion of natural-person and unknown-class
identifiers, cross-source correspondence by exact identifier, attribute claims with conflicts
kept, provisional precedence and provisional V18/V20 groups.

All or nothing (AC28-34): any failure of any source raises :class:`ImportRejected` before
anything is returned, so no partial release can exist. Errors and log lines only carry source
codes and closed reason codes, never values, and never keep the original exception.
"""

from __future__ import annotations

import logging
import re
from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass, replace
from datetime import date
from hashlib import sha256
from typing import Any

from themis.hermes.ued.canonical import (
    EXCLUDING_REASONS,
    CanonicalRecord,
    Establishment,
    Reason,
    Rejection,
)
from themis.hermes.ued.contract import ContractViolation
from themis.hermes.ued.normalize import legal_form, normalize_name
from themis.hermes.ued.provider import (
    AcquireRequest,
    Delivery,
    Descriptor,
    Provider,
    ProviderError,
)

LOGGER = logging.getLogger("themis.hermes.ued")
RELEASE_CODE = re.compile(r"SYN-UED-[0-9]+\.[0-9]+\.[0-9]+")

# Provisional, synthetic and versioned (DU-08). Real precedence waits for D-40.
PRECEDENCE_VERSION = "SYN-PREC-0.1"
ATTRIBUTES = (
    "organization_class",
    "legal_name",
    "trade_name",
    "former_names",
    "activity_code",
    "registry_status",
    "registry_province",
    "establishments",
)
PRECEDENCE: dict[str, tuple[str, ...]] = {name: ("SYN-TAX", "SYN-SOC") for name in ATTRIBUTES}

# Provisional synthetic groups. V18 and V20 belong to the MNEMOSYNE dictionary (OV-06-12);
# HERMES only maps towards them, so changing a provider never changes MNEMOSYNE (design §14).
MAPPING_VERSION = "SYN-MAP-0.1"
V18_GROUPS = {
    "company": "SYN-V18-PRIV",
    "public_entity": "SYN-V18-PUB",
    "eps_organization": "SYN-V18-EPS",
    "nonprofit": "SYN-V18-NFL",
    "other_non_natural": "SYN-V18-OTR",
}
V20_RULE = "SYN-V20-<sección CIIU>"

JSONValue = Any


class ImportRejected(Exception):
    def __init__(self, source_code: str | None, code: str) -> None:
        super().__init__(f"{source_code or 'release'}: {code}")
        self.source_code = source_code
        self.code = code


@dataclass(frozen=True)
class SourceInput:
    provider: Provider
    request: AcquireRequest


@dataclass(frozen=True)
class SourceSummary:
    descriptor: Descriptor
    input_sha256: str
    published_version: str
    obtained_on: date
    rows_read: int
    rows_admitted: int
    organizations: int
    rejections: dict[str, int]


@dataclass(frozen=True)
class CatalogRelease:
    code: str
    sources: tuple[SourceSummary, ...]
    organizations: tuple[dict[str, JSONValue], ...]
    claims: tuple[dict[str, JSONValue], ...]


def _merge(records: list[CanonicalRecord]) -> CanonicalRecord | None:
    """Rows of one identifier within one source: identical organisation data, distinct sites."""
    base = replace(records[0], establishments=())
    sites: dict[str, Establishment] = {}
    for record in records:
        if replace(record, establishments=()) != base:
            return None
        for site in record.establishments:
            if sites.setdefault(site.code, site) != site:
                return None
    return replace(base, establishments=tuple(sites[code] for code in sorted(sites)))


def _check(descriptor: Descriptor) -> None:
    problems = descriptor.violations()
    if problems:
        # An invalid source code is never echoed in messages or logs (O-5).
        code = None if "source_code" in problems else descriptor.source_code
        raise ImportRejected(code, f"descriptor_{problems[0]}")


@dataclass(repr=False)
class _Ingested:
    """One source after mapping. Never printed: ``excluded`` holds identifiers to exclude."""

    descriptor: Descriptor
    delivery: Delivery
    rows: int
    rejections: Counter[str]
    admitted: dict[str, CanonicalRecord]
    row_counts: dict[str, int]
    excluded: set[str]


def _acquire(entry: SourceInput, code: str) -> Delivery:
    # Failures are translated outside the ``except`` block, so the original exception, which
    # may carry values, is neither chained nor kept as ``__context__`` (O-5).
    delivery: Delivery | None = None
    failure = "acquire_failed"
    try:
        delivery = entry.provider.acquire(entry.request)
    except ContractViolation as error:
        failure = error.code
    except ProviderError as error:
        failure = f"provider_{error.code}"
    except Exception:
        failure = "acquire_failed"
    if delivery is None:
        raise ImportRejected(code, failure)
    return delivery


def _ingest(entry: SourceInput) -> _Ingested:
    descriptor = entry.provider.describe()
    # Checked before acquiring: nothing of a disabled source is read (AC28-01, AC28-31).
    _check(descriptor)
    code = descriptor.source_code
    delivery = _acquire(entry, code)
    if delivery.source_code != code or sha256(delivery.content).hexdigest() != delivery.sha256:
        raise ImportRejected(code, "delivery_mismatch")
    minimized = descriptor.contract.minimized
    groups: dict[str, list[CanonicalRecord]] = {}
    rejections: Counter[str] = Counter()
    excluded: set[str] = set()
    rows = 0
    failure: str | None = None
    try:
        for item in entry.provider.map(delivery):
            rows += 1
            if isinstance(item, Rejection):
                if item.reason in EXCLUDING_REASONS:
                    if minimized:
                        # A minimised source must not contain them: the delivery is refused.
                        failure = f"{item.reason.value}_present"
                        break
                    if item.excluded_id is not None:
                        excluded.add(item.excluded_id)
                rejections[item.reason.value] += 1
            elif isinstance(item, CanonicalRecord):
                groups.setdefault(item.id, []).append(item)
            else:
                failure = "unexpected_item"
                break
    except ContractViolation as error:
        failure = error.code
    except Exception:
        failure = "map_failed"
    if failure is not None:
        raise ImportRejected(code, failure)
    admitted: dict[str, CanonicalRecord] = {}
    for identifier, records in groups.items():
        merged = _merge(records)
        if merged is None:
            rejections[Reason.CONFLICTING_DUPLICATE.value] += len(records)
        else:
            admitted[identifier] = merged
    return _Ingested(
        descriptor=descriptor,
        delivery=delivery,
        rows=rows,
        rejections=rejections,
        admitted=admitted,
        row_counts={identifier: len(records) for identifier, records in groups.items()},
        excluded=excluded,
    )


def _summary(source: _Ingested, excluded: set[str]) -> SourceSummary:
    """Applies the release-wide exclusion to one source (O-3) and summarises it."""
    for identifier in sorted(excluded & set(source.admitted)):
        del source.admitted[identifier]
        source.rejections[Reason.EXCLUDED_IDENTIFIER.value] += source.row_counts[identifier]
    code = source.descriptor.source_code
    if not source.admitted:
        raise ImportRejected(code, "no_admitted_rows")
    return SourceSummary(
        descriptor=source.descriptor,
        input_sha256=source.delivery.sha256,
        published_version=source.delivery.published_version,
        obtained_on=source.delivery.obtained_on,
        rows_read=source.rows,
        rows_admitted=source.rows - sum(source.rejections.values()),
        organizations=len(source.admitted),
        rejections=dict(sorted(source.rejections.items())),
    )


def _site(site: Establishment) -> dict[str, JSONValue]:
    return {
        "canton": site.canton,
        "code": site.code,
        "kind": site.kind.value,
        "province": site.province,
        "status": site.status.value,
    }


def _value(record: CanonicalRecord, attribute: str) -> JSONValue:
    """Attribute claim value, or ``None`` when the source does not state it."""
    if attribute == "organization_class":
        return record.organization_class.value
    if attribute == "registry_status":
        return record.registry_status.value
    if attribute == "former_names":
        return list(record.former_names) or None
    if attribute == "establishments":
        return [_site(site) for site in record.establishments] or None
    value: JSONValue = getattr(record, attribute)
    return value


def _comparable(attribute: str, value: JSONValue) -> JSONValue:
    if attribute in ("legal_name", "trade_name"):
        return normalize_name(value)
    if attribute == "former_names":
        return tuple(normalize_name(name) for name in value)
    if attribute == "establishments":
        return tuple(tuple(sorted(site.items())) for site in value)
    return value


def _organization(
    identifier: str, stated: dict[str, CanonicalRecord]
) -> tuple[dict[str, JSONValue], list[dict[str, JSONValue]]]:
    claims: list[dict[str, JSONValue]] = []
    resolved: dict[str, JSONValue] = {}
    conflicts: list[str] = []
    for attribute in ATTRIBUTES:
        values = {
            source: value
            for source, record in stated.items()
            if (value := _value(record, attribute)) is not None
        }
        for source, value in sorted(values.items()):
            claims.append(
                {
                    "attribute": attribute,
                    "organization": identifier,
                    "source": source,
                    "value": value,
                }
            )
        if len({repr(_comparable(attribute, value)) for value in values.values()}) > 1:
            conflicts.append(attribute)
        chosen = next((source for source in PRECEDENCE[attribute] if source in values), None)
        resolved[attribute] = values[chosen] if chosen is not None else None
        if attribute == "activity_code":
            resolved["activity_scheme"] = (
                stated[chosen].activity_scheme if chosen is not None else None
            )
    for source, record in sorted(stated.items()):
        # Each source's own nature vocabulary is kept as a claim, never compared across sources.
        if record.source_nature_code is not None:
            claims.append(
                {
                    "attribute": "source_nature_code",
                    "organization": identifier,
                    "source": source,
                    "value": record.source_nature_code,
                }
            )
    legal_name: str = resolved["legal_name"]
    trade_name: str | None = resolved["trade_name"]
    former: list[str] = resolved["former_names"] or []
    activity: str | None = resolved["activity_code"]
    organization = {
        "id_kind": "synthetic",
        "id": identifier,
        "organization_class": resolved["organization_class"],
        "v18_group": V18_GROUPS[resolved["organization_class"]],
        "legal_name": legal_name,
        "legal_name_norm": normalize_name(legal_name),
        "legal_form": legal_form(normalize_name(legal_name)),
        "trade_name": trade_name,
        "trade_name_norm": normalize_name(trade_name) if trade_name is not None else None,
        "former_names": former,
        "former_names_norm": [normalize_name(name) for name in former],
        "activity_code": activity,
        "activity_scheme": resolved["activity_scheme"],
        "v20_group": f"SYN-V20-{activity[0]}" if activity is not None else None,
        "registry_status": resolved["registry_status"],
        "registry_province": resolved["registry_province"],
        "establishments": resolved["establishments"] or [],
        "sources": sorted(stated),
        "conflicts": sorted(conflicts),
    }
    claims.sort(key=lambda claim: (claim["attribute"], claim["source"]))
    return organization, claims


def build(release_code: str, inputs: Sequence[SourceInput]) -> CatalogRelease:
    """Build one release from every source, or raise :class:`ImportRejected`."""
    try:
        release = _build(release_code, inputs)
    except ImportRejected as error:
        LOGGER.warning(
            "ued_release_rejected source=%s reason=%s", error.source_code or "-", error.code
        )
        raise
    LOGGER.info(
        "ued_release release=%s sources=%d organizations=%d rejected_rows=%d",
        release.code,
        len(release.sources),
        len(release.organizations),
        sum(sum(source.rejections.values()) for source in release.sources),
    )
    return release


def _build(release_code: str, inputs: Sequence[SourceInput]) -> CatalogRelease:
    if not RELEASE_CODE.fullmatch(release_code):
        raise ImportRejected(None, "release_code")
    if not inputs:
        raise ImportRejected(None, "no_sources")
    descriptors = [entry.provider.describe() for entry in inputs]
    for descriptor in descriptors:
        _check(descriptor)
    codes = [descriptor.source_code for descriptor in descriptors]
    if len(set(codes)) != len(codes):
        raise ImportRejected(None, "duplicate_source")
    for code in codes:
        if any(code not in order for order in PRECEDENCE.values()):
            raise ImportRejected(code, "no_precedence")
    ingested = [_ingest(entry) for entry in inputs]
    # Identifiers declared natural persons or of unknown class in any row of any source are
    # excluded from every source of this release (O-3). The set is never written.
    excluded = set().union(*(source.excluded for source in ingested))
    # Sources are ordered by code: the order of the inputs never changes the release (O-1).
    ingested.sort(key=lambda source: source.descriptor.source_code)
    summaries = tuple(_summary(source, excluded) for source in ingested)
    identifiers = sorted({identifier for source in ingested for identifier in source.admitted})
    organizations: list[dict[str, JSONValue]] = []
    claims: list[dict[str, JSONValue]] = []
    for identifier in identifiers:
        stated = {
            source.descriptor.source_code: source.admitted[identifier]
            for source in ingested
            if identifier in source.admitted
        }
        organization, organization_claims = _organization(identifier, stated)
        organizations.append(organization)
        claims.extend(organization_claims)
    return CatalogRelease(
        code=release_code,
        sources=summaries,
        organizations=tuple(organizations),
        claims=tuple(claims),
    )
