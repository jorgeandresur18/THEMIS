"""Validate synthetic submissions before crossing the database boundary."""

from __future__ import annotations

import hashlib
import re
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Literal, Protocol

from ..domain.catalog import syn_cat_v1
from ..domain.instrument import INSTRUMENT_VERSION, ITEM_BY_VAR, default_registry
from ..domain.rules import Rejection, validate_record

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
_SYNTHETIC_CODE = re.compile(r"SYN-[A-Za-z0-9][A-Za-z0-9._-]{0,126}", re.ASCII)
_CATALOG = syn_cat_v1()
_VERSIONS = default_registry()


@dataclass(frozen=True)
class Submission:
    campaign: str | None
    digest: bytes | None
    consent_affirmed: bool
    consent_version: str | None
    instrument_version: str | None


class SubmissionStorage(Protocol):
    def admit(
        self, submission: Submission, answers: Mapping[str, object] | None
    ) -> SubmissionResult: ...

    def reject_invalid(self, submission: Submission) -> SubmissionResult: ...


def synthetic_code(value: object) -> str | None:
    if isinstance(value, str) and _SYNTHETIC_CODE.fullmatch(value):
        return value
    return None


def submit(
    storage: SubmissionStorage,
    *,
    campaign: object,
    k02: object,
    consent_affirmed: object,
    consent_version: object,
    instrument_version: object,
    answers: object,
) -> SubmissionResult:
    """Pass only validated answers to persistence; the database decides precedence."""
    key = synthetic_code(k02)
    submission = Submission(
        synthetic_code(campaign),
        hashlib.sha256(key.encode("ascii")).digest() if key is not None else None,
        consent_affirmed is True,
        synthetic_code(consent_version),
        synthetic_code(instrument_version),
    )
    if not isinstance(answers, Mapping) or answers.keys() != ITEM_BY_VAR.keys():
        return storage.admit(submission, None)
    if submission.instrument_version != INSTRUMENT_VERSION or key is None:
        return storage.admit(submission, None)

    clean = dict(answers)
    # Validate the values against the ported instrument; SQL evaluates the submitted
    # consent and its campaign binding under the campaign lock.
    version = _VERSIONS[INSTRUMENT_VERSION]
    row = {
        **clean,
        "M01a": INSTRUMENT_VERSION,
        "M01b": next(iter(version.consent_versions)),
        "K01": "SYN-VALIDATION",
        "K02": key,
    }
    try:
        validate_record(row, _CATALOG, _VERSIONS)
    except Rejection:
        return storage.reject_invalid(submission)
    return storage.admit(submission, clean)
