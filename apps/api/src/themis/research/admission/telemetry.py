"""Aggregated security counts of the research routes (ADR-0027 D27-01 and D27-05, Proposed).

No line is written per scientific request: the exact time of a line would be a temporal trace
of each response (R-H6-3). Requests are only counted in memory, in fixed windows, and a
background task emits one line per window at its boundary, also when every count is zero, so
neither the existence nor the time of a line reveals activity. Lines carry the window, a
closed list of count names and their values; never a key, code, digest, answer, address, user
agent or request identifier.

Hourly windows (UTC) only keep the refusals that the form never produces in a normal visit
(403, 413, 415 and 422), for abuse review. Every count that a participant's visit can produce
(the request total, 429 and server errors, withdrawals and status queries) is daily (America/
Guayaquil) together with the outcomes: an hourly total of requests would date each admission to
the hour (024-F.24 RV-01, corrected in 024-F.25). PP-10, CP-06 and CP-17.
"""

from __future__ import annotations

import asyncio
import json
import threading
from collections.abc import Awaitable, Callable
from datetime import UTC, date, datetime, timedelta
from zoneinfo import ZoneInfo

BUSINESS_ZONE = ZoneInfo("America/Guayaquil")
HOUR_COUNTS = (
    "http_403",
    "http_413",
    "http_415",
    "http_422",
)
DAY_COUNTS = (
    "requests",
    "http_429",
    "http_503",
    "http_4xx_other",
    "http_5xx_other",
    "storage_error",
    "withdrawal_requests",
    "status_queries",
    "consent_accepted",
    "submission_admitted",
    "submission_duplicate",
    "submission_invalid",
    "submission_refused",
    "status_stored",
    "status_not_stored",
)
_STATUS = {
    403: "http_403",
    413: "http_413",
    415: "http_415",
    422: "http_422",
    429: "http_429",
    503: "http_503",
}
# A clock jump or a stalled task must not flood the log: beyond this, one gap line.
MAX_MISSED_WINDOWS = 48


def _hour_start(moment: datetime) -> datetime:
    return moment.astimezone(UTC).replace(minute=0, second=0, microsecond=0)


def _business_day(moment: datetime) -> date:
    return moment.astimezone(BUSINESS_ZONE).date()


class Telemetry:
    def __init__(self, clock: Callable[[], datetime] = lambda: datetime.now(UTC)) -> None:
        self._clock = clock
        self._lock = threading.Lock()
        now = clock()
        self._hour, self._day = _hour_start(now), _business_day(now)
        self._hourly = dict.fromkeys(HOUR_COUNTS, 0)
        self._daily = dict.fromkeys(DAY_COUNTS, 0)
        self._pending: list[str] = []

    # --- counting ------------------------------------------------------------------------
    def count(self, name: str) -> None:
        with self._lock:
            self._roll(self._clock())
            if name in self._hourly:
                self._hourly[name] += 1
            elif name in self._daily:
                self._daily[name] += 1
            else:
                raise ValueError("Recuento no declarado")

    def observe(self, status: int) -> None:
        """One scientific response: the daily total and its status class, nothing else."""
        if status in _STATUS:
            name = _STATUS[status]
        elif 400 <= status < 500:
            name = "http_4xx_other"
        elif status >= 500:
            name = "http_5xx_other"
        else:
            name = ""
        with self._lock:
            self._roll(self._clock())
            self._daily["requests"] += 1
            if name:
                (self._hourly if name in self._hourly else self._daily)[name] += 1

    # --- windows -------------------------------------------------------------------------
    def _roll(self, now: datetime) -> None:
        hour = _hour_start(now)
        if (hour - self._hour) > timedelta(hours=MAX_MISSED_WINDOWS):
            self._pending.append(_line({"event": "research_window_gap"}))
            self._hour, self._hourly = hour, dict.fromkeys(HOUR_COUNTS, 0)
        while self._hour < hour:
            self._pending.append(_hour_line(self._hour, self._hourly))
            self._hour += timedelta(hours=1)
            self._hourly = dict.fromkeys(HOUR_COUNTS, 0)
        day = _business_day(now)
        if (day - self._day) > timedelta(days=MAX_MISSED_WINDOWS):
            self._pending.append(_line({"event": "research_window_gap"}))
            self._day, self._daily = day, dict.fromkeys(DAY_COUNTS, 0)
        while self._day < day:
            self._pending.append(_day_line(self._day, self._daily))
            self._day += timedelta(days=1)
            self._daily = dict.fromkeys(DAY_COUNTS, 0)

    def due(self) -> list[str]:
        """The lines of every window closed up to now; called at window boundaries only."""
        with self._lock:
            self._roll(self._clock())
            lines, self._pending = self._pending, []
            return lines

    def partial(self) -> list[str]:
        """At shutdown (an operator event): the open windows, marked as partial."""
        with self._lock:
            self._roll(self._clock())
            lines = [
                *self._pending,
                _hour_line(self._hour, self._hourly, partial=True),
                _day_line(self._day, self._daily, partial=True),
            ]
            self._pending = []
            return lines

    async def run(
        self,
        emit: Callable[[str], None],
        sleep: Callable[[float], Awaitable[None]] = asyncio.sleep,
    ) -> None:
        """Emit the closed windows right after each hour boundary (daily ones fall on one)."""
        while True:
            now = self._clock()
            boundary = _hour_start(now) + timedelta(hours=1)
            await sleep((boundary - now).total_seconds() + 0.5)
            for line in self.due():
                emit(line)


def _hour_line(start: datetime, counts: dict[str, int], *, partial: bool = False) -> str:
    entry: dict[str, object] = {
        "event": "research_window",
        "window": "hour",
        "start": start.strftime("%Y-%m-%dT%H:00Z"),
        "counts": dict(counts),
    }
    if partial:
        entry["partial"] = True
    return _line(entry)


def _day_line(day: date, counts: dict[str, int], *, partial: bool = False) -> str:
    entry: dict[str, object] = {
        "event": "research_window",
        "window": "day",
        "date": day.isoformat(),
        "counts": dict(counts),
    }
    if partial:
        entry["partial"] = True
    return _line(entry)


def _line(entry: dict[str, object]) -> str:
    return json.dumps(entry, sort_keys=True, separators=(",", ":"))
