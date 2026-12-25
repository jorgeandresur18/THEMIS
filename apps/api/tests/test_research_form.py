"""HER-06 channel A: settings (AC-17, test 9), service, routes, logs (AC-18) and OpenAPI (V-05)."""

from __future__ import annotations

import json
import logging
import re
import secrets
from collections.abc import Iterator, Mapping
from contextlib import nullcontext
from pathlib import Path
from typing import Any
from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.exc import OperationalError
from test_research_versions import full_inventory, resolver

from themis.core.config import Settings
from themis.core.main import create_app
from themis.research.admission.service import Busy, FormService, GlobalLimiter, SelectorPin
from themis.research.admission.settings import FormSettings, credential_violations
from themis.research.domain.instrument import (
    CONSENT_VERSION,
    INSTRUMENT_VERSION,
    ITEM_BY_VAR,
    S1_INSTRUMENT_VERSION,
)
from themis.research.domain.withdrawal_codes import canonical_code, code_digest, new_code
from themis.research.storage.postgres import PostgresSubmissionStorage, ResearchStorageError
from themis.research.storage.submissions import StatusResult, StorageResult, Submission

ORIGIN = "http://127.0.0.1:3000"
KEY = "SYN-K02-" + "a1" * 16
# ADR-0027 D27-03: the derivation secret is mandatory (024-F.24 RV-07); synthetic test value.
CODE_KEY = b"\x07" * 32
ENV = {
    "RESEARCH_FORM_MODE": "synthetic_test",
    "RESEARCH_DB_APP_PASSWORD": "synthetic",
    "RESEARCH_FORM_CAMPAIGN": "SYN-CAMP-form",
    # ADR-0027 D27-03: a disposable synthetic derivation secret (never a real one).
    "RESEARCH_FORM_CODE_SECRET": "5e" * 32,
}


def answers() -> dict[str, object]:
    row: dict[str, object] = dict.fromkeys(ITEM_BY_VAR, "AB")
    row.update(V16="SE", V06b="SE", V06c="SE")
    return row


class FakeStorage:
    def __init__(self, status: str = "recorded", result: StorageResult = "admitted") -> None:
        self.status, self.result = status, result
        self.events: list[tuple[str, str, str, str | None]] = []
        self.calls: list[tuple[str, Submission, Mapping[str, object] | None]] = []
        self.withdrawals: list[bytes] = []
        self.withdrawal_result = "received"
        self.status_result: StatusResult = "not_stored"
        self.status_calls: list[tuple[str, bytes, bytes]] = []
        self.pin: tuple[str, str] | None = None
        self.pin_reads = 0

    def submission_status(
        self, campaign: str, digest: bytes, withdrawal_digest: bytes
    ) -> StatusResult:
        self.status_calls.append((campaign, digest, withdrawal_digest))
        return self.status_result

    def selector_pin(self, campaign: str) -> tuple[str, str] | None:
        self.pin_reads += 1
        return self.pin

    def record_event(
        self, campaign: str, instrument: str, code: str, channel: str | None = None
    ) -> str:
        self.events.append((campaign, instrument, code, channel))
        return self.status

    def record_opening(self, campaign: str, instrument: str, channel: str) -> str:
        # Atomic in the real adapter: both rows or none.
        if self.status == "recorded":
            self.events.append((campaign, instrument, "CNT-01", None))
            self.events.append((campaign, instrument, "CNT-01c", channel))
        return self.status

    def admit(self, submission: Submission, answers: Mapping[str, object] | None) -> StorageResult:
        self.calls.append(("admit", submission, answers))
        return self.result if answers is not None else "invalid"

    def reject_invalid(self, submission: Submission) -> StorageResult:
        self.calls.append(("reject_invalid", submission, None))
        return "invalid"

    def request_withdrawal(self, code_digest: bytes) -> str:
        self.withdrawals.append(code_digest)
        return self.withdrawal_result


@pytest.fixture
def versions() -> Any:
    pinned, artifacts = full_inventory()
    rows = {a.code: a for a in artifacts if a.kind == "instrument" and not a.retired}
    return resolver(rows, pinned)


# --- AC-17 and negative test 9 ---------------------------------------------------------
def test_only_the_app_credential_is_accepted() -> None:
    assert credential_violations(ENV) == []
    hostile = {**ENV, "RESEARCH_DB_MIGRATOR_PASSWORD": "x", "RESEARCH_RESTORE_ADMIN_PASSWORD": "y"}
    assert credential_violations(hostile) == [
        "RESEARCH_DB_MIGRATOR_PASSWORD",
        "RESEARCH_RESTORE_ADMIN_PASSWORD",
    ]
    with pytest.raises(ValueError):
        FormSettings.load(hostile)
    for role in ("ADMIN", "OPERATOR", "APPROVER", "ANALYST", "BACKUP", "IMPORTER"):
        with pytest.raises(ValueError):
            FormSettings.load({**ENV, f"RESEARCH_DB_{role}_PASSWORD": "x"})
    # ADR-0027 D27-03: only the code secret is added; any other secret still disables the form.
    for other in ("RESEARCH_FORM_OTHER_SECRET", "RESEARCH_JOURNAL_KEY", "RESEARCH_API_TOKEN"):
        assert credential_violations({**ENV, other: "x"}) == [other]


def test_settings_are_off_unless_synthetic_and_complete() -> None:
    assert FormSettings.load({}) is None
    assert FormSettings.load({**ENV, "RESEARCH_FORM_MODE": "real"}) is None
    settings = FormSettings.load(ENV)
    assert settings is not None and settings.campaign == "SYN-CAMP-form"
    assert settings.code_key == bytes.fromhex("5e" * 32)
    assert "5e5e" not in repr(settings) and "synthetic" not in repr(settings)
    assert settings.instrument == INSTRUMENT_VERSION
    s1 = FormSettings.load({**ENV, "RESEARCH_FORM_INSTRUMENT": S1_INSTRUMENT_VERSION})
    assert s1 is not None and s1.instrument == S1_INSTRUMENT_VERSION  # HER-10b
    assert s1.code_key == settings.code_key  # the same derivation secret in S1 (D-R4)
    for broken in (
        {"RESEARCH_DB_APP_PASSWORD": ""},
        {"RESEARCH_FORM_CAMPAIGN": "CAMP-1"},
        {"RESEARCH_FORM_CODE_SECRET": ""},
        {"RESEARCH_FORM_CODE_SECRET": "5e" * 31},
        {"RESEARCH_FORM_CODE_SECRET": "5E" * 32},
        {"RESEARCH_FORM_INSTRUMENT": "SYN-INSTR-S0-v0.1"},
    ):
        with pytest.raises(ValueError):
            FormSettings.load({**ENV, **broken})
    missing = {k: v for k, v in ENV.items() if k != "RESEARCH_FORM_CODE_SECRET"}
    with pytest.raises(ValueError):
        FormSettings.load(missing)


# --- Service --------------------------------------------------------------------------
def test_opening_counts_cnt01_only_when_the_campaign_admits(versions: Any) -> None:
    storage = FakeStorage()
    assert FormService(storage, versions, "SYN-CAMP-form", code_key=CODE_KEY).open() is True
    assert storage.events == [
        ("SYN-CAMP-form", INSTRUMENT_VERSION, "CNT-01", None),
        ("SYN-CAMP-form", INSTRUMENT_VERSION, "CNT-01c", "CH-01"),
    ]
    closed = FakeStorage(status="not_open")
    assert FormService(closed, versions, "SYN-CAMP-form", code_key=CODE_KEY).open() is False
    assert closed.events == []
    assert storage.pin_reads == closed.pin_reads == 0  # S0 never asks for a snapshot


def test_s1_opens_only_with_its_registered_snapshot(versions: Any) -> None:
    """HER-10b (AC28-14): S1 fails closed, without counting, until the campaign has a pin."""
    storage = FakeStorage()
    service = FormService(
        storage, versions, "SYN-CAMP-form", code_key=CODE_KEY, instrument=S1_INSTRUMENT_VERSION
    )
    assert service.open() is False and storage.events == []
    storage.pin = ("SYN-UED-SEL-1.0.0", "ab" * 32)
    assert service.open() is True and service.open() is True
    assert storage.pin_reads == 2  # kept once found, never while absent
    assert service.served() == (
        S1_INSTRUMENT_VERSION,
        CONSENT_VERSION,
        SelectorPin("SYN-UED-SEL-1.0.0", "ab" * 32),
    )
    assert service.record("consent_accepted") is True
    assert {event[1] for event in storage.events} == {S1_INSTRUMENT_VERSION}


class _Connection:
    """Records the statements of one transaction and returns scripted results."""

    def __init__(self, results: list[str | Exception]) -> None:
        self.results = results
        self.calls: list[dict[str, Any]] = []

    def execute(self, _statement: Any, parameters: dict[str, Any]) -> Any:
        self.calls.append(parameters)
        result = self.results.pop(0)
        if isinstance(result, Exception):
            raise result
        scalar = MagicMock()
        scalar.scalar_one.return_value = result
        return scalar


class _Engine:
    def __init__(self, results: list[str | Exception]) -> None:
        self.connection = _Connection(results)
        self.transactions: list[str] = []

    def begin(self) -> Any:
        engine = self

        class _Tx:
            def __enter__(self) -> _Connection:
                engine.transactions.append("begin")
                return engine.connection

            def __exit__(self, kind: Any, *_: Any) -> None:
                engine.transactions.append("rollback" if kind else "commit")

        return _Tx()


@pytest.mark.parametrize(
    ("results", "expected", "outcome", "codes"),
    [
        (["recorded", "recorded"], "recorded", "commit", ["CNT-01", "CNT-01c"]),
        (["not_open"], "not_open", "commit", ["CNT-01"]),
        (["recorded", "invalid"], ResearchStorageError, "rollback", ["CNT-01", "CNT-01c"]),
        (
            ["recorded", OperationalError("x", {}, Exception())],
            ResearchStorageError,
            "rollback",
            ["CNT-01", "CNT-01c"],
        ),
    ],
)
def test_opening_counters_share_one_transaction(
    results: list[str | Exception], expected: Any, outcome: str, codes: list[str]
) -> None:
    # V-08 (024-E.3): CNT-01 and CNT-01c in a single transaction; a failed breakdown rolls
    # back CNT-01 too, so the two counters can never diverge.
    engine = _Engine(results)
    storage = PostgresSubmissionStorage(engine)  # type: ignore[arg-type]
    if isinstance(expected, type):
        with pytest.raises(expected):
            storage.record_opening("SYN-CAMP-form", INSTRUMENT_VERSION, "CH-01")
    else:
        assert storage.record_opening("SYN-CAMP-form", INSTRUMENT_VERSION, "CH-01") == expected
    assert engine.transactions == ["begin", outcome]
    assert [c["code"] for c in engine.connection.calls] == codes


def test_unanchored_version_is_never_served() -> None:
    storage = FakeStorage()
    nothing = MagicMock()
    nothing.resolve.return_value = None
    assert FormService(storage, nothing, "SYN-CAMP-form", code_key=CODE_KEY).open() is False
    assert storage.events == []


@pytest.mark.parametrize(
    ("event", "code"),
    [
        ("consent_accepted", "CNT-02"),
        ("consent_declined", "CNT-03"),
        ("ended_by_f1", "CNT-04"),
        ("ended_by_f2", "CNT-05"),
    ],
)
def test_events_map_to_their_counters(versions: Any, event: Any, code: str) -> None:
    storage = FakeStorage()
    assert FormService(storage, versions, "SYN-CAMP-form", code_key=CODE_KEY).record(event) is True
    assert storage.events[-1][2] == code


def test_submission_validates_and_sends_only_the_key_digest(versions: Any) -> None:
    storage = FakeStorage()
    service = FormService(storage, versions, "SYN-CAMP-form", code_key=CODE_KEY)
    result = service.submit(
        key=KEY,
        consent_affirmed=True,
        consent_version=CONSENT_VERSION,
        instrument_version=INSTRUMENT_VERSION,
        answers=answers(),
    )
    outcome, code = result
    assert outcome == "admitted"
    route, envelope, sent = storage.calls[0]
    assert (route, envelope.campaign, sent) == ("admit", "SYN-CAMP-form", answers())
    assert envelope.digest is not None and KEY.encode() not in envelope.digest
    # MNE-11: the code is returned once; only its digest went to the storage.
    assert code is not None and canonical_code(code) == code
    assert envelope.withdrawal_digest == code_digest(code)


def _submit(service: FormService) -> tuple[str, str | None]:
    return service.submit(
        key=KEY,
        consent_affirmed=True,
        consent_version=CONSENT_VERSION,
        instrument_version=INSTRUMENT_VERSION,
        answers=answers(),
    )


def test_duplicate_returns_the_same_code_only_while_registered(versions: Any) -> None:
    # AC27-07 (application part): the database says whether the derived code is registered.
    storage = FakeStorage()
    service = FormService(storage, versions, "SYN-CAMP-form", code_key=b"\x01" * 32)
    outcome, first = _submit(service)
    assert outcome == "admitted" and first is not None
    storage.result = "duplicate_coded"
    assert _submit(service) == ("duplicate", first)
    storage.result = "duplicate"  # withdrawn and applied: the digest is gone
    assert _submit(service) == ("duplicate", None)
    digests = {call[1].withdrawal_digest for call in storage.calls}
    assert digests == {code_digest(first)}  # every attempt sends the digest of the same code


def test_withdrawal_requests_are_uniform_and_typos_stay_local(versions: Any) -> None:
    storage = FakeStorage()
    service = FormService(storage, versions, "SYN-CAMP-form", code_key=CODE_KEY)
    code = new_code()
    assert service.withdraw(code) == "received"
    assert service.withdraw(code.upper().replace("-", " ")) == "received"
    assert storage.withdrawals == [code_digest(code), code_digest(code)]
    typo = code[:-1] + ("0" if code[-1] != "0" else "1")
    for bad in (typo, "SYN-RET-", "x" * 200, code + "00"):
        assert service.withdraw(bad) == "malformed"
    assert len(storage.withdrawals) == 2  # malformed codes never reach the database
    # AC27-05: no lockout outcome exists any more, whatever the storage says.
    storage.withdrawal_result = "throttled"
    assert service.withdraw(code) == "received"


def test_limiter_is_global_and_bounded() -> None:
    now = [0.0]
    limiter = GlobalLimiter(concurrency=1, rate=1.0, burst=2, clock=lambda: now[0])
    with limiter.slot(), pytest.raises(Busy), limiter.slot():
        pass  # concurrency bound
    with limiter.slot():
        pass
    with pytest.raises(Busy), limiter.slot():
        pass  # bucket empty
    now[0] = 1.0
    with limiter.slot():
        pass  # refilled


# --- Routes ---------------------------------------------------------------------------
@pytest.fixture
def app(monkeypatch: pytest.MonkeyPatch) -> Any:
    monkeypatch.setattr("themis.core.lifecycle_gate.verify", MagicMock())
    monkeypatch.setattr("themis.dike.lifecycle.journal.Store.lock", lambda *a, **kw: nullcontext())
    monkeypatch.setattr("themis.dike.lifecycle.journal.Store.read", MagicMock())
    for name in list(ENV) + ["RESEARCH_ANCHORS"]:
        monkeypatch.delenv(name, raising=False)
    settings = Settings.load(
        "themis_app",
        {
            "THEMIS_MODE": "dev",
            "DB_HOST": "db",
            "DB_PASSWORD": "synthetic",
            "THEMIS_WEB_PORT": "3000",
        },
    )
    return create_app(settings)


@pytest.fixture
def client(app: Any) -> Iterator[TestClient]:
    with TestClient(app, base_url="http://localhost") as instance:
        yield instance


def post(client: TestClient, path: str, body: object, **headers: str) -> Any:
    return client.post(
        f"/v1/research/s0/{path}",
        content=json.dumps(body),
        headers={"Origin": ORIGIN, "Content-Type": "application/json", **headers},
    )


def body(**changes: object) -> dict[str, object]:
    return {
        "submission_key": KEY,
        "consent_affirmed": True,
        "consent_version": CONSENT_VERSION,
        "instrument_version": INSTRUMENT_VERSION,
        "answers": answers(),
        **changes,
    }


def test_unconfigured_form_is_unavailable(client: TestClient) -> None:
    response = post(client, "opening", {})
    assert response.status_code == 503
    assert response.headers["content-type"] == "application/problem+json"
    assert response.headers["cache-control"] == "no-store"


def test_s1_opening_and_submission_carry_only_the_four_codes(
    app: Any, client: TestClient, versions: Any
) -> None:
    """HER-10b: the opening names the pinned snapshot; a response holds V18, P18, V20 and PAR
    in a coherent combination and nothing else (AC28-14, AC28-23, AC28-24)."""
    storage = FakeStorage()
    storage.pin = ("SYN-UED-SEL-1.0.0", "cd" * 32)
    app.state.research_form = FormService(
        storage, versions, "SYN-CAMP-form", code_key=CODE_KEY, instrument=S1_INSTRUMENT_VERSION
    )
    assert post(client, "opening", {}).json() == {
        "status": "open",
        "instrument_version": S1_INSTRUMENT_VERSION,
        "consent_version": CONSENT_VERSION,
        "selector": {"code": "SYN-UED-SEL-1.0.0", "fingerprint": "cd" * 32},
    }
    derived = {"V18": "SYN-V18-PUB", "P18": "derived", "V20": "act_g10", "PAR": "derived"}

    def send(**employer: str) -> Any:
        body = {
            "submission_key": "SYN-K02-" + secrets.token_hex(16),
            "consent_affirmed": True,
            "consent_version": CONSENT_VERSION,
            "instrument_version": S1_INSTRUMENT_VERSION,
            "answers": {**answers(), **employer},
        }
        return post(client, "submissions", body).json()["result"]

    assert send(**derived) == "admitted"
    assert storage.calls[-1][2] == {**answers(), **derived}
    assert send(**{**derived, "V18": "SYN-V18-PNAT"}) == "invalid"
    assert send(**{**derived, "EMPLOYER": "SYN0000000102"}) == "invalid"
    assert send(V18="SYN0000000102", P18="declared", V20="NS", PAR="unknown") == "invalid"
    assert [call[0] for call in storage.calls[-3:]] == ["reject_invalid", "admit", "reject_invalid"]
    assert storage.calls[-2][2] is None  # an unknown column never reaches the corpus


def test_submissions_validate_only_the_served_version_with_its_snapshot(versions: Any) -> None:
    """R10B-01 (024-F.16): an S1 campaign without its snapshot, or a version this process does
    not serve, reaches the database without answers: nothing is stored (AC28-14, D28-08)."""
    s1 = {**answers(), "V18": "SYN-V18-PUB", "P18": "derived", "V20": "act_g10", "PAR": "derived"}

    def send(service: FormService, version: str, row: dict[str, object]) -> Any:
        return service.submit(
            key="SYN-K02-" + secrets.token_hex(16),
            consent_affirmed=True,
            consent_version=CONSENT_VERSION,
            instrument_version=version,
            answers=row,
        )[0]

    storage = FakeStorage()
    unpinned = FormService(
        storage, versions, "SYN-CAMP-form", code_key=CODE_KEY, instrument=S1_INSTRUMENT_VERSION
    )
    assert send(unpinned, S1_INSTRUMENT_VERSION, s1) == "invalid"
    assert storage.calls[-1][0] == "admit" and storage.calls[-1][2] is None
    storage.pin = ("SYN-UED-SEL-1.0.0", "ab" * 32)
    assert send(unpinned, S1_INSTRUMENT_VERSION, s1) == "admitted"
    assert storage.calls[-1][2] == s1
    # Each process validates only the version it serves, in both directions.
    assert send(unpinned, INSTRUMENT_VERSION, answers()) == "invalid"
    assert storage.calls[-1][2] is None
    s0 = FormService(storage, versions, "SYN-CAMP-form", code_key=CODE_KEY)
    assert send(s0, S1_INSTRUMENT_VERSION, s1) == "invalid"
    assert storage.calls[-1][2] is None
    assert send(s0, INSTRUMENT_VERSION, answers()) == "admitted"


def test_routes_refuse_foreign_origin_media_and_size(
    app: Any, client: TestClient, versions: Any
) -> None:
    app.state.research_form = FormService(
        FakeStorage(), versions, "SYN-CAMP-form", code_key=CODE_KEY
    )
    assert post(client, "opening", {}, Origin="https://example.invalid").status_code == 403
    assert client.post("/v1/research/s0/opening", headers={"Origin": ORIGIN}).status_code == 415
    big = post(client, "events", {"event": "consent_accepted"}, **{"Content-Length": "99999"})
    assert big.status_code in {400, 413}
    assert client.get("/v1/research/s0/opening").status_code == 405


def test_opening_events_and_submission(app: Any, client: TestClient, versions: Any) -> None:
    storage = FakeStorage()
    app.state.research_form = FormService(storage, versions, "SYN-CAMP-form", code_key=CODE_KEY)
    assert post(client, "opening", {}).json() == {
        "status": "open",
        "instrument_version": INSTRUMENT_VERSION,
        "consent_version": CONSENT_VERSION,
        "selector": None,
    }
    assert post(client, "events", {"event": "consent_accepted"}).json() == {"recorded": True}
    assert post(client, "events", {"event": "other"}).status_code == 422
    admitted = post(client, "submissions", body()).json()
    assert admitted["result"] == "admitted"
    assert canonical_code(admitted["withdrawal_code"]) == admitted["withdrawal_code"]
    storage.result = "duplicate_coded"
    assert post(client, "submissions", body()).json() == {
        "result": "duplicate",
        "withdrawal_code": admitted["withdrawal_code"],
    }
    storage.result = "duplicate"
    assert post(client, "submissions", body()).json() == {
        "result": "duplicate",
        "withdrawal_code": None,
    }
    assert post(client, "withdrawals", {"code": admitted["withdrawal_code"]}).json() == {
        "result": "received"
    }
    assert post(client, "withdrawals", {"code": "SYN-RET-0000"}).json() == {"result": "malformed"}
    assert post(client, "withdrawals", {"code": "x", "extra": 1}).status_code == 422
    storage.status = "not_open"
    assert post(client, "opening", {}).json() == {
        "status": "unavailable",
        "instrument_version": None,
        "consent_version": None,
        "selector": None,
    }


@pytest.mark.parametrize(
    "changes",
    [
        {"submission_key": "SYN-K02-short"},
        {"submission_key": "x" * 41},
        {"consent_affirmed": "true"},
        {"answers": {"V01": "x" * 65}},
        {"answers": {f"V{i:02}": "AB" for i in range(41)}},
        {"extra": 1},
    ],
)
def test_envelope_is_validated_before_storage(
    app: Any, client: TestClient, versions: Any, changes: dict[str, object]
) -> None:
    storage = FakeStorage()
    app.state.research_form = FormService(storage, versions, "SYN-CAMP-form", code_key=CODE_KEY)
    response = post(client, "submissions", body(**changes))
    assert response.status_code == 422
    assert storage.calls == []


def test_storage_failure_and_busy_are_uncertain_and_sanitized(
    app: Any, client: TestClient, versions: Any
) -> None:
    failing = FakeStorage()
    failing.admit = MagicMock(side_effect=ResearchStorageError("secret-marker"))  # type: ignore[method-assign]
    app.state.research_form = FormService(failing, versions, "SYN-CAMP-form", code_key=CODE_KEY)
    response = post(client, "submissions", body())
    assert response.status_code == 503 and "secret-marker" not in response.text
    busy = GlobalLimiter(concurrency=1, rate=0.0, burst=0)
    app.state.research_form = FormService(
        FakeStorage(), versions, "SYN-CAMP-form", busy, code_key=CODE_KEY
    )
    response = post(client, "submissions", body())
    assert response.status_code == 429 and response.headers["retry-after"] == "2"


FORBIDDEN = re.compile(r"SYN-[A-Za-z0-9]|[0-9a-fA-F]{32}|\\x[0-9a-fA-F]{4}|\b(ruc|cedula|nombre)\b")


@pytest.mark.parametrize("instrument", [INSTRUMENT_VERSION, S1_INSTRUMENT_VERSION])
def test_application_logs_carry_no_keys_codes_or_values(
    app: Any,
    client: TestClient,
    versions: Any,
    caplog: pytest.LogCaptureFixture,
    instrument: str,
) -> None:
    """AC-18 (application part) and AC27-01: nothing from the body reaches the application log,
    and since ADR-0027 D27-01 no line at all is written per scientific request. AC27-17: only
    the deliberate 403 and 422 reach the hourly window. Same guarantees for S0 and S1 (D-R4,
    024-F.26B): S1 uses the same routes and modules, with no counts of its own."""
    storage = FakeStorage()
    storage.pin = ("SYN-UED-SEL-1.0.0", "cd" * 32)
    app.state.research_form = FormService(
        storage, versions, "SYN-CAMP-form", code_key=CODE_KEY, instrument=instrument
    )
    with caplog.at_level(logging.DEBUG):
        post(client, "opening", {})
        post(client, "events", {"event": "ended_by_f1"})
        post(client, "submissions", body())
        post(client, "submissions", body(answers={"V01": "SYN-marker"}))
        post(client, "submissions", body(submission_key="SYN-K02-bad"))
        post(client, "submissions/status", {"submission_key": KEY})
        post(client, "withdrawals", {"code": new_code()})
        post(client, "opening", {}, Origin="https://example.invalid")
        client.get("/v1/research/s0/unknown")
        client.get("/v1/health")  # domain A keeps its request log (control)
    # The test client's own HTTP log (httpx) is not part of the application.
    text = "\n".join(r.getMessage() for r in caplog.records if not r.name.startswith("httpx"))
    assert "/v1/research" not in text, "a scientific request was logged"
    assert "/v1/health" in text  # the request log of domain A still exists
    assert not FORBIDDEN.search(text), "forbidden pattern in the application log"
    counts: dict[str, int] = {}
    hourly = 0
    # A boundary may fall inside; hourly and daily names are disjoint (024-F.25, RV-01).
    for line in app.state.research_telemetry.partial():
        entry = json.loads(line)
        if entry.get("window") in {"hour", "day"}:
            for name, value in entry["counts"].items():
                counts[name] = counts.get(name, 0) + value
                hourly += value if entry["window"] == "hour" else 0
    assert counts["requests"] == 9 and counts["http_403"] == 1 and counts["http_422"] == 1
    assert counts["status_queries"] == 1 and counts["withdrawal_requests"] == 1
    assert hourly == 2  # AC27-17: the normal visit added nothing to the hourly window


# --- V-05: OpenAPI separation ---------------------------------------------------------
def _refs(node: object) -> Iterator[str]:
    if isinstance(node, dict):
        for key, value in node.items():
            if key == "$ref" and isinstance(value, str):
                yield value.rsplit("/", 1)[-1]
            else:
                yield from _refs(value)
    elif isinstance(node, list):
        for value in node:
            yield from _refs(value)


def _closure(names: set[str], schemas: Mapping[str, object]) -> set[str]:
    seen: set[str] = set()
    pending = list(names)
    while pending:
        name = pending.pop()
        if name not in seen:
            seen.add(name)
            pending.extend(_refs(schemas[name]))
    return seen


def test_openapi_research_tag_shares_no_data_schema_with_domain_a(app: Any) -> None:
    schema = app.openapi()
    schemas = schema["components"]["schemas"]
    research: set[str] = set()
    domain_a: set[str] = set()
    for path, operations in schema["paths"].items():
        for operation in operations.values():
            tags = operation.get("tags", [])
            if path.startswith("/v1/research/"):
                assert tags == ["research"], path
                research |= set(_refs(operation))
            else:
                assert "research" not in tags, path
                domain_a |= set(_refs(operation))
    research, domain_a = _closure(research, schemas), _closure(domain_a, schemas)
    # The RFC 9457 envelope of themis.core is the only allowed common schema (ADR-0021 §3).
    assert research & domain_a <= {"Problem"}
    data = research - {"Problem"}
    assert data and all(name.startswith("Research") for name in data), data


# Python 3.13 renamed two standard HTTP reason phrases that FastAPI uses as default response
# descriptions. The versioned contract is exported with the host tooling (Python 3.12) and the
# reference image runs Python 3.13, so both spellings are mapped to one before comparing
# (V-02, 024-E.2). Any other difference still fails.
_PHRASES = {
    "Unprocessable Content": "Unprocessable Entity",
    "Content Too Large": "Request Entity Too Large",
}


def _normalized(node: Any) -> Any:
    if isinstance(node, dict):
        return {key: _normalized(value) for key, value in node.items()}
    if isinstance(node, list):
        return [_normalized(value) for value in node]
    return _PHRASES.get(node, node) if isinstance(node, str) else node


def test_contract_file_is_current(app: Any) -> None:
    exported = json.dumps(app.openapi(), ensure_ascii=True, indent=2, sort_keys=True)
    contract = Path(__file__).resolve().parents[3] / "packages" / "contracts" / "openapi.json"
    if not contract.exists():
        pytest.skip("contract not mounted in this environment")
    stored = json.loads(contract.read_text(encoding="utf-8"))
    assert _normalized(stored) == _normalized(json.loads(exported))
