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
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field, replace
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
from themis.hermes.ued.h11 import H11
from themis.hermes.ued.h11 import ID_KIND as H11_ID_KIND
from themis.hermes.ued.h11 import RELEASE_CODE as H11_RELEASE_CODE
from themis.hermes.ued.h11 import SOURCES as H11_SOURCES
from themis.hermes.ued.normalize import legal_form, normalize_name
from themis.hermes.ued.provider import (
    AcquireRequest,
    Delivery,
    Descriptor,
    Provider,
    ProviderError,
)
from themis.hermes.ued.sources import NATURAL_PERSON_CLASSIFIERS

LOGGER = logging.getLogger("themis.hermes.ued")
RELEASE_CODE = re.compile(r"SYN-UED-[0-9]+\.[0-9]+\.[0-9]+")

PRECEDENCE_CODE = re.compile(r"(?:SYN|H11)-PREC-[0-9]+\.[0-9]+")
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
HISTORY_EVENTS = ("absent_from_sources", "renamed", "status_changed")


@dataclass(frozen=True)
class PrecedenceSet:
    """Versioned order of sources per attribute (DU-08). Provisional and synthetic until D-40."""

    version: str
    order: Mapping[str, tuple[str, ...]]

    def __post_init__(self) -> None:
        if (
            not PRECEDENCE_CODE.fullmatch(self.version)
            or set(self.order) != set(ATTRIBUTES)
            or any(
                not sources or len(set(sources)) != len(sources) for sources in self.order.values()
            )
        ):
            raise ValueError("invalid precedence set")

    def covers(self, source_code: str) -> bool:
        return all(source_code in sources for sources in self.order.values())

    def as_json(self) -> dict[str, list[str]]:
        return {attribute: list(self.order[attribute]) for attribute in ATTRIBUTES}

    @classmethod
    def from_json(cls, version: str, rule: Mapping[str, Sequence[str]]) -> PrecedenceSet:
        return cls(version, {attribute: tuple(rule[attribute]) for attribute in rule})


def _uniform(version: str, sources: tuple[str, ...]) -> PrecedenceSet:
    return PrecedenceSet(version, {attribute: sources for attribute in ATTRIBUTES})


# SYN-PREC-0.1: HER-08 (SYN-TAX before SYN-SOC). SYN-PREC-0.2: HER-09 sources. SYN-PREC-0.3:
# provider transition (design §14.2 step 4) to an all-minimised set: SYN-TAX2 replaces SYN-TAX
# and SYN-SOC2 replaces SYN-SOC, because a minimised class authority cannot exclude anyone from
# a source that is not minimised (L-H9-1).
PREC_0_1 = _uniform("SYN-PREC-0.1", ("SYN-TAX", "SYN-SOC"))
PREC_0_2 = _uniform(
    "SYN-PREC-0.2", ("SYN-TAX", "SYN-PUB", "SYN-EPS", "SYN-NFL", "SYN-SOC", "SYN-HEALTH")
)
PREC_0_3 = _uniform(
    "SYN-PREC-0.3", ("SYN-TAX2", "SYN-PUB", "SYN-EPS", "SYN-NFL", "SYN-SOC2", "SYN-HEALTH")
)
PRECEDENCE_SETS = {item.version: item for item in (PREC_0_1, PREC_0_2, PREC_0_3)}
# H11 mode only (ADR-0029): one source; not offered to ordinary builds.
PREC_H11 = _uniform("H11-PREC-0.1", tuple(sorted(H11_SOURCES)))


def release_code_rule(h11: H11 | None) -> re.Pattern[str]:
    return H11_RELEASE_CODE if h11 is not None else RELEASE_CODE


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
    # H11 sources only (025-E); ``None`` keeps ordinary manifests byte for byte unchanged.
    activity_undetermined: int | None = None
    trade_name_undetermined: int | None = None


@dataclass(frozen=True)
class PreviousRelease:
    """Organisations of the preceding catalogue release, read back from its verified files."""

    code: str
    fingerprint: str
    organizations: tuple[dict[str, JSONValue], ...] = field(repr=False)


@dataclass(frozen=True)
class CatalogRelease:
    code: str
    sources: tuple[SourceSummary, ...]
    organizations: tuple[dict[str, JSONValue], ...]
    claims: tuple[dict[str, JSONValue], ...]
    precedence: PrecedenceSet = PREC_0_1
    previous: PreviousRelease | None = None
    # Organisations of the previous release no source states any more (AC28-11).
    carried: tuple[str, ...] = ()
    # Admitted records of each source after the release-wide exclusion, for persistence.
    records: Mapping[str, Mapping[str, CanonicalRecord]] = field(
        default_factory=dict, repr=False, compare=False
    )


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


def _merge_h11(records: list[CanonicalRecord]) -> tuple[CanonicalRecord | None, bool, bool]:
    """H11 only (ADR-0029 D29-11): the SRI file has one row per establishment.

    Rows of one RUC whose essential data agree are consolidated. Two values may legitimately
    differ between establishments: the activity, which is then undetermined (no code and no
    scheme, the existing representation, so V20 is not derived), and the trade name (025-G),
    kept only when every establishment that has one gives the same. The two flags say whether
    each was undetermined, so that it is counted. Any other difference is still a conflicting
    duplicate.
    """
    mixed_activity = len({(r.activity_code, r.activity_scheme) for r in records}) > 1
    trades = {r.trade_name for r in records if r.trade_name is not None}
    trade = next(iter(trades)) if len(trades) == 1 else None
    aligned = [replace(r, trade_name=trade) for r in records]
    if mixed_activity:
        aligned = [replace(r, activity_code=None, activity_scheme=None) for r in aligned]
    merged = _merge(aligned)
    kept = merged is not None
    return merged, kept and mixed_activity, kept and len(trades) > 1


def classification(descriptors: Sequence[Descriptor], precedence: PrecedenceSet) -> str | None:
    """Fail closed unless every organisation of the release is positively classified (L-H9-1).

    Every admitted record carries an explicit organisation class from its own source; there is
    no natural-person class and no default. A minimised source guarantees by its contract that
    it publishes no natural person, and a natural-person row rejects its whole delivery. A source
    that is not minimised gives no such guarantee, so it is admitted only when the class
    authority of the release (the first source of the precedence for ``organization_class``) is
    a declared natural-person classifier, whose rows exclude those identifiers from every
    source. The absence of natural-person rows in a delivery is never taken as proof that the
    other identifiers are organisations. Checked before any source is acquired.

    Returns the code of the declared classifier, or ``None`` when every source is minimised.
    """
    if all(descriptor.contract.minimized for descriptor in descriptors):
        return None
    present = {descriptor.source_code: descriptor for descriptor in descriptors}
    authority = next(
        (code for code in precedence.order["organization_class"] if code in present), None
    )
    contract = present[authority].contract if authority is not None else None
    if (
        contract is None
        or contract.minimized
        or contract.meaning() not in NATURAL_PERSON_CLASSIFIERS
    ):
        raise ImportRejected(None, "no_classifier")
    return authority


def _trusted(
    stated: Mapping[str, Mapping[str, CanonicalRecord] | set[str]],
    descriptors: Mapping[str, Descriptor],
    classifier: str | None,
) -> set[str] | None:
    """Identifiers positively classified by a source that can be trusted with it (V-01).

    ``None`` when every source is minimised. Otherwise, the identifiers of the declared
    classifier and of the minimised sources: a source that is neither only adds claims to them.
    """
    if classifier is None:
        return None
    return {
        identifier
        for code, records in stated.items()
        if code == classifier or descriptors[code].contract.minimized
        for identifier in records
    }


def _check(descriptor: Descriptor, h11: H11 | None = None) -> None:
    problems = descriptor.violations(H11_SOURCES if h11 is not None else frozenset())
    if problems:
        # An invalid source code is never echoed in messages or logs (O-5).
        code = None if "source_code" in problems else descriptor.source_code
        raise ImportRejected(code, f"descriptor_{problems[0]}")


@dataclass(frozen=True, repr=False)
class SourceResult:
    """One source after mapping. Never printed: ``excluded`` holds identifiers to exclude."""

    descriptor: Descriptor
    delivery: Delivery
    rows: int
    rejections: Counter[str]
    admitted: dict[str, CanonicalRecord]
    row_counts: dict[str, int]
    excluded: set[str]
    # H11 only: organisations kept with the activity undetermined (a count, never values).
    activity_undetermined: int = 0
    trade_name_undetermined: int = 0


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


def ingest(entry: SourceInput, h11: H11 | None = None) -> SourceResult:
    """Check, acquire and map one source, or raise :class:`ImportRejected` (all or nothing).

    Used by :func:`build` and, without any precedence, by shadow imports (design §14.2). A
    record whose identifier kind is not the one of the mode refuses the delivery: ordinary
    builds accept only synthetic records, H11 builds only H11 records.
    """
    descriptor = entry.provider.describe()
    # Checked before acquiring: nothing of a disabled source is read (AC28-01, AC28-31).
    _check(descriptor, h11)
    id_kind = H11_ID_KIND if h11 is not None else "synthetic"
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
                    if item.excluded_id is None:
                        # The identifier cannot be read, so its exclusion from the other
                        # sources cannot be guaranteed: the whole delivery is refused (V-02).
                        failure = "unidentified_exclusion"
                        break
                    excluded.add(item.excluded_id)
                rejections[item.reason.value] += 1
            elif isinstance(item, CanonicalRecord):
                if item.id_kind != id_kind:
                    failure = "id_kind"
                    break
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
    undetermined = trade_undetermined = 0
    for identifier, records in groups.items():
        if h11 is not None:
            merged, conflict, trade_conflict = _merge_h11(records)
            undetermined += conflict
            trade_undetermined += trade_conflict
        else:
            merged = _merge(records)
        if merged is None:
            rejections[Reason.CONFLICTING_DUPLICATE.value] += len(records)
        else:
            admitted[identifier] = merged
    return SourceResult(
        descriptor=descriptor,
        delivery=delivery,
        rows=rows,
        rejections=rejections,
        admitted=admitted,
        row_counts={identifier: len(records) for identifier, records in groups.items()},
        excluded=excluded,
        activity_undetermined=undetermined,
        trade_name_undetermined=trade_undetermined,
    )


def _summary(
    source: SourceResult, excluded: set[str], trusted: set[str] | None = None
) -> tuple[SourceSummary, dict[str, CanonicalRecord]]:
    """Applies the release-wide exclusion to one source (O-3) and summarises it.

    Does not modify ``source``, which a shadow comparison may reuse.
    """
    rejections = Counter(source.rejections)
    admitted = dict(source.admitted)
    for identifier in sorted(excluded & set(admitted)):
        del admitted[identifier]
        rejections[Reason.EXCLUDED_IDENTIFIER.value] += source.row_counts[identifier]
    if trusted is not None:
        # Absence from the classifier is not proof of an organisation (V-01).
        for identifier in sorted(set(admitted) - trusted):
            del admitted[identifier]
            rejections[Reason.UNCLASSIFIED_IDENTIFIER.value] += source.row_counts[identifier]
    code = source.descriptor.source_code
    if not admitted:
        raise ImportRejected(code, "no_admitted_rows")
    summary = SourceSummary(
        descriptor=source.descriptor,
        input_sha256=source.delivery.sha256,
        published_version=source.delivery.published_version,
        obtained_on=source.delivery.obtained_on,
        rows_read=source.rows,
        rows_admitted=source.rows - sum(rejections.values()),
        organizations=len(admitted),
        rejections=dict(sorted(rejections.items())),
        # Ordinary builds refuse H11 sources, so the source code identifies the mode.
        activity_undetermined=source.activity_undetermined if code in H11_SOURCES else None,
        trade_name_undetermined=source.trade_name_undetermined if code in H11_SOURCES else None,
    )
    return summary, admitted


def _site(site: Establishment) -> dict[str, JSONValue]:
    return {
        "canton": site.canton,
        "code": site.code,
        "kind": site.kind.value,
        "province": site.province,
        "status": site.status.value,
    }


def claim_value(record: CanonicalRecord, attribute: str) -> JSONValue:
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


def comparable(attribute: str, value: JSONValue) -> JSONValue:
    if attribute in ("legal_name", "trade_name"):
        return normalize_name(value)
    if attribute == "former_names":
        return tuple(normalize_name(name) for name in value)
    if attribute == "establishments":
        return tuple(tuple(sorted(site.items())) for site in value)
    return value


def _organization(
    identifier: str, stated: Mapping[str, CanonicalRecord], precedence: PrecedenceSet
) -> tuple[dict[str, JSONValue], list[dict[str, JSONValue]]]:
    claims: list[dict[str, JSONValue]] = []
    resolved: dict[str, JSONValue] = {}
    conflicts: list[str] = []
    for attribute in ATTRIBUTES:
        values = {
            source: value
            for source, record in stated.items()
            if (value := claim_value(record, attribute)) is not None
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
        if len({repr(comparable(attribute, value)) for value in values.values()}) > 1:
            conflicts.append(attribute)
        chosen = next((source for source in precedence.order[attribute] if source in values), None)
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
        # Every source of a release has the identifier kind of its mode (checked in ingest).
        "id_kind": next(iter(stated.values())).id_kind,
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


def _history(
    organizations: list[dict[str, JSONValue]], previous: PreviousRelease, carried: set[str]
) -> list[dict[str, JSONValue]]:
    """Name changes, status changes and organisations no source states any more (AC28-11).

    Former names accumulate across releases; an organisation that disappears from every source
    is kept as closed, with its establishments closed, and never rewrites the previous release.
    """
    before = {item["id"]: item for item in previous.organizations}
    result: list[dict[str, JSONValue]] = []
    for organization in organizations:
        old = before.get(organization["id"])
        events: list[str] = []
        names: list[str] = list(organization["former_names"])
        if old is not None:
            known = {normalize_name(name) for name in names} | {organization["legal_name_norm"]}
            for name in [*old["former_names"], old["legal_name"]]:
                if normalize_name(name) not in known:
                    names.append(name)
                    known.add(normalize_name(name))
            if old["legal_name_norm"] != organization["legal_name_norm"]:
                events.append("renamed")
            if old["registry_status"] != organization["registry_status"]:
                events.append("status_changed")
        result.append(
            {
                **organization,
                "former_names": names,
                "former_names_norm": [normalize_name(name) for name in names],
                "history": events,
                "last_seen_in": None,
            }
        )
    for identifier in sorted(carried):
        old = before[identifier]
        result.append(
            {
                **old,
                "registry_status": "closed",
                "establishments": [{**site, "status": "closed"} for site in old["establishments"]],
                "sources": [],
                "conflicts": [],
                "history": ["absent_from_sources"],
                "last_seen_in": old.get("last_seen_in") or previous.code,
            }
        )
    result.sort(key=lambda item: item["id"])
    return result


def views(
    stated: Mapping[str, Mapping[str, CanonicalRecord]],
    precedence: PrecedenceSet,
    previous: PreviousRelease | None = None,
    carried: Sequence[str] = (),
) -> tuple[tuple[dict[str, JSONValue], ...], tuple[dict[str, JSONValue], ...]]:
    """Organisation views and claims from the admitted records of each source.

    Pure and deterministic, so a release stored in the database can be rebuilt and compared
    byte for byte with its manifest.
    """
    identifiers = sorted({identifier for records in stated.values() for identifier in records})
    organizations: list[dict[str, JSONValue]] = []
    claims: list[dict[str, JSONValue]] = []
    for identifier in identifiers:
        per_source = {
            code: records[identifier]
            for code, records in sorted(stated.items())
            if identifier in records
        }
        organization, organization_claims = _organization(identifier, per_source, precedence)
        organizations.append(organization)
        claims.extend(organization_claims)
    if previous is not None:
        organizations = _history(organizations, previous, set(carried))
    return tuple(organizations), tuple(claims)


def assemble(
    release_code: str,
    results: Sequence[SourceResult],
    precedence: PrecedenceSet,
    previous: PreviousRelease | None = None,
) -> CatalogRelease:
    """One catalogue release from already ingested sources (all or nothing)."""
    classifier = classification([result.descriptor for result in results], precedence)
    # Identifiers declared natural persons or of unknown class in any row of any source are
    # excluded from every source of this release (O-3). The set is never written.
    excluded: set[str] = set().union(*(result.excluded for result in results))
    # Sources are ordered by code: the order of the inputs never changes the release (O-1).
    ordered = sorted(results, key=lambda result: result.descriptor.source_code)
    descriptors = {result.descriptor.source_code: result.descriptor for result in ordered}
    trusted = _trusted(
        {result.descriptor.source_code: set(result.admitted) - excluded for result in ordered},
        descriptors,
        classifier,
    )
    summaries: list[SourceSummary] = []
    stated: dict[str, dict[str, CanonicalRecord]] = {}
    # Identifiers still stated by some source but without a trusted classification. Kept in
    # memory only, like ``excluded``: they are left out of this release, never carried as closed.
    unclassified: set[str] = set()
    for result in ordered:
        own = result.descriptor.source_code == classifier or result.descriptor.contract.minimized
        summary, admitted = _summary(result, excluded, None if own else trusted)
        summaries.append(summary)
        stated[result.descriptor.source_code] = admitted
        unclassified |= set(result.admitted) - excluded - set(admitted)
    current = {identifier for records in stated.values() for identifier in records}
    carried: tuple[str, ...] = ()
    if previous is not None:
        if previous.code == release_code:
            raise ImportRejected(None, "previous_release")
        # Only an organisation that no source states any more is carried as closed. One that a
        # source still states without a trusted classification is not closed: it is left out of
        # this release, and earlier releases stay as they are (V-17).
        carried = tuple(
            sorted(
                item["id"]
                for item in previous.organizations
                if item["id"] not in current
                and item["id"] not in excluded
                and item["id"] not in unclassified
            )
        )
    organizations, claims = views(stated, precedence, previous, carried)
    return CatalogRelease(
        code=release_code,
        sources=tuple(summaries),
        organizations=organizations,
        claims=claims,
        precedence=precedence,
        previous=previous,
        carried=carried,
        records=stated,
    )


def build(
    release_code: str,
    inputs: Sequence[SourceInput],
    precedence: PrecedenceSet = PREC_0_1,
    previous: PreviousRelease | None = None,
    h11: H11 | None = None,
) -> CatalogRelease:
    """Build one release from every source, or raise :class:`ImportRejected`."""
    try:
        release = _build(release_code, inputs, precedence, previous, h11)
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


def _build(
    release_code: str,
    inputs: Sequence[SourceInput],
    precedence: PrecedenceSet,
    previous: PreviousRelease | None,
    h11: H11 | None = None,
) -> CatalogRelease:
    if not release_code_rule(h11).fullmatch(release_code):
        raise ImportRejected(None, "release_code")
    if not inputs:
        raise ImportRejected(None, "no_sources")
    if h11 is not None and previous is not None:
        raise ImportRejected(None, "previous_release")  # no history in H11 (D-H11-5 out)
    descriptors = [entry.provider.describe() for entry in inputs]
    for descriptor in descriptors:
        _check(descriptor, h11)
    codes = [descriptor.source_code for descriptor in descriptors]
    if len(set(codes)) != len(codes):
        raise ImportRejected(None, "duplicate_source")
    for code in codes:
        if not precedence.covers(code):
            raise ImportRejected(code, "no_precedence")
    classification(descriptors, precedence)
    results = [ingest(entry, h11) for entry in inputs]
    return assemble(release_code, results, precedence, previous)


def check_release(release: CatalogRelease, h11: H11 | None = None) -> None:
    """Applies the release rules again to a release about to be stored (V-03).

    Checks the code, the sources, the precedence coverage, the classification rule, that every
    identifier of a source that is neither minimised nor the classifier is positively
    classified by one that is, that the counts of each source agree with its records, and that
    organisations, claims and carried organisations are exactly those the records give. It
    cannot re-read the deliveries: records and rejection reasons are trusted as the pipeline
    produced them, and the records fingerprint is stored with each source release. The previous
    release is checked against the database by the store (V-16).
    Raises :class:`ImportRejected` with a closed code.
    """
    descriptors = {
        summary.descriptor.source_code: summary.descriptor for summary in release.sources
    }
    if (
        not release_code_rule(h11).fullmatch(release.code)
        or not descriptors
        or len(descriptors) != len(release.sources)
        or set(release.records) != set(descriptors)
    ):
        raise ImportRejected(None, "release_inconsistent")
    for code in sorted(descriptors):
        if not release.precedence.covers(code):
            raise ImportRejected(code, "no_precedence")
    classifier = classification(list(descriptors.values()), release.precedence)
    trusted = _trusted(release.records, descriptors, classifier)
    if trusted is not None:
        for code, records in sorted(release.records.items()):
            if code != classifier and not descriptors[code].contract.minimized:
                if set(records) - trusted:
                    raise ImportRejected(code, "unclassified_identifier")
    for summary in release.sources:
        # The counts of each source must agree with its records (V-03b). The rejection reasons
        # themselves cannot be checked without the delivery.
        code = summary.descriptor.source_code
        if (
            summary.organizations != len(release.records[code])
            or summary.rows_admitted != summary.rows_read - sum(summary.rejections.values())
            or not summary.organizations <= summary.rows_admitted
        ):
            raise ImportRejected(code, "release_inconsistent")
    current = {identifier for records in release.records.values() for identifier in records}
    before = {item["id"] for item in release.previous.organizations} if release.previous else set()
    if (
        not set(release.carried) <= before
        or set(release.carried) & current
        or (release.carried and release.previous is None)
    ):
        raise ImportRejected(None, "release_inconsistent")
    organizations, claims = views(
        release.records, release.precedence, release.previous, release.carried
    )
    if organizations != release.organizations or claims != release.claims:
        raise ImportRejected(None, "release_inconsistent")
