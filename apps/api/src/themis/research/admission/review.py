"""Review thresholds U1 to U8 of PP-10 over the aggregated windows (024-F.1 E1 §3.2).

Authorized provisionally for synthetic tests only (024-F.1 E2). A signal asks a person to
look: ``review`` is a documented review by the operator, ``pause_proposed`` proposes a pause
that the operator applies and the approver confirms (CP-12). Nothing here pauses a campaign,
excludes a response or touches the database: an anomaly never excludes data automatically
(RL-09 and the approver decide, with a criterion fixed before the data). Inputs and outputs
are counts per window; no identifier exists to be reported.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta
from typing import Literal

from .telemetry import BUSINESS_ZONE

Level = Literal["review", "pause_proposed"]
_REJECTIONS = ("http_403", "http_413", "http_415", "http_422")
_SUBMISSIONS = (
    "submission_admitted",
    "submission_duplicate",
    "submission_invalid",
    "submission_refused",
)


@dataclass(frozen=True)
class Signal:
    threshold: str  # U1 to U8
    level: Level
    window: str  # hour start (UTC) or business date
    value: int


def _hour(entry: Mapping[str, object]) -> datetime:
    return datetime.strptime(str(entry["start"]), "%Y-%m-%dT%H:00Z").replace(tzinfo=UTC)


def _counts(entry: Mapping[str, object]) -> Mapping[str, int]:
    counts = entry.get("counts", {})
    if not isinstance(counts, Mapping):
        raise ValueError("Ventana sin recuentos")
    return {str(k): int(v) for k, v in counts.items()}


def _consecutive[T: (datetime, date)](
    flags: Sequence[tuple[T, bool]], step: timedelta, run: int
) -> set[T]:
    """Windows ending a run of ``run`` consecutive flagged windows."""
    ends: set[T] = set()
    streak = 0
    previous: T | None = None
    for moment, flagged in flags:
        contiguous = previous is not None and moment - previous == step
        streak = (streak + 1 if contiguous else 1) if flagged else 0
        if flagged and streak >= run:
            ends.add(moment)
        previous = moment
    return ends


def evaluate(
    hours: Sequence[Mapping[str, object]],
    days: Sequence[Mapping[str, object]],
    failures: Sequence[tuple[datetime, int]] = (),
) -> list[Signal]:
    """Signals for complete windows (``partial`` lines are ignored), highest level only."""
    signals: list[Signal] = []
    hourly = sorted(
        (
            (_hour(e), _counts(e))
            for e in hours
            if e.get("window") == "hour" and not e.get("partial")
        ),
        key=lambda item: item[0],
    )
    daily = sorted(
        (
            (date.fromisoformat(str(e["date"])), _counts(e))
            for e in days
            if e.get("window") == "day" and not e.get("partial")
        ),
        key=lambda item: item[0],
    )

    def emit(threshold: str, moment: datetime | date, value: int, pause: bool) -> None:
        window = moment.strftime("%Y-%m-%dT%H:00Z") if isinstance(moment, datetime) else str(moment)
        signals.append(Signal(threshold, "pause_proposed" if pause else "review", window, value))

    # U7: refused envelopes per hour (never produced by a normal visit); pause after three
    # consecutive flagged hours.
    u7 = [(h, sum(c.get(n, 0) for n in _REJECTIONS) > 50) for h, c in hourly]
    u7_pause = _consecutive(u7, timedelta(hours=1), 3)
    for (moment, counts), (_, f7) in zip(hourly, u7, strict=True):
        if f7:
            emit("U7", moment, sum(counts.get(n, 0) for n in _REJECTIONS), moment in u7_pause)

    # U1 (daily since 024-F.25, RV-01): 429 over the day's requests; a pause is proposed when
    # it repeats on the next day, as U4.
    def u1_flag(counts: Mapping[str, int]) -> bool:
        busy, total = counts.get("http_429", 0), counts.get("requests", 0)
        return busy > 300 or (busy > 0 and 5 * busy > total)  # > 300 or > 20 % of the day

    u1 = [(d, u1_flag(c)) for d, c in daily]
    u1_pause = _consecutive(u1, timedelta(days=1), 2)
    for (moment, counts), (_, f1) in zip(daily, u1, strict=True):
        if f1:
            emit("U1", moment, counts.get("http_429", 0), moment in u1_pause)
        errors = counts.get("storage_error", 0)
        if errors >= 1:  # U8, daily since 024-F.25
            emit("U8", moment, errors, errors >= 5)

    # U2: unknown withdrawal codes per hour (database signal); pause above 1 000 in a day.
    per_day: dict[date, int] = {}
    for moment, value in failures:
        day = moment.astimezone(BUSINESS_ZONE).date()
        per_day[day] = per_day.get(day, 0) + value
    for moment, value in sorted(failures):
        day = moment.astimezone(BUSINESS_ZONE).date()
        if value > 100 or per_day[day] > 1000:
            emit("U2", moment.astimezone(UTC), value, per_day[day] > 1000)

    # Daily thresholds.
    u4 = []
    for day, counts in daily:
        admitted = counts.get("submission_admitted", 0)
        week = sum(
            c.get("submission_admitted", 0)
            for d, c in daily
            if timedelta(0) <= day - d < timedelta(days=7)
        )
        if admitted > 60 or week > 150 or admitted > 120:  # U3
            emit("U3", day, admitted, admitted > 120)
        accepted = counts.get("consent_accepted", 0)
        u4.append((day, 5 * admitted > 6 * accepted + 25))  # admitted > 1.2 x accepted + 5
        attempts = sum(counts.get(n, 0) for n in _SUBMISSIONS)
        invalid = counts.get("submission_invalid", 0)
        if 5 * invalid > attempts + 25:  # U5: invalid > 20 % of attempts + 5
            emit("U5", day, invalid, 2 * invalid > attempts + 20)  # pause: > 50 % + 10
        duplicate = counts.get("submission_duplicate", 0)
        if 10 * duplicate > admitted + 30:  # U6: duplicate > 10 % of admitted + 3
            emit("U6", day, duplicate, False)
    u4_pause = _consecutive(u4, timedelta(days=1), 2)
    for (day, counts), (_, flagged) in zip(daily, u4, strict=True):
        if flagged:
            emit("U4", day, counts.get("submission_admitted", 0), day in u4_pause)
    return sorted(signals, key=lambda s: (s.window, s.threshold))
