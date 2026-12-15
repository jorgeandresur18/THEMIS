from dataclasses import replace
from datetime import UTC, date, datetime, timedelta
from hashlib import sha256
from typing import Final
from uuid import uuid4

import pytest

from themis.dike.rules.manifests import PolicyManifest, PolicyParameters, canonical, verified
from themis.dike.rules.temporal import (
    Check,
    Evidence,
    Origin,
    RetrospectivePermission,
    eligible,
    revision_origin,
)

JAN = date(2025, 1, 15)
FEB = date(2025, 2, 1)
CAPTURE = datetime(2025, 2, 8, 12, tzinfo=UTC)
SCOPE: Final = "SYN-REL-A"
SOURCE = (uuid4(), 1)
CLAIM = (uuid4(), 1)
POLICY = PolicyManifest(
    catalog={SCOPE: "a" * 64},
    version="1.0.0",
    valid_from=JAN,
    valid_to=None,
    parameters=PolicyParameters(retrospective="deny_later", allow_unknown_declaration=True),
    procedures=("SYN-MANIFEST",),
    purposes=("affiliation_support",),
)
ENTRY = Evidence(
    SOURCE,
    CLAIM,
    SCOPE,
    "simulated_document",
    Origin(JAN, JAN, SOURCE, SOURCE),
    CAPTURE - timedelta(days=1),
    JAN,
    FEB,
    validity=(JAN, FEB),
)


def test_manifest_canonicalization_and_tampering() -> None:
    catalog = {"SYN-REL-B": "b" * 64, **POLICY.catalog}
    original = POLICY.model_copy(update={"catalog": catalog})
    reordered = POLICY.model_copy(update={"catalog": dict(reversed(list(catalog.items())))})
    payload = canonical(original)
    assert payload == canonical(reordered)
    assert verified(payload, sha256(payload).digest()) == original
    with pytest.raises(ValueError, match="digest"):
        verified(payload.replace(b"deny_later", b"otherwise"), sha256(payload).digest())
    spaced = payload + b" "
    with pytest.raises(ValueError, match="Noncanonical"):
        verified(spaced, sha256(spaced).digest())


def test_late_recording_is_not_a_new_observation() -> None:
    result = eligible(ENTRY, SCOPE, POLICY, JAN, CAPTURE)
    assert result and result.included and result.reasons == ("late_recording",)
    assert result.check_state == "unchecked"
    check = Check(POLICY.check_key, CAPTURE, None, "fit", SOURCE, CLAIM)
    checked = replace(ENTRY, check=check)
    result = eligible(checked, SCOPE, POLICY, JAN, CAPTURE)
    assert (
        result
        and result.check_state == "fit"
        and result.reasons == ("late_recording", "late_check")
    )
    mismatch = replace(checked, check=replace(check, policy_key="SYN-AFFILIATION-2.0.0"))
    result = eligible(mismatch, SCOPE, POLICY, JAN, CAPTURE)
    assert result and result.check_state == "check_key_mismatch"
    expired = replace(
        checked, check=replace(check, checked_at=CAPTURE - timedelta(days=1), expires_at=CAPTURE)
    )
    result = eligible(expired, SCOPE, POLICY, JAN, CAPTURE)
    assert result and result.check_state == "check_expired"


def test_observation_correction_and_exact_retrospective_authority() -> None:
    prior = ENTRY.origin
    corrected = revision_origin(Origin(None, None, SOURCE, SOURCE), prior, transcription=True)
    assert corrected == prior
    new = revision_origin(Origin(FEB, None, (uuid4(), 1), SOURCE), prior, transcription=False)
    assert (new.observed_on, new.issued_on) == (FEB, JAN)
    entry = replace(ENTRY, origin=new)
    result = eligible(entry, SCOPE, POLICY, JAN, CAPTURE)
    assert result and not result.included and result.reasons == ("post_cutoff_not_authorized",)
    explicit = POLICY.model_copy(
        update={
            "parameters": PolicyParameters(
                retrospective="explicit_source", allow_unknown_declaration=True
            )
        }
    )
    authority = RetrospectivePermission(
        SOURCE, SCOPE, sha256(canonical(explicit)).digest(), (JAN, FEB)
    )
    result = eligible(entry, SCOPE, explicit, JAN, CAPTURE, authority)
    assert result and result.included and result.retrospective_scope == (JAN, JAN)
    missing = eligible(replace(entry, validity=None), SCOPE, explicit, JAN, CAPTURE, authority)
    assert missing and not missing.included
    assert missing.reasons == ("retrospective_later_source", "unknown_validity")
    wrong_revision = eligible(
        replace(entry, source=(SOURCE[0], 2)), SCOPE, explicit, JAN, CAPTURE, authority
    )
    assert wrong_revision and wrong_revision.reasons == ("post_cutoff_not_authorized",)


def test_unknown_dates_invisible_inputs_and_civil_cutoff() -> None:
    no_dates = replace(ENTRY, origin=Origin(None, None), validity=None)
    result = eligible(no_dates, SCOPE, POLICY, JAN, CAPTURE)
    assert result and not result.included
    assert result.reasons == ("unknown_issue", "unknown_observation", "unknown_validity")
    declaration = eligible(replace(no_dates, kind="declaration"), SCOPE, POLICY, JAN, CAPTURE)
    assert declaration and declaration.included
    assert declaration.reasons == ("declared_observation_unknown", "late_recording")
    assert eligible(replace(ENTRY, visible=False), SCOPE, POLICY, JAN, CAPTURE) is None
    with pytest.raises(ValueError, match="after"):
        eligible(ENTRY, SCOPE, POLICY, FEB, datetime(2025, 2, 1, 4, tzinfo=UTC))


def test_same_observation_act_keeps_its_date() -> None:
    """B-06: a non-transcription revision citing the same act keeps that act's date."""
    prior = ENTRY.origin
    same = revision_origin(Origin(FEB, None, SOURCE, SOURCE), prior, transcription=False)
    assert (same.observed_on, same.issued_on) == (JAN, JAN)
    unknown = revision_origin(Origin(FEB, None, None, None), prior, transcription=False)
    assert (unknown.observed_on, unknown.issued_on) == (None, None)
