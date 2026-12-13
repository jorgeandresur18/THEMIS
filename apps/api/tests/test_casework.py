from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine, create_engine, text
from sqlalchemy.exc import DBAPIError
from test_identity import CSRF, ORIGIN, SESSION, credentials, invitation, login
from test_identity import client as client
from test_identity import owner as owner
from test_identity import pytestmark as pytestmark
from test_identity import settings as settings

from themis.core.config import Settings
from themis.core.main import create_app

CASES = "/v1/cases"
COMPANY = "00000000-0000-4000-8000-000000000001"


def worker(owner: Engine, client: TestClient, number: int, role: str = "worker") -> UUID:
    info = invitation(owner, number, role)
    credentials(client, info)
    login(client, info)
    return UUID(client.get("/v1/auth/me").json()["id"])


def csrf(client: TestClient) -> dict[str, str]:
    return ORIGIN | {"X-CSRF-Token": client.cookies[CSRF]}


@pytest.mark.parametrize("rls", [False, True], ids=["repository", "rls"])
def test_casework_method_and_owner_matrix(
    owner: Engine,
    settings: Settings,
    client: TestClient,
    rls: bool,
    caplog: pytest.LogCaptureFixture,
) -> None:
    n = 940 if rls else 930
    with owner.begin() as db:
        assert (
            db.execute(
                text("""
            SELECT relrowsecurity FROM pg_class WHERE oid='atlas.casework_cases'::regclass
        """)
            ).scalar_one()
            is False
        )
    actor = worker(owner, client, n)
    deleted_id = uuid4()
    with owner.begin() as db:
        db.execute(
            text("""
            INSERT INTO atlas.casework_cases (id,owner_id,deleted_at)
            VALUES (:id,:owner,clock_timestamp())
        """),
            {"id": deleted_id, "owner": actor},
        )
        if rls:
            db.execute(
                text("""
                ALTER TABLE atlas.casework_cases ENABLE ROW LEVEL SECURITY;
                ALTER TABLE atlas.casework_cases FORCE ROW LEVEL SECURITY
            """)
            )
    try:
        assert client.get(CASES).json()["total"] == 0
        assert client.post(CASES, json={}, headers=ORIGIN).status_code == 403
        assert (
            client.post(CASES, json={}, headers={"X-CSRF-Token": client.cookies[CSRF]}).status_code
            == 403
        )
        caplog.set_level("INFO")
        created = client.post(CASES, json={}, headers=csrf(client))
        assert created.status_code == 201
        initial = created.json()
        assert initial["status"] == "incomplete"
        assert initial["dataset_kind"] == "synthetic"
        assert initial["provenance"] == {
            "code": "SYN-CASEWORK",
            "version": "1.0.0",
            "verification_level": "declared",
        }
        assert "owner_id" not in initial
        case_id = initial["id"]
        path = f"{CASES}/{case_id}"
        assert client.get(path).json() == initial
        assert client.patch(path, json={"company_id": COMPANY}, headers=ORIGIN).status_code == 403
        updated = client.patch(
            path,
            headers=csrf(client),
            json={
                "company_id": COMPANY,
                "declared_modality": "employment_contract",
                "start_date": "2024-07-01",
            },
        )
        assert updated.status_code == 200
        assert updated.json()["status"] == "recorded"
        assert updated.json()["updated_at"] >= initial["updated_at"]
        assert (
            client.patch(path, headers=csrf(client), json={"end_date": "2024-10-01"}).status_code
            == 200
        )
        assert client.get(path).json()["company_id"] == COMPANY
        assert (
            client.patch(path, headers=csrf(client), json={"company_id": None}).json()["status"]
            == "incomplete"
        )
        for invalid in (
            {"owner_id": str(actor)},
            {"dataset_kind": "real"},
            {"alias": "SYN-EXCLUDED-VALUE"},
            {"company_id": str(uuid4())},
            {"declared_modality": "invalid"},
            {"start_date": "2024-02-01"},
            {"start_date": "2024-07-01T00:00:00"},
            {"end_date": "2024-04-01", "start_date": "2024-07-01"},
        ):
            response = client.post(CASES, json=invalid, headers=csrf(client))
            assert response.status_code == 422
            assert response.headers["content-type"] == "application/problem+json"
            assert "SYN-EXCLUDED-VALUE" not in response.text
        assert (
            client.patch(path, headers=csrf(client), json={"end_date": "2024-01-01"}).status_code
            == 422
        )
        assert client.get(path).json()["end_date"] == "2024-10-01"
        assert client.post(CASES, headers=csrf(client), json={}).status_code == 201
        first = client.get(f"{CASES}?page_size=1").json()
        second = client.get(f"{CASES}?page_size=1&page=2").json()
        assert first["total"] == second["total"] == 2
        assert first["items"][0]["id"] != second["items"][0]["id"] == case_id
        assert client.request("DELETE", path, headers=csrf(client), json={}).status_code == 422

        requests = (
            ("GET", CASES),
            ("POST", CASES),
            ("GET", path),
            ("PATCH", path),
            ("DELETE", path),
        )
        with TestClient(create_app(settings), base_url="http://localhost") as other:
            for method, route in requests:
                body = {"confirm": "DELETE"} if method == "DELETE" else {}
                response = other.request(method, route, json=body if method != "GET" else None)
                assert response.status_code == 401
            worker(owner, other, n + 1, "auditor")
            for method, route in requests:
                body = {"confirm": "DELETE"} if method == "DELETE" else {}
                response = other.request(
                    method, route, headers=csrf(other), json=body if method != "GET" else None
                )
                assert response.status_code == 403
        with TestClient(create_app(settings), base_url="http://localhost") as other:
            worker(owner, other, n + 2)
            assert other.get(CASES).json()["total"] == 0
            replay = {"Cookie": f"{SESSION}={other.cookies[SESSION]}"}
            assert client.get(path, headers=replay).status_code == 404
            assert client.get(path).status_code == 200
            missing = f"{CASES}/{uuid4()}"
            for method in ("GET", "PATCH"):
                bodies = []
                for route in (path, missing, f"{CASES}/{deleted_id}"):
                    response = other.request(
                        method,
                        route,
                        headers=csrf(other),
                        json={"company_id": COMPANY} if method == "PATCH" else None,
                    )
                    assert response.status_code == 404
                    assert response.headers["cache-control"] == "no-store"
                    bodies.append(
                        {
                            k: v
                            for k, v in response.json().items()
                            if k not in {"request_id", "instance"}
                        }
                    )
                assert bodies[0] == bodies[1] == bodies[2]
        assert client.get(f"{CASES}/{deleted_id}").status_code == 404
        application_log = "\n".join(
            entry.getMessage() for entry in caplog.records if entry.name == "themis.core.main"
        )
        assert "/v1/cases/{case_id}" in application_log
        assert case_id not in application_log and "SYN-EXCLUDED-VALUE" not in application_log
        with owner.connect() as db:
            assert db.execute(
                text("""
                SELECT outcome, target_id, actor_id, actor_role
                FROM atlas.audit_events WHERE request_id=:id AND action='case.create'
            """),
                {"id": created.headers["x-request-id"]},
            ).one() == (
                "success",
                UUID(case_id),
                actor,
                "worker",
            )
            denied = db.execute(
                text("""
                SELECT count(*) FROM atlas.audit_events
                WHERE action='case.update' AND outcome='denied' AND target_id IS NULL
            """)
            ).scalar_one()
            assert denied > 0
    finally:
        if rls:
            with owner.begin() as db:
                db.execute(
                    text("""
                    ALTER TABLE atlas.casework_cases NO FORCE ROW LEVEL SECURITY;
                    ALTER TABLE atlas.casework_cases DISABLE ROW LEVEL SECURITY
                """)
                )


def test_casework_storage_policy_and_transaction_pool(
    owner: Engine,
    client: TestClient,
    settings: Settings,
) -> None:
    actor = worker(owner, client, 950)
    with TestClient(create_app(settings), base_url="http://localhost") as other:
        foreign_actor = worker(owner, other, 951)
    with owner.begin() as db:
        db.execute(
            text("""
            ALTER TABLE atlas.casework_cases ENABLE ROW LEVEL SECURITY;
            ALTER TABLE atlas.casework_cases FORCE ROW LEVEL SECURITY
        """)
        )
    app = create_engine(settings.database_url, pool_size=1, max_overflow=0, hide_parameters=True)
    case_id, foreign_case_id = uuid4(), uuid4()
    insert = text("INSERT INTO atlas.casework_cases (id,owner_id) VALUES (:id,:owner)")
    count = text("SELECT count(*) FROM atlas.casework_cases")
    who = text("SELECT set_config('app.user_id', :id, true)")
    try:
        with app.begin() as db:
            pid = db.execute(text("SELECT pg_backend_pid()")).scalar_one()
            assert db.execute(
                text("""
                SELECT r.rolsuper,r.rolbypassrls,p.relrowsecurity,p.relforcerowsecurity,
                       pg_get_userbyid(p.relowner)<>current_user
                FROM pg_roles r CROSS JOIN pg_class p
                WHERE r.rolname=current_user AND p.oid='atlas.casework_cases'::regclass
            """)
            ).one() == (False, False, True, True, True)
            assert db.execute(count).scalar_one() == 0
            with pytest.raises(DBAPIError), db.begin_nested():
                db.execute(insert, {"id": case_id, "owner": actor})
            db.execute(who, {"id": str(actor)})
            db.execute(insert, {"id": case_id, "owner": actor})
            with pytest.raises(DBAPIError), db.begin_nested():
                db.execute(insert, {"id": foreign_case_id, "owner": foreign_actor})
            for sql in (
                "UPDATE atlas.casework_cases SET company_id=gen_random_uuid() WHERE id=:id",
                "UPDATE atlas.casework_cases SET start_date='2024-02-01' WHERE id=:id",
                "UPDATE atlas.casework_cases SET owner_id=gen_random_uuid() WHERE id=:id",
                "UPDATE atlas.casework_cases SET deleted_at=now() WHERE id=:id",
                "DELETE FROM atlas.casework_cases WHERE id=:id",
            ):
                with pytest.raises(DBAPIError), db.begin_nested():
                    db.execute(text(sql), {"id": case_id})
        with app.begin() as db:
            assert db.execute(text("SELECT pg_backend_pid()")).scalar_one() == pid
            assert db.execute(count).scalar_one() == 0
            db.execute(who, {"id": "invalid"})
            assert db.execute(count).scalar_one() == 0
            db.execute(who, {"id": str(foreign_actor)})
            db.execute(insert, {"id": foreign_case_id, "owner": foreign_actor})
            assert (
                db.execute(text("SELECT id FROM atlas.casework_cases")).scalar_one()
                == foreign_case_id
            )
            row = db.execute(
                text("""
                UPDATE atlas.casework_cases SET declared_modality='verbal_agreement'
                WHERE id=:id RETURNING id
            """),
                {"id": case_id},
            ).first()
            assert row is None
        with app.connect() as db:
            db.execute(who, {"id": str(actor)})
            assert db.execute(text("SELECT id FROM atlas.casework_cases")).scalar_one() == case_id
            db.rollback()
        with app.begin() as db:
            assert db.execute(text("SELECT pg_backend_pid()")).scalar_one() == pid
            assert db.execute(count).scalar_one() == 0
    finally:
        app.dispose()
        with owner.begin() as db:
            db.execute(
                text("""
                ALTER TABLE atlas.casework_cases NO FORCE ROW LEVEL SECURITY;
                ALTER TABLE atlas.casework_cases DISABLE ROW LEVEL SECURITY
            """)
            )
