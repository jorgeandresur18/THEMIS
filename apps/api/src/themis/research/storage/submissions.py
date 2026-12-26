"""Validate synthetic submissions before crossing the database boundary."""

from __future__ import annotations

import hashlib
import re
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from typing import Literal, Protocol

from ..domain.catalog import Catalog, syn_cat_v1
from ..domain.profile import SYNTHETIC, DatasetProfile
from ..domain.rules import Rejection, validate_record
from ..domain.withdrawal_codes import code_digest, new_code
from .versions import AnchoredInstrument

SubmissionResult = Literal[
    "closed_limit",
    "closed_deadline",
    "closed_early",
    "deadline",
    "not_open",
    "paused",
    "limit",
    "duplicate",
    "consent_missing",
    "invalid",
    "admitted",
]
# r0005 (ADR-0027 D27-03): a duplicate whose derived code is still registered. Internal to the
# storage boundary; callers see ``duplicate`` together with the code.
StorageResult = SubmissionResult | Literal["duplicate_coded"]
# r0005 (ADR-0027 D27-04): status of an earlier submission, as the database answers it.
StatusResult = Literal["stored_coded", "stored", "not_stored", "invalid"]
_SYNTHETIC_CODE = re.compile(r"SYN-[A-Za-z0-9][A-Za-z0-9._-]{0,126}", re.ASCII)
_CATALOG = syn_cat_v1()
# Catalogues the validator knows by version; channel A adds the external DPA 2026 one (029).
DEFAULT_CATALOGS: Mapping[str, Catalog] = {_CATALOG.catalog_version: _CATALOG}


@dataclass(frozen=True)
class Submission:
    campaign: str | None
    digest: bytes | None
    consent_affirmed: bool
    consent_version: str | None
    instrument_version: str | None
    # MNE-11: digest of a fresh withdrawal code, stored only together with an admission.
    withdrawal_digest: bytes | None = None
    # 029 (ADR-0031): ``ORG-<hex>`` of the confirmed organisation, outside the answers.
    organisation_ref: str | None = None


class SubmissionStorage(Protocol):
    def admit(
        self, submission: Submission, answers: Mapping[str, object] | None
    ) -> StorageResult: ...

    def reject_invalid(self, submission: Submission) -> StorageResult: ...


class VersionResolver(Protocol):
    def resolve(self, code: str | None) -> AnchoredInstrument | None: ...


def synthetic_code(value: object) -> str | None:
    if isinstance(value, str) and _SYNTHETIC_CODE.fullmatch(value):
        return value
    return None


def submit(
    storage: SubmissionStorage,
    *,
    versions: VersionResolver,
    campaign: object,
    k02: object,
    consent_affirmed: object,
    consent_version: object,
    instrument_version: object,
    answers: object,
) -> SubmissionResult:
    """Pass only validated answers to persistence; the database decides precedence. The
    withdrawal code is random here; channel A derives it from the K02 (``submit_with_code``)."""
    return submit_with_code(
        storage,
        versions=versions,
        campaign=campaign,
        k02=k02,
        consent_affirmed=consent_affirmed,
        consent_version=consent_version,
        instrument_version=instrument_version,
        answers=answers,
    )[0]


def submit_with_code(
    storage: SubmissionStorage,
    *,
    versions: VersionResolver,
    campaign: object,
    k02: object,
    consent_affirmed: object,
    consent_version: object,
    instrument_version: object,
    answers: object,
    codes: Callable[[str], str] | None = None,
    catalogs: Mapping[str, Catalog] = DEFAULT_CATALOGS,
    organisation_ref: str | None = None,
    organisation_valid: bool = True,
    profile: DatasetProfile = SYNTHETIC,
) -> tuple[SubmissionResult, str | None]:
    """As ``submit``; a withdrawal code goes with every attempt (only its digest crosses the
    boundary) and is returned only if the response is stored with it (D-19).

    With ``codes`` (channel A, ADR-0027 D27-03) the code is derived from the K02, so a retry
    that finds the response already stored gets ``duplicate`` with the same code, as long as
    the code is still registered. Without it the code is random and a duplicate gets none.

    029: ``organisation_valid`` is the channel A verdict on the organisation identifier; a
    wrong one rejects the answers as invalid values (CNT-09), like any other invalid answer.

    ADR-0033: campaign, consent and instrument codes must belong to ``profile``; the K02 keeps
    its public form in every profile (a browser nonce of which only the SHA-256 is stored).
    """
    key = synthetic_code(k02)
    code = (
        codes(key)
        if codes is not None and key is not None
        else new_code(profile.withdrawal_namespace)
    )
    submission = Submission(
        profile.code(campaign),
        hashlib.sha256(key.encode("ascii")).digest() if key is not None else None,
        consent_affirmed is True,
        profile.code(consent_version),
        profile.code(instrument_version),
        code_digest(code),
        organisation_ref if organisation_valid else None,
    )
    result = _submit(storage, versions, submission, key, answers, catalogs, organisation_valid)
    if result == "duplicate_coded":
        return "duplicate", code
    return result, code if result == "admitted" else None


def _submit(
    storage: SubmissionStorage,
    versions: VersionResolver,
    submission: Submission,
    key: str | None,
    answers: object,
    catalogs: Mapping[str, Catalog] = DEFAULT_CATALOGS,
    organisation_valid: bool = True,
) -> StorageResult:
    # Only an approved version anchored at startup is validated; anything else reaches the
    # database without answers, which applies the admission matrix (CNT-09 or precedence).
    instrument = versions.resolve(submission.instrument_version)
    catalog = catalogs.get(instrument.entry.catalog_version) if instrument is not None else None
    if instrument is None or key is None or catalog is None:
        return storage.admit(submission, None)
    if not isinstance(answers, Mapping) or answers.keys() != instrument.items.keys():
        return storage.admit(submission, None)

    clean = dict(answers)
    # Validate the values against that version; SQL evaluates the submitted consent and its
    # campaign binding under the campaign lock.
    row = {
        **clean,
        "M01a": instrument.code,
        "M01b": instrument.consent_placeholder,
        "K01": "SYN-VALIDATION",
        "K02": key,
    }
    try:
        validate_record(row, catalog, {instrument.code: instrument.entry}, items=instrument.items)
    except Rejection:
        return storage.reject_invalid(submission)
    if not organisation_valid:
        return storage.reject_invalid(submission)
    return storage.admit(submission, clean)
