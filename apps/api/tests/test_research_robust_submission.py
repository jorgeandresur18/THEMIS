"""024-F.1 E2-a, ADR-0027 (Proposed) and PP-10 (provisional, synthetic tests only).

Application part of AC27-01 to AC27-12 and of P10-01 to P10-05, P10-07 and P10-08. The
database part (r0005) is checked on PostgreSQL 17 by scripts/research/check_withdrawal.py.
Synthetic data only.
"""

from __future__ import annotations

import asyncio
import hashlib
import json
import re
from datetime import UTC, datetime, timedelta
from typing import Any

import pytest
from fastapi.testclient import TestClient
from test_research_form import (
    FORBIDDEN,
    KEY,
    FakeStorage,
    answers,
    app,  # noqa: F401  (fixture)
    client,  # noqa: F401  (fixture)
    post,
    versions,  # noqa: F401  (fixture)
)

from themis.research.admission.review import Signal, evaluate
from themis.research.admission.service import Busy, FormService, GlobalLimiter
from themis.research.admission.telemetry import DAY_COUNTS, HOUR_COUNTS, Telemetry
from themis.research.domain.instrument import CONSENT_VERSION, INSTRUMENT_VERSION
from themis.research.domain.withdrawal_codes import (
    canonical_code,
    code_digest,
    derived_code,
    new_code,
)
from themis.research.storage.postgres import ResearchStorageError
from themis.research.storage.submissions import submit_with_code

SECRET = b"\x5e" * 32
OTHER = "SYN-K02-" + "b2" * 16


# --- AC27-06: derivation ----------------------------------------------------------------
def test_derived_code_is_stable_canonical_and_keyed() -> None:
    first = derived_code(SECRET, KEY)
    assert derived_code(SECRET, KEY) == first
    assert canonical_code(first) == first
    assert canonical_code(first.upper().replace("-", " ")) == first
    assert derived_code(SECRET, OTHER) != first
    assert derived_code(b"\x5f" + SECRET[1:], KEY) != first
    assert KEY.removeprefix("SYN-K02-") not in first
    for bad in (b"", b"\x00" * 31, b"\x00" * 33):
        with pytest.raises(ValueError):
            derived_code(bad, KEY)
    with pytest.raises(ValueError):
        FormService(FakeStorage(), None, "SYN-CAMP-form", code_key=b"\x00" * 16)  # type: ignore[arg-type]


def test_the_derivation_secret_is_mandatory(versions: Any) -> None:  # noqa: F811
    # 024-F.24 RV-07: no fallback key of the process; without the secret nothing is built.
    with pytest.raises(TypeError):
        FormService(FakeStorage(), versions, "SYN-CAMP-form")  # type: ignore[call-arg]
    for bad in (None, "5e" * 32, bytearray(32)):
        with pytest.raises(ValueError):
            FormService(FakeStorage(), versions, "SYN-CAMP-form", code_key=bad)  # type: ignore[arg-type]


def test_channel_c_and_plain_submit_keep_random_codes(versions: Any) -> None:  # noqa: F811
    storage = FakeStorage()
    kwargs: dict[str, Any] = {
        "versions": versions,
        "campaign": "SYN-CAMP-form",
        "k02": KEY,
        "consent_affirmed": True,
        "consent_version": CONSENT_VERSION,
        "instrument_version": INSTRUMENT_VERSION,
        "answers": answers(),
    }
    first = submit_with_code(storage, **kwargs)[1]
    second = submit_with_code(storage, **kwargs)[1]
    assert first is not None and second is not None and first != second
    derived = submit_with_code(storage, codes=lambda k: derived_code(SECRET, k), **kwargs)[1]
    assert derived == derived_code(SECRET, KEY)


# --- AC27-11 and AC27-12: status --------------------------------------------------------
@pytest.mark.parametrize(
    ("database", "expected"),
    [
        ("stored_coded", ("stored", True)),
        ("stored", ("stored", False)),
        ("not_stored", ("not_stored", False)),
    ],
)
def test_status_maps_the_database_answer(
    versions: Any,  # noqa: F811
    database: Any,
    expected: tuple[str, bool],
) -> None:
    storage = FakeStorage()
    storage.status_result = database
    service = FormService(storage, versions, "SYN-CAMP-form", code_key=SECRET)
    outcome, code = service.status(KEY)
    assert (outcome, code is not None) == expected
    if code is not None:
        assert code == derived_code(SECRET, KEY)
    ((campaign, digest, withdrawal),) = storage.status_calls
    assert campaign == "SYN-CAMP-form"
    assert digest == hashlib.sha256(KEY.encode()).digest()
    assert withdrawal == code_digest(derived_code(SECRET, KEY))
    assert storage.events == [] and storage.calls == []  # counts nothing, admits nothing


def test_status_and_submission_return_the_same_code(versions: Any) -> None:  # noqa: F811
    storage = FakeStorage()
    service = FormService(storage, versions, "SYN-CAMP-form", code_key=SECRET)
    _, admitted = service.submit(
        key=KEY,
        consent_affirmed=True,
        consent_version=CONSENT_VERSION,
        instrument_version=INSTRUMENT_VERSION,
        answers=answers(),
    )
    storage.status_result = "stored_coded"
    assert service.status(KEY) == ("stored", admitted)


def test_status_refuses_an_unknown_database_answer(versions: Any) -> None:  # noqa: F811
    storage = FakeStorage()
    storage.status_result = "invalid"
    with pytest.raises(ResearchStorageError):
        FormService(storage, versions, "SYN-CAMP-form", code_key=SECRET).status(KEY)


def test_status_route_has_the_submission_protections(
    app: Any,  # noqa: F811
    client: TestClient,  # noqa: F811
    versions: Any,  # noqa: F811
) -> None:
    storage = FakeStorage()
    app.state.research_form = FormService(storage, versions, "SYN-CAMP-form", code_key=SECRET)
    assert post(client, "submissions/status", {"submission_key": KEY}).json() == {
        "result": "not_stored",
        "withdrawal_code": None,
    }
    storage.status_result = "stored_coded"
    stored = post(client, "submissions/status", {"submission_key": KEY})
    assert stored.json() == {"result": "stored", "withdrawal_code": derived_code(SECRET, KEY)}
    assert stored.headers["cache-control"] == "no-store"
    before = len(storage.status_calls)
    for bad in ({"submission_key": "SYN-K02-short"}, {"submission_key": KEY, "extra": 1}, {}):
        assert post(client, "submissions/status", bad).status_code == 422
    assert (
        post(
            client, "submissions/status", {"submission_key": KEY}, Origin="https://x.invalid"
        ).status_code
        == 403
    )
    assert (
        client.post(
            "/v1/research/s0/submissions/status", headers={"Origin": "http://127.0.0.1:3000"}
        ).status_code
        == 415
    )
    assert len(storage.status_calls) == before  # refused before the database
    app.state.research_form = FormService(
        storage,
        versions,
        "SYN-CAMP-form",
        GlobalLimiter(concurrency=1, rate=0.0, burst=0),
        code_key=SECRET,
    )
    busy = post(client, "submissions/status", {"submission_key": KEY})
    assert busy.status_code == 429 and busy.headers["retry-after"] == "2"
    assert len(storage.status_calls) == before
    assert storage.events == []


# --- AC27-04 and AC27-05: no lockout ----------------------------------------------------
def test_withdrawals_are_never_locked_out(
    app: Any,  # noqa: F811
    client: TestClient,  # noqa: F811
    versions: Any,  # noqa: F811
) -> None:
    storage = FakeStorage()
    limiter = GlobalLimiter(rate=10_000.0, burst=10_000)
    app.state.research_form = FormService(
        storage, versions, "SYN-CAMP-form", limiter, code_key=SECRET
    )
    for _ in range(150):
        assert post(client, "withdrawals", {"code": new_code()}).json() == {"result": "received"}
    valid = new_code()
    assert post(client, "withdrawals", {"code": valid}).json() == {"result": "received"}
    assert storage.withdrawals[-1] == code_digest(valid)
    schema = app.openapi()["components"]["schemas"]["ResearchWithdrawalResult"]
    assert "throttled" not in json.dumps(schema)


# --- P10-01: capacity ---------------------------------------------------------------------
def test_limiter_defaults_are_the_pp10_proposal() -> None:
    now = [0.0]
    limiter = GlobalLimiter(clock=lambda: now[0])
    held = [limiter.slot() for _ in range(8)]
    for slot in held:
        slot.__enter__()
    with pytest.raises(Busy), limiter.slot():
        pass  # a ninth concurrent operation
    for slot in held:
        slot.__exit__(None, None, None)
    for _ in range(30 - 8):  # the rest of the burst of 30 (the refused ninth took no token)
        with limiter.slot():
            pass
    with pytest.raises(Busy), limiter.slot():
        pass
    now[0] = 0.1  # 10 per second: one more token after 100 ms
    with limiter.slot():
        pass
    with pytest.raises(Busy), limiter.slot():
        pass


def test_an_unexpected_error_leaves_no_line_and_is_counted(
    app: Any,  # noqa: F811
    client: TestClient,  # noqa: F811
    versions: Any,  # noqa: F811
    caplog: pytest.LogCaptureFixture,
) -> None:
    # R-E2-4 (026): no traceback line, no time; one generic problem and one daily count.
    service = FormService(FakeStorage(), versions, "SYN-CAMP-form", code_key=SECRET)

    def boom(_key: str) -> Any:
        raise RuntimeError("SYN-K02-should-never-be-logged")

    service.status = boom  # type: ignore[method-assign, assignment]
    app.state.research_form = service
    caplog.clear()
    response = post(client, "submissions/status", {"submission_key": KEY})
    assert response.status_code == 500
    assert response.headers["content-type"].startswith("application/problem+json")
    assert response.headers["cache-control"] == "no-store"
    assert "SYN-K02" not in response.text
    assert caplog.records == []
    lines = [json.loads(line) for line in app.state.research_telemetry.partial()]
    day = next(e for e in lines if e.get("window") == "day")
    assert day["counts"]["http_5xx_other"] == 1


# --- P10-03, P10-04 and P10-08: windows ---------------------------------------------------
class Clock:
    def __init__(self, start: datetime) -> None:
        self.now = start

    def __call__(self) -> datetime:
        return self.now


def test_windows_count_exactly_and_emit_only_at_boundaries() -> None:
    clock = Clock(datetime(2026, 12, 23, 4, 10, tzinfo=UTC))  # 23:10 in Guayaquil, Dec 22
    telemetry = Telemetry(clock)
    for status in (200, 200, 429, 403, 422, 404, 503, 500):
        telemetry.observe(status)
    telemetry.count("submission_admitted")
    telemetry.count("consent_accepted")
    with pytest.raises(ValueError):
        telemetry.count("ip_address")
    clock.now += timedelta(minutes=49)
    assert telemetry.due() == []  # nothing inside a window, whatever the activity
    clock.now += timedelta(minutes=2)  # 05:01 UTC = 00:01 in Guayaquil, Dec 23
    lines = [json.loads(line) for line in telemetry.due()]
    assert [e["window"] for e in lines] == ["hour", "day"]
    hour, day = lines
    assert hour["start"] == "2026-12-23T04:00Z"
    # 024-F.25 (RV-01): the hour keeps only refusals a normal visit never produces.
    assert hour["counts"] == {**dict.fromkeys(HOUR_COUNTS, 0), "http_403": 1, "http_422": 1}
    assert day["date"] == "2026-12-22"
    assert day["counts"] == {
        **dict.fromkeys(DAY_COUNTS, 0),
        "requests": 8,
        "http_429": 1,
        "http_4xx_other": 1,
        "http_503": 1,
        "http_5xx_other": 1,
        "submission_admitted": 1,
        "consent_accepted": 1,
    }
    # Zero windows are emitted too, one per hour, never more.
    clock.now += timedelta(hours=3)
    quiet = [json.loads(line) for line in telemetry.due()]
    assert [e["start"] for e in quiet] == [
        "2026-12-23T05:00Z",
        "2026-12-23T06:00Z",
        "2026-12-23T07:00Z",
    ]
    assert all(set(e["counts"].values()) == {0} for e in quiet)
    for entry in lines + quiet:
        assert set(entry) <= {"event", "window", "start", "date", "counts", "partial"}
        assert not FORBIDDEN.search(json.dumps(entry))


def test_a_long_gap_is_reported_once() -> None:
    clock = Clock(datetime(2026, 12, 23, 10, tzinfo=UTC))
    telemetry = Telemetry(clock)
    clock.now += timedelta(days=30)
    lines = telemetry.due()
    assert len(lines) < 60
    assert json.loads(lines[0]) == {"event": "research_window_gap"}


def test_run_emits_after_each_boundary_with_a_simulated_clock() -> None:
    clock = Clock(datetime(2026, 12, 23, 10, 59, 30, tzinfo=UTC))
    telemetry = Telemetry(clock)
    emitted: list[str] = []
    waits: list[float] = []

    async def sleep(seconds: float) -> None:
        waits.append(seconds)
        clock.now += timedelta(seconds=seconds)
        if len(waits) == 3:
            raise asyncio.CancelledError

    with pytest.raises(asyncio.CancelledError):
        asyncio.run(telemetry.run(emitted.append, sleep))
    assert waits[0] == pytest.approx(30.5)
    assert [json.loads(e)["start"] for e in emitted] == ["2026-12-23T10:00Z", "2026-12-23T11:00Z"]


def test_partial_windows_are_marked() -> None:
    telemetry = Telemetry(Clock(datetime(2026, 12, 23, 10, 20, tzinfo=UTC)))
    telemetry.count("status_queries")
    entries = [json.loads(line) for line in telemetry.partial()]
    assert [e.get("partial") for e in entries] == [True, True]
    assert entries[1]["counts"]["status_queries"] == 1


def test_no_hourly_count_follows_a_normal_visit() -> None:
    # 024-F.24 RV-01: a whole visit (opening, events, submission, status query, withdrawal)
    # leaves every hourly count at zero, so no hour line can date an admission.
    clock = Clock(datetime(2026, 12, 23, 15, 5, tzinfo=UTC))
    telemetry = Telemetry(clock)
    for _ in range(5):
        telemetry.observe(200)
    for name in ("consent_accepted", "submission_admitted", "status_queries", "status_stored"):
        telemetry.count(name)
    telemetry.count("withdrawal_requests")
    clock.now += timedelta(hours=1)
    (hour_line,) = [json.loads(line) for line in telemetry.due()]
    assert hour_line["window"] == "hour"
    assert set(hour_line["counts"].values()) == {0}
    assert set(HOUR_COUNTS) == {"http_403", "http_413", "http_415", "http_422"}
    for name in ("requests", "http_429", "storage_error", "withdrawal_requests", "status_queries"):
        assert name in DAY_COUNTS


# --- P10-05 and P10-07: thresholds ------------------------------------------------------
def hour(start: str, **counts: int) -> dict[str, object]:
    return {"event": "research_window", "window": "hour", "start": start, "counts": counts}


def day(on: str, **counts: int) -> dict[str, object]:
    return {"event": "research_window", "window": "day", "date": on, "counts": counts}


def levels(signals: list[Signal], threshold: str) -> list[str]:
    return [s.level for s in signals if s.threshold == threshold]


@pytest.mark.parametrize(
    ("counts", "expected"),
    [
        ({"http_429": 300, "requests": 2000}, []),
        ({"http_429": 301, "requests": 2000}, ["review"]),
        ({"http_429": 20, "requests": 100}, []),  # exactly 20 %
        ({"http_429": 21, "requests": 100}, ["review"]),
    ],
)
def test_u1_fires_just_above_its_value(counts: dict[str, int], expected: list[str]) -> None:
    # Daily since 024-F.25 (RV-01); an hour line no longer carries 429 or the request total.
    assert levels(evaluate([], [day("2026-12-23", **counts)]), "U1") == expected
    assert levels(evaluate([hour("2026-12-23T10:00Z", **counts)], []), "U1") == []


def test_u1_pauses_on_the_next_day_and_u7_after_three_consecutive_hours() -> None:
    busy = {"http_429": 301, "requests": 2000}
    days = [day(d, **busy) for d in ("2026-12-22", "2026-12-23")]
    assert levels(evaluate([], days), "U1") == ["review", "pause_proposed"]
    apart = [day(d, **busy) for d in ("2026-12-21", "2026-12-23")]
    assert "pause_proposed" not in levels(evaluate([], apart), "U1")
    windows = [hour(f"2026-12-23T{h:02}:00Z", http_422=51) for h in (10, 11, 12)]
    assert levels(evaluate(windows, []), "U7") == ["review", "review", "pause_proposed"]
    gap = [hour(f"2026-12-23T{h:02}:00Z", http_422=51) for h in (10, 11, 13)]
    assert "pause_proposed" not in levels(evaluate(gap, []), "U7")
    assert levels(evaluate([hour("2026-12-23T10:00Z", http_403=50)], []), "U7") == []


def test_u2_uses_the_database_signal() -> None:
    at = datetime(2026, 12, 23, 15, tzinfo=UTC)
    assert levels(evaluate([], [], [(at, 100)]), "U2") == []
    assert levels(evaluate([], [], [(at, 101)]), "U2") == ["review"]
    many = [(at + timedelta(hours=h), 100) for h in range(5)] + [(at + timedelta(hours=5), 501)]
    assert levels(evaluate([], [], many), "U2") == ["pause_proposed"] * 6  # 1 001 in a day


def one_day(threshold: str, **counts: int) -> list[str]:
    return levels(evaluate([], [day("2026-12-23", **counts)]), threshold)


def test_daily_thresholds_u3_to_u6() -> None:
    # U3: admitted > 60 in a day or > 150 in seven days (review), > 120 in a day (pause).
    assert one_day("U3", submission_admitted=60, consent_accepted=60) == []
    assert one_day("U3", submission_admitted=61, consent_accepted=61) == ["review"]
    assert one_day("U3", submission_admitted=121, consent_accepted=121) == ["pause_proposed"]
    week = [day(f"2026-12-{d}", submission_admitted=22, consent_accepted=22) for d in range(17, 24)]
    assert levels(evaluate([], week), "U3") == ["review"]  # 154 in the seventh day only
    # U4: admitted > 1.2 x accepted + 5; repeated on the next day proposes a pause.
    assert one_day("U4", submission_admitted=17, consent_accepted=10) == []
    assert one_day("U4", submission_admitted=18, consent_accepted=10) == ["review"]
    two = [
        day(d, submission_admitted=18, consent_accepted=10) for d in ("2026-12-22", "2026-12-23")
    ]
    assert levels(evaluate([], two), "U4") == ["review", "pause_proposed"]
    # U5: invalid > 20 % of attempts + 5 (review), > 50 % + 10 (pause).
    fifteen = {"submission_admitted": 15, "consent_accepted": 15}
    assert one_day("U5", submission_invalid=10, **fifteen) == []
    assert one_day("U5", submission_invalid=11, **fifteen) == ["review"]
    ten = {"submission_admitted": 10, "consent_accepted": 10}
    assert one_day("U5", submission_invalid=31, **ten) == ["pause_proposed"]
    # U6: duplicate > 10 % of admitted + 3; review only.
    assert one_day("U6", submission_duplicate=4, **ten) == []
    assert one_day("U6", submission_duplicate=5, **ten) == ["review"]


def test_u8_storage_errors_and_partial_windows_are_ignored() -> None:
    assert levels(evaluate([], [day("2026-12-23", storage_error=1)]), "U8") == ["review"]
    assert levels(evaluate([], [day("2026-12-23", storage_error=5)]), "U8") == ["pause_proposed"]
    partial = {**day("2026-12-23", storage_error=9, http_429=999), "partial": True}
    assert evaluate([], [partial]) == []
    partial_hour = {**hour("2026-12-23T10:00Z", http_422=99), "partial": True}
    assert evaluate([partial_hour], []) == []


def test_signals_are_counts_and_never_actions_on_data() -> None:
    signals = evaluate(
        [hour("2026-12-23T10:00Z", http_403=99)],
        [
            day(
                "2026-12-23",
                http_429=999,
                requests=1000,
                storage_error=7,
                submission_admitted=500,
                submission_invalid=400,
            )
        ],
    )
    assert signals
    for signal in signals:
        assert set(vars(signal)) == {"threshold", "level", "window", "value"}
        assert signal.level in {"review", "pause_proposed"}
        assert isinstance(signal.value, int)
        assert not re.search(r"SYN-|[0-9a-f]{32}", json.dumps(vars(signal)))
