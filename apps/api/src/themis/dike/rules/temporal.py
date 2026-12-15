"""R2 temporal filter over a caller's authorized, consistent view."""

from dataclasses import dataclass
from datetime import date, datetime
from hashlib import sha256
from typing import Literal
from uuid import UUID
from zoneinfo import ZoneInfo

from themis.dike.rules.manifests import PolicyManifest, canonical

BUSINESS_ZONE = ZoneInfo("America/Guayaquil")
Revision = tuple[UUID, int]
Period = tuple[date, date]


def business_day(moment: datetime) -> date:
    if moment.utcoffset() is None:
        raise ValueError("An aware operational timestamp is required")
    return moment.astimezone(BUSINESS_ZONE).date()


def validate_cutoff(as_of: date, evaluated_at: datetime) -> None:
    if as_of > business_day(evaluated_at):
        raise ValueError("The cutoff is after the local evaluation date")


@dataclass(frozen=True)
class Origin:
    """An exact origin, with unknown dates preserved as None."""

    observed_on: date | None
    issued_on: date | None
    observation_act: Revision | None = None
    emission_act: Revision | None = None


def revision_origin(current: Origin, previous: Origin, transcription: bool) -> Origin:
    if transcription:
        return Origin(
            previous.observed_on
            if current.observation_act is not None
            and current.observation_act == previous.observation_act
            and current.observed_on in (None, previous.observed_on)
            else None,
            previous.issued_on
            if current.emission_act is not None
            and current.emission_act == previous.emission_act
            and current.issued_on in (None, previous.issued_on)
            else None,
            current.observation_act,
            current.emission_act,
        )
    issued = None
    if current.emission_act is not None:
        issued = (
            previous.issued_on
            if current.emission_act == previous.emission_act
            else current.issued_on
        )
    # B-06: citing the same observation act keeps that act's date; a new act brings its own.
    observed = None
    if current.observation_act is not None:
        observed = (
            previous.observed_on
            if current.observation_act == previous.observation_act
            else current.observed_on
        )
    return Origin(observed, issued, current.observation_act, current.emission_act)


@dataclass(frozen=True)
class Check:
    policy_key: str
    checked_at: datetime
    expires_at: datetime | None
    state: str
    source: Revision
    assertion: Revision


@dataclass(frozen=True)
class RetrospectivePermission:
    """Trusted proof from the future capture adapter; not a client flag."""

    source: Revision
    scope: str
    policy_sha256: bytes
    interval: Period


@dataclass(frozen=True)
class Evidence:
    source: Revision
    assertion: Revision
    scope: str
    kind: Literal["declaration", "simulated_document"]
    origin: Origin
    recorded_at: datetime
    earliest_occurrence: date | None
    latest_occurrence: date | None
    validity: Period | Literal["not_applicable_authorized"] | None = None
    visible: bool = True
    superseded: bool = False
    withdrawn: bool = False
    known_only_after_cutoff: bool = False
    check: Check | None = None


@dataclass(frozen=True)
class Eligibility:
    # None means no result can be released for an invisible resource.
    included: bool
    reasons: tuple[str, ...]
    retrospective_scope: Period | None = None
    check_state: str | None = None


def check_status(
    entry: Evidence, policy: PolicyManifest, as_of: date, evaluated_at: datetime
) -> tuple[str, tuple[str, ...]]:
    check = entry.check
    if check is None:
        return "unchecked", ()
    if (check.policy_key, check.source, check.assertion) != (
        policy.check_key,
        entry.source,
        entry.assertion,
    ):
        return "check_key_mismatch", ()
    day = business_day(check.checked_at)
    if check.checked_at > evaluated_at:
        return "check_not_visible", ()
    reasons = ("late_check",) if day > as_of else ()
    if check.expires_at is not None and check.expires_at <= evaluated_at:
        return "check_expired", reasons
    return check.state, reasons


def eligible(
    entry: Evidence,
    expected_scope: str,
    policy: PolicyManifest,
    as_of: date,
    evaluated_at: datetime,
    permission: RetrospectivePermission | None = None,
) -> Eligibility | None:
    validate_cutoff(as_of, evaluated_at)
    if not entry.visible:
        return None
    if as_of < policy.valid_from or (policy.valid_to is not None and as_of >= policy.valid_to):
        return Eligibility(False, ("policy_outside_cutoff",))
    if entry.scope != expected_scope:
        return Eligibility(False, ("out_of_scope",))
    if entry.scope not in policy.catalog:
        return Eligibility(False, ("catalog_not_authorized",))
    recorded_day = business_day(entry.recorded_at)
    if entry.recorded_at > evaluated_at:
        return Eligibility(False, ("not_visible",))
    if entry.superseded:
        return Eligibility(False, ("superseded",))
    if entry.withdrawn:
        return Eligibility(False, ("withdrawn",))
    low, high = entry.earliest_occurrence, entry.latest_occurrence
    if low is not None and high is not None and low > high:
        return Eligibility(False, ("invalid_input",))
    if low is not None and low > as_of:
        return Eligibility(False, ("occurrence_outside_cutoff",))

    reasons: list[str] = []
    retrospective_scope = None
    observed, issued = entry.origin.observed_on, entry.origin.issued_on
    if entry.known_only_after_cutoff or any(
        day is not None and day > as_of for day in (observed, issued)
    ):
        if (
            policy.parameters.retrospective != "explicit_source"
            or permission is None
            or (permission.scope, permission.source, permission.policy_sha256)
            != (entry.scope, entry.source, sha256(canonical(policy)).digest())
        ):
            return Eligibility(False, ("post_cutoff_not_authorized",))
        first, last = permission.interval
        first, last = max(first, low or first), min(last, high or last, as_of)
        if first > last:
            return Eligibility(False, ("post_cutoff_not_authorized",))
        retrospective_scope = (first, last)
        reasons.append("retrospective_later_source")

    if entry.kind == "simulated_document":
        missing = []
        if issued is None:
            missing.append("unknown_issue")
        if observed is None:
            missing.append("unknown_observation")
        if entry.validity is None:
            missing.append("unknown_validity")
        elif (
            isinstance(entry.validity, tuple)
            and not entry.validity[0] <= as_of <= entry.validity[1]
        ):
            missing.append("validity_outside_cutoff")
        if missing:
            return Eligibility(False, (*reasons, *missing), retrospective_scope)
    elif observed is None:
        if not policy.parameters.allow_unknown_declaration:
            return Eligibility(False, ("unknown_observation_not_allowed",))
        reasons.append("declared_observation_unknown")
    if recorded_day > as_of:
        reasons.append("late_recording")
    if entry.kind == "declaration":
        return Eligibility(True, tuple(reasons), retrospective_scope)
    state, check_reasons = check_status(entry, policy, as_of, evaluated_at)
    return Eligibility(True, (*reasons, *check_reasons), retrospective_scope, state)
