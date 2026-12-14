import os
from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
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
from themis.dike.lifecycle.database import RETENTION, exact, purge
from themis.dike.lifecycle.journal import Store

pytestmark = pytest.mark.skipif(
    not os.environ.get("DIKE_TEST_EVIDENCE_PASSWORD"),
    reason="Use the disposable roles in scripts/test-dike.ps1",
)
COMPANY_A = "00000000-0000-4000-8000-000000000001"
COMPANY_B = "00000000-0000-4000-8000-000000000002"
TABLES = ("work_links", "scopes", "sources", "assertions", "checks", "check_edges", "approvals")


@pytest.fixture
def engines(settings: Settings) -> Iterator[tuple[Engine, Engine, Engine]]:
    password = os.environ["DIKE_TEST_EVIDENCE_PASSWORD"]
    app = create_engine(settings.database_url, pool_size=1, max_overflow=0, hide_parameters=True)
    approver = create_engine(
        settings.database_url.set(
            username="themis_evidence_approver", password=f"{password}-approver"
        ),
        hide_parameters=True,
    )
    operator = create_engine(
        settings.database_url.set(
            username="themis_evidence_operator", password=f"{password}-operator"
        ),
        hide_parameters=True,
    )
    try:
        yield app, approver, operator
    finally:
        for engine in (app, approver, operator):
            engine.dispose()


def make_case(client: TestClient) -> UUID:
    response = client.post(CASES, headers=csrf(client), json={"company_id": COMPANY_A})
    assert response.status_code == 201
    return UUID(response.json()["id"])


def make_period(client: TestClient, case: UUID) -> str:
    response = client.post(
        f"{CASES}/{case}/work-periods",
        headers=csrf(client),
        json={"start_date": "2025-01-01", "end_date": "2025-04-01"},
    )
    assert response.status_code == 201
    return str(response.json()["id"])


def bounds(first: int, last: int) -> dict[str, object]:
    return {
        "start_min": f"2025-01-{first:02}",
        "start_max": f"2025-01-{first:02}",
        "end_min": f"2025-01-{last:02}",
        "end_max": f"2025-01-{last:02}",
    }


@pytest.mark.parametrize("forced", [False, True])
def test_evidence_declarations(
    owner: Engine, client: TestClient, engines: tuple[Engine, Engine, Engine], forced: bool
) -> None:
    actor = worker(owner, client, 852 if forced else 851)
    store: Store = cast(FastAPI, client.app).state.lifecycle_store
    app, _, operator = engines
    case = make_case(client)
    if forced:
        with owner.begin() as db:
            for table in TABLES:
                db.execute(text(f"ALTER TABLE atlas.evidence_{table} ENABLE ROW LEVEL SECURITY"))
                db.execute(text(f"ALTER TABLE atlas.evidence_{table} FORCE ROW LEVEL SECURITY"))
            db.execute(text("GRANT SELECT ON atlas.evidence_assertions TO themis_app"))
    try:
        declaration = {"claim": str(uuid4()), "scope": "SYN-REL-A", "expected": 0}
        positive = declaration | {"polarity": "affiliation_present", **bounds(1, 1)}
        assert evidence.declare(app, store, actor, case, positive)
        assert not evidence.declare(app, store, uuid4(), case, positive)
        assert not evidence.declare(
            app, store, actor, case, positive | {"claim": str(uuid4()), "scope": "SYN-UNLISTED"}
        )
        assert not evidence.declare(
            app, store, actor, case, positive | {"claim": str(uuid4()), "verification": "fit"}
        )
        assert not evidence.declare(
            app, store, actor, case, positive | {"claim": str(uuid4()), **bounds(10, 1)}
        )
        negative = {
            **declaration,
            "claim": str(uuid4()),
            "polarity": "affiliation_absent",
            **bounds(1, 30),
            "start_max": "2025-01-08",
        }
        assert evidence.declare(app, store, actor, case, negative)
        assert evidence.declare(
            app,
            store,
            actor,
            case,
            declaration | {"claim": str(uuid4()), "polarity": "inconclusive"},
        )
        with app.connect() as db:
            assert not db.execute(
                text("SELECT nullif(current_setting('app.user_id',true),'')")
            ).scalar()
            if forced:
                assert not db.execute(text("SELECT 1 FROM atlas.evidence_assertions")).first()
                db.execute(
                    text("SELECT set_config('app.user_id',:actor,true)"), {"actor": str(actor)}
                )
                assert (
                    db.execute(text("SELECT count(*) FROM atlas.evidence_assertions")).scalar() == 3
                )
        for engine in (operator,) if forced else (app, operator):
            with engine.connect() as db:
                assert not db.execute(
                    text("SELECT rolbypassrls FROM pg_roles WHERE rolname=session_user")
                ).scalar_one()
                with pytest.raises(DBAPIError, match="permission denied"):
                    db.execute(text("SELECT * FROM atlas.evidence_assertions"))
        with owner.connect() as db:
            assert (
                db.execute(
                    text("SELECT count(*) FROM atlas.evidence_assertions WHERE case_id=:case"),
                    {"case": case},
                ).scalar_one()
                == 3
            )
    finally:
        if forced:
            with owner.begin() as db:
                db.execute(text("REVOKE SELECT ON atlas.evidence_assertions FROM themis_app"))
                for table in TABLES:
                    db.execute(
                        text(f"ALTER TABLE atlas.evidence_{table} NO FORCE ROW LEVEL SECURITY")
                    )
                    db.execute(
                        text(f"ALTER TABLE atlas.evidence_{table} DISABLE ROW LEVEL SECURITY")
                    )


def test_evidence_seed_lifecycle(
    owner: Engine, client: TestClient, engines: tuple[Engine, Engine, Engine]
) -> None:
    worker(owner, client, 853)
    store: Store = cast(FastAPI, client.app).state.lifecycle_store
    _, approver, operator = engines
    case = make_case(client)
    foreign_case = make_case(client)
    period = make_period(client, case)
    legacy = make_period(client, case)
    second_period = make_period(client, case)

    def approve(plan: dict[str, object], target: UUID = case) -> UUID:
        permission = evidence.approve(
            approver, store, target, plan, datetime.now(UTC) + timedelta(minutes=10)
        )
        assert permission is not None
        return permission

    link: dict[str, object] = {
        "action": "link",
        "scope": "SYN-REL-A",
        "period": period,
        "revision": 1,
    }
    assert evidence.execute(operator, store, approve(link, foreign_case)) == "denied"
    assert evidence.execute(operator, store, approve(link)) == "applied"
    assert (
        evidence.execute(
            operator, store, approve(link | {"scope": "SYN-REL-B", "period": second_period})
        )
        == "applied"
    )
    source, claim = str(uuid4()), str(uuid4())
    document = {
        "action": "document",
        "scope": "SYN-REL-A",
        "source": source,
        "claim": claim,
        "revision": 1,
        "polarity": "affiliation_present",
        **bounds(1, 30),
    }
    document_grant = approve(document)
    account_grant = approve(
        document | {"source": str(uuid4()), "claim": str(uuid4())}, foreign_case
    )
    assert evidence.execute(operator, store, account_grant) == "applied"
    assert evidence.execute(operator, store, document_grant) == "applied"
    assert evidence.execute(operator, store, document_grant) == "already_applied"
    assert evidence.execute(operator, store, approve(document)) == "denied"
    point = exact(store.read())
    with operator.begin() as db:
        assert (
            db.execute(
                text("SELECT atlas.evidence_execute(:id,:installation,:epoch,:sequence,:digest)"),
                {
                    "id": document_grant,
                    "installation": uuid4(),
                    "epoch": point.epoch,
                    "sequence": point.sequence,
                    "digest": point.digest,
                },
            ).scalar_one()
            == "denied"
        )

    def check(
        identifier: str,
        revision: int,
        result: str,
        first: int,
        last: int,
        previous: list[list[str | int]],
    ) -> dict[str, object]:
        extent = (
            {f"scope_{k}": v for k, v in bounds(first, last).items()} if result == "fit" else {}
        )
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
            "mask_start": f"2025-01-{first:02}",
            "mask_end": f"2025-01-{last:02}",
            "predecessors": previous,
            **extent,
        }

    def selected(day: int, after: timedelta = timedelta(0)) -> str:
        with owner.connect() as db:
            return str(
                db.execute(
                    text(
                        "SELECT atlas.evidence_check_state(:case,'SYN-REL-A',:claim,1,:day,:stamp)"
                    ),
                    {
                        "case": case,
                        "claim": claim,
                        "day": f"2025-01-{day:02}",
                        "stamp": datetime.now(UTC) + after,
                    },
                ).scalar_one()
            )

    identifier, competitor = str(uuid4()), str(uuid4())
    assert (
        evidence.execute(
            operator,
            store,
            approve(check(identifier, 1, "pending", 1, 30, []) | {"source_revision": 2}),
        )
        == "denied"
    )
    permissions = [
        approve(check(candidate, 1, "pending", 1, 30, [])) for candidate in (identifier, competitor)
    ]
    barrier = Barrier(2, timeout=10)

    def race(permission: UUID) -> str:
        barrier.wait()
        return evidence.execute(operator, store, permission)

    with ThreadPoolExecutor(max_workers=2) as pool:
        outcomes = list(pool.map(race, permissions))
    assert sorted(outcomes) == ["applied", "denied"]
    winner = (identifier, competitor)[outcomes.index("applied")]
    assert selected(15) == "pending"
    assert (
        evidence.execute(operator, store, approve(check(winner, 2, "fit", 1, 30, [[winner, 1]])))
        == "applied"
    )
    assert selected(15) == "fit"
    partial = str(uuid4())
    expires = (datetime.now(UTC) + timedelta(hours=1)).isoformat()
    assert (
        evidence.execute(
            operator,
            store,
            approve(check(partial, 1, "not_fit", 11, 20, [[winner, 2]]) | {"expires_at": expires}),
        )
        == "applied"
    )
    assert [selected(day) for day in (10, 15, 21)] == ["fit", "not_fit", "fit"]
    assert selected(15, timedelta(hours=2)) == "check_expired"
    assert (
        evidence.execute(
            operator, store, approve(check(partial, 2, "revoked", 11, 20, [[partial, 1]]))
        )
        == "applied"
    )
    assert [selected(day) for day in (10, 15, 21)] == ["fit", "revoked", "fit"]

    # Import/recovery oracle only: the ordinary writer rejects unannounced overlap.
    with owner.begin() as db:
        for identifier, revision, first, after_last in (
            (winner, 3, "2025-01-08", "2025-01-10"),
            (str(uuid4()), 1, "2025-01-21", "2025-01-23"),
        ):
            db.execute(
                text("""
                INSERT INTO atlas.evidence_checks(case_id,scope,assertion_id,assertion_revision,
                    id,revision,result,mask)
                VALUES (:case,'SYN-REL-A',:claim,1,:id,:revision,'not_fit',
                         daterange(:first,:after_last))
             """),
                {
                    "case": case,
                    "claim": claim,
                    "id": identifier,
                    "revision": revision,
                    "first": first,
                    "after_last": after_last,
                },
            )
    assert [selected(day) for day in (7, 8, 9, 10)] == [
        "fit",
        "check_conflict",
        "check_conflict",
        "fit",
    ]
    assert [selected(day) for day in (20, 21, 22, 23)] == [
        "revoked",
        "check_conflict",
        "check_conflict",
        "fit",
    ]

    assert evidence.revoke(approver, store, document_grant)
    assert evidence.execute(operator, store, document_grant) == "denied"
    surviving_grant = permissions[outcomes.index("applied")]
    assert evidence.execute(operator, store, surviving_grant) == "already_applied"
    patch = client.patch(f"{CASES}/{case}", headers=csrf(client), json={"company_id": COMPANY_B})
    assert patch.status_code == 200
    assert (
        evidence.execute(operator, store, approve(link | {"scope": "SYN-REL-C", "period": legacy}))
        == "denied"
    )
    with owner.connect() as db:
        assert db.execute(
            text("""SELECT scope FROM atlas.evidence_work_links
                    WHERE case_id=:case ORDER BY scope"""),
            {"case": case},
        ).scalars().all() == ["SYN-REL-A", "SYN-REL-B"]
    assert remove(client, f"{CASES}/{case}") == 204
    assert evidence.execute(operator, store, surviving_grant) == "denied"
    assert remove(client, "/v1/auth/me") == 204
    assert evidence.execute(operator, store, account_grant) == "denied"
    with owner.begin() as db:
        purge(db, datetime.now(UTC) + RETENTION + timedelta(days=1))
        for table in TABLES:
            assert not db.execute(
                text(f"SELECT 1 FROM atlas.evidence_{table} WHERE case_id IN (:case,:other)"),
                {"case": case, "other": foreign_case},
            ).first()
