"""Channel A service: serve the form only for an open campaign, count events, admit.

The database decides precedence, counters and storage (ADR-0021 §7, ADR-0022); this module
only resolves the anchored version, maps form events to their counters and applies global
anti-abuse limits that identify nobody (OV-07-12): no IP, user agent, cookie or device data.
"""

from __future__ import annotations

import threading
import time
from collections.abc import Callable, Iterator, Mapping
from contextlib import contextmanager
from typing import Literal, Protocol

from ..domain.instrument import CONSENT_VERSION, INSTRUMENT_VERSION
from ..storage.submissions import SubmissionResult, SubmissionStorage, VersionResolver, submit

CHANNEL_A = "CH-01"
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


class Busy(RuntimeError):
    """Global capacity reached; the client may retry the same submission later."""


class GlobalLimiter:
    """Bounded concurrency plus a global token bucket. Nothing per participant is kept."""

    def __init__(
        self,
        *,
        concurrency: int = 4,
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
    ) -> None:
        self._storage, self._versions, self._campaign = storage, versions, campaign
        self._limiter = limiter or GlobalLimiter()

    def open(self) -> bool:
        """Serve the form only if the version is anchored and the campaign admits (V-04).

        The storage returns ``not_open`` without counting when the campaign is not open, so the
        opening of the information sheet (CNT-01) is the campaign status check. CNT-01 and its
        channel breakdown CNT-01c (channel A of the web form is CH-01) are recorded in a single
        transaction (V-08).
        """
        with self._limiter.slot():
            if self._versions.resolve(INSTRUMENT_VERSION) is None:
                return False
            opened = self._storage.record_opening(self._campaign, INSTRUMENT_VERSION, CHANNEL_A)
            return opened == "recorded"

    def record(self, event: FormEvent) -> bool:
        with self._limiter.slot():
            code = EVENT_COUNTERS[event]
            return (
                self._storage.record_event(self._campaign, INSTRUMENT_VERSION, code) == "recorded"
            )

    def submit(
        self,
        *,
        key: str,
        consent_affirmed: bool,
        consent_version: str,
        instrument_version: str,
        answers: Mapping[str, object],
    ) -> SubmissionResult:
        with self._limiter.slot():
            return submit(
                self._storage,
                versions=self._versions,
                campaign=self._campaign,
                k02=key,
                consent_affirmed=consent_affirmed,
                consent_version=consent_version,
                instrument_version=instrument_version,
                answers=dict(answers),
            )

    @staticmethod
    def served_versions() -> tuple[str, str]:
        return INSTRUMENT_VERSION, CONSENT_VERSION
