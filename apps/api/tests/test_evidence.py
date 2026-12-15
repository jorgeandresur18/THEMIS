"""Internal affiliation evidence (PROMPT 020, remediated in 023-B). No HTTP surface (OBS-02).

These are tests of the persisted model and its controls, not executions of AFF-001.
"""

import os
from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta
from itertools import count
from threading import Barrier
from typing import cast
from uuid import UUID, uuid4

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import Engine, create_engine, text
from sqlalchemy.exc import DBAPIError
from test_casework import CASES, csrf, worker
from test_identity import client as client
from test_identity import owner as owner
from test_identity import settings as settings
from test_lifecycle import remove

from themis.core.config import Settings
from themis.dike import evidence
from themis.dike.evidence_view import eligibility, load
from themis.dike.lifecycle.database import RETENTION, exact, purge
from themis.dike.lifecycle.journal import Store
from themis.dike.rules.manifests import PolicyManifest, verified
from themis.dike.rules.temporal import business_day

pytestmark = pytest.mark.skipif(
    not os.environ.get("DIKE_TEST_EVIDENCE_PASSWORD"),
    reason="Use the disposable roles in scripts/test-dike.ps1",
)
COMPANY_A = "00000000-0000-4000-8000-000000000001"  # SYN0000000001: SYN-REL-A / SYN-REL-B
COMPANY_B = "00000000-0000-4000-8000-000000000002"  # SYN0000000002: SYN-REL-C
TABLES = ("work_links", "scopes", "sources", "assertions", "checks", "check_edges", "approvals")
NUMBERS = count(801)


def day(number: int) -> str:
    return f"2025-01-{number:02}"


def bounds(first: int, last: int) -> dict[str, object]:
    return {
        "start_min": day(first),
        "start_max": day(first),
        "end_min": day(last),
        "end_max": day(last),
    }


@pytest.fixture
def engines(settings: Settings) -> Iterator[tuple[Engine, Engine, Engine]]:
    password = os.environ["DIKE_TEST_EVIDENCE_PASSWORD"]
    built = tuple(
        create_engine(
            settings.database_url.set(username=user, password=secret), hide_parameters=True
        )
        for user, secret in (
            (settings.database_url.username, settings.database_url.password),
            ("themis_evidence_approver", f"{password}-approver"),
            ("themis_evidence_operator", f"{password}-operator"),
        )
    )
    try:
        yield cast(tuple[Engine, Engine, Engine], built)
    finally:
        for engine in built:
            engine.dispose()


@dataclass
class Scenario:
    owner: Engine
    client: TestClient
    app: Engine
    approver: Engine
    operator: Engine
    store: Store
    actor: UUID
    case: UUID

    def approve(self, plan: dict[str, object], target: UUID | None = None) -> UUID:
        permission = evidence.approve(
            self.approver,
            self.store,
            target or self.case,
            plan,
            datetime.now(UTC) + timedelta(minutes=10),
        )
        assert permission is not None
        return permission

    def run(self, plan: dict[str, object], target: UUID | None = None) -> str:
        return evidence.execute(self.operator, self.store, self.approve(plan, target))

    def period(self, start: str = "2025-01-01", end: str = "2025-01-31") -> str:
        response = self.client.post(
            f"{CASES}/{self.case}/work-periods",
            headers=csrf(self.client),
            json={"start_date": start, "end_date": end},
        )
        assert response.status_code == 201
        return str(response.json()["id"])

    def patch(self, body: dict[str, object]) -> None:
        response = self.client.patch(f"{CASES}/{self.case}", headers=csrf(self.client), json=body)
        assert response.status_code == 200

    def new_case(self) -> UUID:
        response = self.client.post(
            CASES, headers=csrf(self.client), json={"company_id": COMPANY_A}
        )
        assert response.status_code == 201
        return UUID(response.json()["id"])

    def policy(self) -> PolicyManifest:
        with self.owner.connect() as db:
            row = db.execute(
                text("""
                SELECT manifest,manifest_sha256 FROM atlas.evidence_policy_versions
                WHERE version='1.0.0'
            """)
            ).one()
        manifest = verified(row.manifest, row.manifest_sha256)
        assert isinstance(manifest, PolicyManifest)
        return manifest

    def state(self, claim: str, number: int, revision: int = 1) -> str:
        with self.owner.connect() as db:
            return str(
                db.execute(
                    text(
                        "SELECT atlas.evidence_check_state(:case,'SYN-REL-A',:claim,:rev,:day,:at)"
                    ),
                    {
                        "case": self.case,
                        "claim": claim,
                        "rev": revision,
                        "day": day(number),
                        "at": datetime.now(UTC),
                    },
                ).scalar_one()
            )


def document(
    source: str, claim: str, polarity: str = "affiliation_present", **extra: object
) -> dict[str, object]:
    return {
        "action": "document",
        "scope": "SYN-REL-A",
        "source": source,
        "claim": claim,
        "revision": 1,
        "polarity": polarity,
        **bounds(1, 30),
        **extra,
    }


def check(
    claim: str,
    source: str,
    identifier: str,
    revision: int,
    result: str,
    first: int,
    last: int,
    previous: list[list[str | int]],
    **extra: object,
) -> dict[str, object]:
    extent = {f"scope_{k}": v for k, v in bounds(first, last).items()} if result == "fit" else {}
    return {
        "action": "check",
        "scope": "SYN-REL-A",
        "claim": claim,
        "revision": 1,
        "source": source,
        "source_revision": 1,
        "check": identifier,
        "check_revision": revision,
        "result": result,
        "mask_start": day(first),
        "mask_end": day(last),
        "predecessors": previous,
        **extent,
        **extra,
    }


@pytest.fixture
def scenario(owner: Engine, client: TestClient, engines: tuple[Engine, Engine, Engine]) -> Scenario:
    actor = worker(owner, client, next(NUMBERS))
    built = Scenario(
        owner, client, *engines, cast(FastAPI, client.app).state.lifecycle_store, actor, UUID(int=0)
    )
    built.case = built.new_case()
    return built


@pytest.mark.parametrize("forced", [False, True])
def test_declarations_revisions_and_rls(scenario: Scenario, forced: bool) -> None:
    s, owner = scenario, scenario.owner
    tables = [f"evidence_{t}" for t in TABLES] + ["casework_employer_history"]
    if forced:
        with owner.begin() as db:
            for table in tables:
                db.execute(text(f"ALTER TABLE atlas.{table} ENABLE ROW LEVEL SECURITY"))
                db.execute(text(f"ALTER TABLE atlas.{table} FORCE ROW LEVEL SECURITY"))
            db.execute(text("GRANT SELECT ON atlas.evidence_assertions TO themis_app"))
    try:
        claim = str(uuid4())
        base = {"claim": claim, "scope": "SYN-REL-A", "expected": 0}
        positive = base | {"polarity": "affiliation_present", "observed_on": day(5), **bounds(1, 1)}
        request = uuid4()
        assert evidence.declare(s.app, s.store, s.actor, s.case, positive, request)
        assert not evidence.declare(s.app, s.store, uuid4(), s.case, positive)
        for invalid in (
            {"scope": "SYN-UNLISTED"},
            {"verification": "fit"},
            bounds(10, 1),
            {"start_min": "2026-01-01", "start_max": "2026-01-01"},
            {"change": "transcription"},
        ):
            assert not evidence.declare(
                s.app, s.store, s.actor, s.case, positive | {"claim": str(uuid4())} | invalid
            )
        revision = base | {"expected": 1, "polarity": "affiliation_present", **bounds(1, 2)}
        # A transcription correction keeps the original observation act and its date.
        assert not evidence.declare(
            s.app,
            s.store,
            s.actor,
            s.case,
            revision | {"change": "transcription", "observed_on": day(9)},
        )
        assert evidence.declare(
            s.app, s.store, s.actor, s.case, revision | {"change": "transcription"}
        )
        assert evidence.declare(
            s.app,
            s.store,
            s.actor,
            s.case,
            revision | {"expected": 2, "change": "new_observation", "observed_on": day(20)},
        )
        assert evidence.declare(
            s.app,
            s.store,
            s.actor,
            s.case,
            base
            | {
                "expected": 3,
                "change": "retirement",
                "retired": True,
                "polarity": "affiliation_present",
            },
        )
        assert evidence.declare(
            s.app,
            s.store,
            s.actor,
            s.case,
            base
            | {
                "claim": str(uuid4()),
                "polarity": "affiliation_absent",
                **bounds(1, 30),
                "start_max": day(8),
            },
        )
        assert evidence.declare(
            s.app,
            s.store,
            s.actor,
            s.case,
            base | {"claim": str(uuid4()), "polarity": "inconclusive"},
        )
        with owner.connect() as db:
            rows = db.execute(
                text("""
                SELECT revision,observed_on::text,observed_state,observation_of,change_kind
                FROM atlas.evidence_assertions WHERE case_id=:case AND id=:claim ORDER BY revision
            """),
                {"case": s.case, "claim": claim},
            ).all()
            assert [tuple(r) for r in rows] == [
                (1, day(5), "known", None, "initial"),
                (2, day(5), "known", 1, "transcription"),
                (3, day(20), "known", None, "new_observation"),
                (4, day(20), "known", 3, "retirement"),
            ]
            assert (
                db.execute(
                    text("""
                SELECT count(*) FROM atlas.audit_events WHERE request_id=:r AND target_id=:c
            """),
                    {"r": request, "c": s.case},
                ).scalar_one()
                == 1
            )
            assert db.execute(
                text("""
                SELECT bool_and(issued_state='not_applicable' AND validity_state='not_applicable'
                                AND recorded_by='worker' AND approval_id IS NULL)
                FROM atlas.evidence_sources WHERE case_id=:case
            """),
                {"case": s.case},
            ).scalar_one()
        with s.app.connect() as db:
            if forced:
                assert not db.execute(text("SELECT 1 FROM atlas.evidence_assertions")).first()
                db.execute(text("SELECT set_config('app.user_id',:a,true)"), {"a": str(s.actor)})
                assert db.execute(text("SELECT count(*) FROM atlas.evidence_assertions")).scalar()
        for engine in (s.operator,) if forced else (s.app, s.operator):
            with engine.connect() as db:
                assert not db.execute(
                    text("SELECT rolbypassrls FROM pg_roles WHERE rolname=session_user")
                ).scalar_one()
                with pytest.raises(DBAPIError, match="permission denied"):
                    db.execute(text("SELECT * FROM atlas.evidence_assertions"))
    finally:
        if forced:
            with owner.begin() as db:
                db.execute(text("REVOKE SELECT ON atlas.evidence_assertions FROM themis_app"))
                for table in tables:
                    db.execute(text(f"ALTER TABLE atlas.{table} NO FORCE ROW LEVEL SECURITY"))
                    db.execute(text(f"ALTER TABLE atlas.{table} DISABLE ROW LEVEL SECURITY"))


def test_attribution_follows_the_employer_at_record_time(scenario: Scenario) -> None:
    s = scenario
    link = {"action": "link", "scope": "SYN-REL-A", "revision": 1}
    before = s.period("2025-01-01", "2025-01-15")
    s.patch({"declared_modality": "verbal_agreement"})  # unrelated edit (M-03)
    assert s.run(link | {"period": s.period("2025-01-16", "2025-01-31")}) == "applied"
    assert s.run(document(str(uuid4()), str(uuid4()))) == "applied"
    s.patch({"company_id": COMPANY_B})
    after = s.period("2025-02-01", "2025-02-28")
    # Recorded under A: still attributable to A after the rectification (M-02/M-03).
    assert s.run(link | {"period": before}) == "applied"
    assert s.run(link | {"period": after}) == "denied"
    assert s.run(document(str(uuid4()), str(uuid4()))) == "applied"  # scope A stays usable
    relation_c = {"action": "link", "scope": "SYN-REL-C", "revision": 1}
    assert s.run(relation_c | {"period": after}) == "applied"
    with s.owner.begin() as db:
        # A period revision older than any known employer state stays unattributed.
        legacy = uuid4()
        db.execute(
            text("""
            INSERT INTO atlas.casework_work_periods(case_id,id,revision,start_date,end_date,
                recorded_at)
            SELECT :case,:id,1,'2025-01-01','2025-01-31',min(effective_from)-interval '1 day'
            FROM atlas.casework_employer_history WHERE case_id=:case
        """),
            {"case": s.case, "id": legacy},
        )
        history = db.execute(
            text("""
            SELECT provenance,company_id::text FROM atlas.casework_employer_history
            WHERE case_id=:case ORDER BY effective_from,id
        """),
            {"case": s.case},
        ).all()
    assert s.run(link | {"period": str(legacy)}) == "denied"
    assert [tuple(r) for r in history] == [("recorded", COMPANY_A), ("recorded", COMPANY_B)]
    with s.owner.connect() as db:
        assert (
            db.execute(
                text("""
            SELECT string_agg(scope || ':' || period_id, ',' ORDER BY scope, period_id)
            FROM atlas.evidence_work_links WHERE case_id=:case
        """),
                {"case": s.case},
            )
            .scalar_one()
            .count(":")
            == 3
        )


def test_documentary_support_reaches_the_temporal_filter(scenario: Scenario) -> None:
    s = scenario
    policy, as_of = s.policy(), date(2025, 1, 31)
    claims = {}
    for polarity in ("affiliation_present", "affiliation_absent"):
        source, claim = str(uuid4()), str(uuid4())
        claims[polarity] = claim
        assert (
            s.run(
                document(
                    source,
                    claim,
                    polarity,
                    observed_on=day(5),
                    validity_start=day(1),
                    validity_end=day(31),
                )
            )
            == "applied"
        )
        assert (
            s.run(
                check(
                    claim,
                    source,
                    str(uuid4()),
                    1,
                    "fit",
                    1,
                    30,
                    [],
                    checked_at="2025-02-02T12:00:00Z",
                )
            )
            == "applied"
        )
    unknown_validity = str(uuid4())
    assert s.run(document(str(uuid4()), unknown_validity, observed_on=day(5))) == "applied"
    assert s.run(document(str(uuid4()), str(uuid4()), validity_not_applicable=True)) == "denied"
    assert s.run(document(str(uuid4()), str(uuid4()), validity_start=day(1))) == "denied"
    future = str(uuid4())
    assert s.run(document(future, str(uuid4()), observed_on=day(5))) == "applied"
    now = datetime.now(UTC)  # T: fixed after every recording, as a capture would
    with s.owner.connect() as db:
        decisions = {
            ref.claim: d
            for ref, d in eligibility(
                db, s.case, "SYN-REL-A", policy, as_of, now, date(2025, 1, 15)
            )
        }
        loaded = {
            ref.claim: entry for ref, entry in load(db, s.case, "SYN-REL-A", date(2025, 1, 15), now)
        }
        checked = db.execute(
            text("""
            SELECT bool_and(checked_at='2025-02-02T12:00:00Z' AND approval_id IS NOT NULL)
            FROM atlas.evidence_checks WHERE case_id=:case
        """),
            {"case": s.case},
        ).scalar_one()
    assert checked
    for polarity, claim in claims.items():
        decision = decisions[UUID(claim)]
        assert decision.included and decision.check_state == "fit", polarity
        assert {"late_recording", "late_check"} <= set(decision.reasons)
        assert loaded[UUID(claim)].validity == (date(2025, 1, 1), date(2025, 1, 31))
    # Civil days are America/Guayaquil: 2025-02-01T00:00Z is still 31 January there.
    assert business_day(datetime(2025, 2, 1, tzinfo=UTC)) == as_of
    assert decisions[UUID(unknown_validity)].reasons == ("unknown_validity",)
    assert not decisions[UUID(unknown_validity)].included
    # Future check instants are rejected; nothing is scheduled ahead.
    assert (
        s.run(
            check(
                unknown_validity,
                future,
                str(uuid4()),
                1,
                "pending",
                1,
                2,
                [],
                checked_at="2099-01-01T00:00:00Z",
            )
        )
        == "denied"
    )


def test_document_rectification_keeps_or_replaces_the_observation_act(scenario: Scenario) -> None:
    s = scenario
    source, claim = str(uuid4()), str(uuid4())
    assert s.run(document(source, claim, observed_on=day(5))) == "applied"
    step = document(source, claim) | {"revision": 2, "change": "transcription"}
    assert s.run(step | {"observed_on": day(9)}) == "denied"
    assert s.run(step) == "applied"
    assert (
        s.run(
            document(source, claim, observed_on=day(20))
            | {"revision": 3, "change": "new_observation"}
        )
        == "applied"
    )
    with s.owner.connect() as db:
        entries = [
            entry
            for _, entry in load(db, s.case, "SYN-REL-A", date(2025, 1, 15), datetime.now(UTC))
        ]
    origins = [
        (
            e.assertion[1],
            e.origin.observed_on,
            e.origin.observation_act[1] if e.origin.observation_act else None,
            e.origin.emission_act[1] if e.origin.emission_act else None,
            e.superseded,
        )
        for e in entries
    ]
    assert origins == [
        (1, date(2025, 1, 5), 1, 1, True),
        (2, date(2025, 1, 5), 1, 1, True),
        (3, date(2025, 1, 20), 3, 1, False),
    ]


def test_check_succession_revocation_and_concurrency(scenario: Scenario) -> None:
    s = scenario
    source, claim = str(uuid4()), str(uuid4())
    assert s.run(document(source, claim)) == "applied"
    identifier, competitor = str(uuid4()), str(uuid4())
    permissions = [
        s.approve(check(claim, source, c, 1, "pending", 1, 30, []))
        for c in (identifier, competitor)
    ]
    assert (
        evidence.execute(
            s.operator,
            s.store,
            s.approve(
                check(claim, source, identifier, 1, "pending", 1, 30, []) | {"source_revision": 2}
            ),
        )
        == "denied"
    )
    barrier = Barrier(2, timeout=10)

    def race(permission: UUID) -> str:
        barrier.wait()
        return evidence.execute(s.operator, s.store, permission)

    with ThreadPoolExecutor(max_workers=2) as pool:
        outcomes = list(pool.map(race, permissions))
    assert sorted(outcomes) == ["applied", "denied"]
    winner = (identifier, competitor)[outcomes.index("applied")]
    assert (
        evidence.execute(s.operator, s.store, permissions[outcomes.index("applied")])
        == "already_applied"
    )
    assert s.state(claim, 15) == "pending"
    assert s.run(check(claim, source, winner, 2, "fit", 1, 30, [[winner, 1]])) == "applied"
    partial = str(uuid4())
    expires = (datetime.now(UTC) + timedelta(hours=1)).isoformat()
    assert (
        s.run(
            check(claim, source, partial, 1, "not_fit", 11, 20, [[winner, 2]], expires_at=expires)
        )
        == "applied"
    )
    assert [s.state(claim, d) for d in (10, 15, 21)] == ["fit", "not_fit", "fit"]
    assert s.run(check(claim, source, partial, 2, "revoked", 11, 20, [[partial, 1]])) == "applied"
    assert [s.state(claim, d) for d in (10, 15, 21)] == ["fit", "revoked", "fit"]
    # An undeclared overlap is rejected by the ordinary writer.
    assert s.run(check(claim, source, str(uuid4()), 1, "fit", 5, 6, [])) == "denied"


def test_obs01_ca01_exact_and_independent_of_read_order(scenario: Scenario) -> None:
    s = scenario
    expected = ["fit"] * 10 + ["check_conflict"] * 10 + ["not_fit"] * 10
    rows = {
        "fit": "('fit',daterange('2025-01-01','2025-01-21'))",
        "not_fit": "('not_fit',daterange('2025-01-11','2025-01-31'))",
    }
    for order in (("fit", "not_fit"), ("not_fit", "fit")):
        source, claim, identifier = str(uuid4()), str(uuid4()), str(uuid4())
        assert s.run(document(source, claim)) == "applied"
        # Import/recovery oracle: two revisions of one ID both remain effective heads.
        with s.owner.begin() as db:
            for label in order:
                revision = 1 if label == "fit" else 2
                db.execute(
                    text(f"""
                    INSERT INTO atlas.evidence_checks(case_id,scope,assertion_id,
                        assertion_revision,id,revision,result,mask,possible,certain,checked_at)
                    SELECT :case,'SYN-REL-A',:claim,1,:id,:revision,v.result,v.mask,
                        CASE WHEN v.result='fit' THEN v.mask END,
                        CASE WHEN v.result='fit' THEN v.mask END,'2025-02-01'
                    FROM (VALUES {rows[label]}) v(result,mask)
                """),
                    {"case": s.case, "claim": claim, "id": identifier, "revision": revision},
                )
        assert [s.state(claim, d) for d in range(1, 31)] == expected, order
    # Control: an explicit substitution over 11–20 applies without fabricating a conflict.
    source, claim, identifier = str(uuid4()), str(uuid4()), str(uuid4())
    assert s.run(document(source, claim)) == "applied"
    assert s.run(check(claim, source, identifier, 1, "fit", 1, 30, [])) == "applied"
    assert (
        s.run(check(claim, source, identifier, 2, "not_fit", 11, 20, [[identifier, 1]]))
        == "applied"
    )
    assert [s.state(claim, d) for d in range(1, 31)] == (
        ["fit"] * 10 + ["not_fit"] * 10 + ["fit"] * 10
    )


def test_revocation_deletion_and_purge(scenario: Scenario) -> None:
    s = scenario
    other = s.new_case()
    granted = s.approve(document(str(uuid4()), str(uuid4())))
    assert evidence.revoke(s.approver, s.store, granted)
    assert evidence.execute(s.operator, s.store, granted) == "denied"
    point = exact(s.store.read())
    pending = s.approve(document(str(uuid4()), str(uuid4())))
    with s.operator.begin() as db:
        assert (
            db.execute(
                text("SELECT atlas.evidence_execute(:id,:i,:e,:s,:d)"),
                {
                    "id": pending,
                    "i": uuid4(),
                    "e": point.epoch,
                    "s": point.sequence,
                    "d": point.digest,
                },
            ).scalar_one()
            == "denied"
        )
    assert (
        s.run({"action": "link", "scope": "SYN-REL-A", "revision": 1, "period": s.period()})
        == "applied"
    )
    for_account = s.approve(document(str(uuid4()), str(uuid4())), other)
    assert remove(s.client, f"{CASES}/{s.case}") == 204
    assert evidence.execute(s.operator, s.store, pending) == "denied"
    assert remove(s.client, "/v1/auth/me") == 204
    assert evidence.execute(s.operator, s.store, for_account) == "denied"
    with s.owner.begin() as db:
        purge(db, datetime.now(UTC) + RETENTION + timedelta(days=1))
        for table in [f"evidence_{t}" for t in TABLES] + ["casework_employer_history"]:
            assert not db.execute(
                text(f"SELECT 1 FROM atlas.{table} WHERE case_id IN (:a,:b)"),
                {"a": s.case, "b": other},
            ).first(), table
