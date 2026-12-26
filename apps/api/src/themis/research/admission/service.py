"""Channel A service: serve the form only for an open campaign, count events, admit.

The database decides precedence, counters and storage (ADR-0021 §7, ADR-0022); this module
only resolves the anchored version, maps form events to their counters and applies global
anti-abuse limits that identify nobody (OV-07-12): no IP, user agent, cookie or device data.
"""

from __future__ import annotations

import hashlib
import re
import threading
import time
from collections.abc import Callable, Iterator, Mapping
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Literal, Protocol

from ..domain.catalog import Catalog
from ..domain.instrument import (
    CONSENT_VERSION,
    INSTRUMENT_VERSION,
    REFERENCE_INSTRUMENTS,
    S1_INSTRUMENTS,
)
from ..domain.inventory import REAL_CHECK_CONSENTS, REAL_CHECK_TWINS
from ..domain.profile import SYNTHETIC, DatasetProfile
from ..domain.withdrawal_codes import CODE_KEY_BYTES, canonical_code, code_digest, derived_code
from ..storage.postgres import ResearchStorageError
from ..storage.submissions import (
    DEFAULT_CATALOGS,
    StatusResult,
    SubmissionResult,
    SubmissionStorage,
    VersionResolver,
    submit_with_code,
)
from .organisations import company_ruc, load_members, organisation_ref

CHANNEL_A = "CH-01"
_H11_CODE = re.compile(r"H11-UED-SEL-[0-9]+\.[0-9]+\.[0-9]+", re.ASCII)
# ADR-0027 D27-02 (Proposed): no global lockout, so ``throttled`` is no longer an outcome.
WithdrawalResult = Literal["received", "malformed"]
StatusOutcome = Literal["stored", "not_stored"]
FormEvent = Literal["consent_accepted", "consent_declined", "ended_by_f1", "ended_by_f2"]
EVENT_COUNTERS: Mapping[FormEvent, str] = {
    "consent_accepted": "CNT-02",
    "consent_declined": "CNT-03",
    "ended_by_f1": "CNT-04",
    "ended_by_f2": "CNT-05",
}


class FormStorage(SubmissionStorage, Protocol):
    def record_event(
        self, campaign: str, instrument: str, code: str, channel: str | None = None
    ) -> str: ...

    def record_opening(self, campaign: str, instrument: str, channel: str) -> str:
        """CNT-01 and CNT-01c atomically: both counted or neither (V-08)."""
        ...

    def request_withdrawal(self, code_digest: bytes) -> str:
        """``received`` for any well-formed code (r0005: never ``throttled``)."""
        ...

    def submission_status(
        self, campaign: str, digest: bytes, withdrawal_digest: bytes
    ) -> StatusResult:
        """r0005: whether the K02 digest was admitted and its code is still registered."""
        ...

    def selector_pin(self, campaign: str) -> tuple[str, str] | None:
        """Code and fingerprint of the one snapshot the campaign registered (AC28-14)."""
        ...


@dataclass(frozen=True)
class SelectorPin:
    code: str
    fingerprint: str


class Busy(RuntimeError):
    """Global capacity reached; the client may retry the same submission later."""


class GlobalLimiter:
    """Bounded concurrency plus a global token bucket. Nothing per participant is kept.

    Defaults are the PP-10 proposal (024-F.1 E1 §3.1), authorized provisionally for synthetic
    tests only: 8 concurrent operations, 10 per second with a burst of 30.
    """

    def __init__(
        self,
        *,
        concurrency: int = 8,
        rate: float = 10.0,
        burst: int = 30,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self._slots = threading.BoundedSemaphore(concurrency)
        self._rate, self._burst, self._clock = rate, float(burst), clock
        self._tokens, self._updated = float(burst), clock()
        self._lock = threading.Lock()

    @contextmanager
    def slot(self) -> Iterator[None]:
        if not self._slots.acquire(blocking=False):
            raise Busy
        try:
            with self._lock:
                now = self._clock()
                self._tokens = min(self._burst, self._tokens + (now - self._updated) * self._rate)
                self._updated = now
                if self._tokens < 1:
                    raise Busy
                self._tokens -= 1
            yield
        finally:
            self._slots.release()


class FormService:
    def __init__(
        self,
        storage: FormStorage,
        versions: VersionResolver,
        campaign: str,
        limiter: GlobalLimiter | None = None,
        *,
        code_key: bytes,
        instrument: str = INSTRUMENT_VERSION,
        catalogs: Mapping[str, Catalog] = DEFAULT_CATALOGS,
        org_key: bytes | None = None,
        catalog_dir: Path | None = None,
        profile: DatasetProfile = SYNTHETIC,
    ) -> None:
        self._storage, self._versions, self._campaign = storage, versions, campaign
        # ADR-0033: codes, withdrawal namespace and served consent follow the dataset profile.
        # A real twin is validated exactly as the synthetic version whose items it reproduces.
        self._profile = profile
        self._base = REAL_CHECK_TWINS.get(instrument, instrument)
        self._consent = REAL_CHECK_CONSENTS.get(instrument, CONSENT_VERSION)
        self._limiter = limiter or GlobalLimiter()
        # ADR-0027 D27-03: the configured secret of the scientific profile (wiring). It is
        # mandatory and never replaced by a key of this process (024-F.24 RV-07): without it
        # the form is not built at all (fail closed).
        if not isinstance(code_key, bytes) or len(code_key) != CODE_KEY_BYTES:
            raise ValueError("Clave de derivación no válida")
        self._code_key = code_key
        self._instrument = instrument
        # Registered while the campaign is a draft and immutable afterwards, so it is kept once
        # found; its absence is never kept.
        self._pin: SelectorPin | None = None
        # 029 (ADR-0031): S1 v0.2 with an H11 pin validates the organisation identifier against
        # the identifiers of that snapshot, loaded once from the read-only custody folder.
        self._catalogs = catalogs
        self._org_key = org_key
        self._catalog_dir = catalog_dir
        self._members: frozenset[str] | None = None
        self._pin_lock = threading.Lock()

    def _code(self, key: str) -> str:
        return derived_code(self._code_key, key, self._profile.withdrawal_namespace)

    def open(self) -> bool:
        """Serve the form only if the version is anchored and the campaign admits (V-04).

        The storage returns ``not_open`` without counting when the campaign is not open, so the
        opening of the information sheet (CNT-01) is the campaign status check. CNT-01 and its
        channel breakdown CNT-01c (channel A of the web form is CH-01) are recorded in a single
        transaction (V-08).
        """
        with self._limiter.slot():
            if self._versions.resolve(self._instrument) is None:
                return False
            if not self._pinned():
                return False
            opened = self._storage.record_opening(self._campaign, self._instrument, CHANNEL_A)
            return opened == "recorded"

    def _pinned(self) -> bool:
        """S1 fails closed without a registered snapshot (AC28-14, AC28-40); S0 needs none.

        029: S1 v0.2 also fails closed while the identifiers of its H11 snapshot cannot be
        loaded with the pinned SHA-256 (the organisation could not be validated).
        """
        if self._base not in S1_INSTRUMENTS or self._pin is not None:
            return True
        with self._pin_lock:
            if self._pin is not None:
                return True
            pin = self._storage.selector_pin(self._campaign)
            if pin is None:
                return False
            found = SelectorPin(*pin)
            if self._needs_members(found):
                members = None
                if self._catalog_dir is not None and _H11_CODE.fullmatch(found.code):
                    members = load_members(
                        self._catalog_dir / f"{found.code}.json", found.fingerprint
                    )
                if members is None:
                    return False
                self._members = members
            self._pin = found
            return True

    def _needs_members(self, pin: SelectorPin) -> bool:
        # 030: S1 v0.3 keeps the organisation reference of S1 v0.2 (ADR-0031).
        return self._base in REFERENCE_INSTRUMENTS and pin.code.startswith("H11-")

    def _organisation(
        self, answers: Mapping[str, object], value: object
    ) -> tuple[str | None, bool]:
        """ADR-0031: the reference and whether the identifier is acceptable.

        Required with the «selected» route (P18 derived) of S1 v0.2 with an H11 pin and refused
        everywhere else, so no other route ever carries an organisation.
        """
        selected = answers.get("P18") == "derived"
        if self._members is None or self._org_key is None:
            return None, value is None
        if not selected:
            return None, value is None
        ruc = company_ruc(value, self._members)
        if ruc is None:
            return None, False
        return organisation_ref(self._org_key, ruc), True

    def record(self, event: FormEvent) -> bool:
        with self._limiter.slot():
            code = EVENT_COUNTERS[event]
            return self._storage.record_event(self._campaign, self._instrument, code) == "recorded"

    def submit(
        self,
        *,
        key: str,
        consent_affirmed: bool,
        consent_version: str,
        instrument_version: str,
        answers: Mapping[str, object],
        organisation: str | None = None,
    ) -> tuple[SubmissionResult, str | None]:
        """The result and the withdrawal code of the stored response: with ``admitted``, and
        with ``duplicate`` while the code derived from the same K02 is still registered
        (ADR-0027 D27-03). Otherwise no code.

        HER-10b (R10B-01): answers are validated only for the version this process serves and,
        in S1, only while the campaign has its snapshot. Otherwise they reach the database
        without answers, which applies the admission matrix as for any version it does not
        admit (``invalid`` or the campaign precedence); nothing is stored.
        """
        with self._limiter.slot():
            served = instrument_version == self._instrument and self._pinned()
            reference, valid = self._organisation(answers, organisation) if served else (None, True)
            return submit_with_code(
                self._storage,
                versions=self._versions,
                campaign=self._campaign,
                k02=key,
                consent_affirmed=consent_affirmed,
                consent_version=consent_version,
                instrument_version=instrument_version,
                answers=dict(answers) if served else None,
                codes=self._code,
                catalogs=self._catalogs,
                organisation_ref=reference,
                organisation_valid=valid,
                profile=self._profile,
            )

    def status(self, key: str) -> tuple[StatusOutcome, str | None]:
        """ADR-0027 D27-04: after a reload during an uncertain outcome, whether the earlier
        submission with this K02 was stored and, if its code is still registered, the code.
        Counts nothing and changes nothing; the K02 was validated by the route."""
        code = self._code(key)
        digest = hashlib.sha256(key.encode("ascii")).digest()
        with self._limiter.slot():
            result = self._storage.submission_status(self._campaign, digest, code_digest(code))
        if result == "stored_coded":
            return "stored", code
        if result == "stored":
            return "stored", None
        if result == "not_stored":
            return "not_stored", None
        raise ResearchStorageError("Resultado científico no reconocido")

    def withdraw(self, code: str) -> WithdrawalResult:
        """MNE-11 (D-19, RB-21). A code with a wrong shape or check group is ``malformed``
        (a typing error, decided locally); any other code gets ``received``, whether or not
        it exists, was already requested or was already applied. Independent of the campaign
        status: a participant may withdraw while the campaign is paused or closed. Since
        r0005 there is no global lockout (ADR-0027 D27-02)."""
        canonical = canonical_code(code, self._profile.withdrawal_namespace)
        if canonical is None:
            return "malformed"
        with self._limiter.slot():
            self._storage.request_withdrawal(code_digest(canonical))
        return "received"

    def served(self) -> tuple[str, str, SelectorPin | None]:
        """Versions served after a successful opening and, in S1, the campaign's snapshot."""
        return self._instrument, self._consent, self._pin
