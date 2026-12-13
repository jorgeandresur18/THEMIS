from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from threading import Barrier
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine, create_engine, text
from sqlalchemy.exc import DBAPIError
from test_casework import csrf, worker
from test_identity import client as client
from test_identity import credentials, invitation, login
from test_identity import owner as owner
from test_identity import pytestmark as pytestmark
from test_identity import settings as settings
from test_lifecycle import create_case, remove

from themis.core.config import Settings
from themis.core.main import create_app

TABLES = ("cases", "obligations", "payments", "allocations")


@contextmanager
def rls_mode(owner: Engine, enabled: bool) -> Iterator[None]:
    if enabled:
        with owner.begin() as db:
            for table in TABLES:
                db.execute(
                    text(f"""
                    ALTER TABLE atlas.casework_{table} ENABLE ROW LEVEL SECURITY;
                    ALTER TABLE atlas.casework_{table} FORCE ROW LEVEL SECURITY
                """)
                )
    try:
        yield
    finally:
        if enabled:
            with owner.begin() as db:
                for table in reversed(TABLES):
                    db.execute(
                        text(f"""
                        ALTER TABLE atlas.casework_{table} NO FORCE ROW LEVEL SECURITY;
                        ALTER TABLE atlas.casework_{table} DISABLE ROW LEVEL SECURITY
                    """)
                    )


def obligation(client: TestClient, case: str, amount: str = "500.00") -> str:
    response = client.post(
        f"{case}/obligations",
        headers=csrf(client),
        json={
            "amount": amount,
            "concept": "agreed_remuneration",
            "due_date": "2024-04-10",
        },
    )
    assert response.status_code == 201
    assert response.json()["verification_level"] == "declared"
    assert response.json()["catalog_code"] == "SYN-CASEWORK-FINANCE"
    return str(response.json()["id"])


def payment(client: TestClient, case: str, amount: str = "150.00") -> str:
    response = client.post(
        f"{case}/payments",
        headers=csrf(client),
        json={
            "amount": amount,
            "paid_on": "2024-04-20",
        },
    )
    assert response.status_code == 201
    assert response.json()["unallocated_credit"] == amount
    return str(response.json()["id"])


def allocations(*items: tuple[str, str]) -> list[dict[str, str]]:
    return [{"obligation_id": key, "amount": amount} for key, amount in items]


@pytest.mark.parametrize("enabled", [False, True])
def test_finance_workflow_and_owner_scope(
    owner: Engine,
    client: TestClient,
    settings: Settings,
    enabled: bool,
) -> None:
    number = 971 if enabled else 969
    worker(owner, client, number)
    with rls_mode(owner, enabled):
        case = f"/v1/cases/{create_case(client)}"
        other_case = f"/v1/cases/{create_case(client)}"
        first = obligation(client, case)
        second = obligation(client, case, "160.00")
        unused = obligation(client, case, "0.00")
        foreign = obligation(client, other_case)
        abono = f"{case}/payments/{payment(client, case)}"
        extra = f"{case}/payments/{payment(client, case, '160.00')}"
        assert client.get(f"{case}/obligations").json()["options"]["amounts"][0] == "0.00"
        assert client.get(f"{case}/payments").json()["items"][0]["paid_on"] == "2024-04-20"

        invalid = [
            {"amount": 150},
            {"amount": "150.000"},
            {"amount": "9.99"},
            {"amount": "-0.01"},
            {"amount": "NaN"},
            {"amount": "1e2"},
            {"amount": "0.00"},
            {"amount": "0.01", "currency": "EUR"},
            {"amount": "0.01", "paid_on": "2024-05-03"},
            {"amount": "0.01", "verification_level": "official"},
        ]
        for data in invalid:
            status = client.post(f"{case}/payments", headers=csrf(client), json=data).status_code
            assert status == 422
        half_cent = client.post(f"{case}/payments", headers=csrf(client), json={"amount": "0.001"})
        assert half_cent.status_code == 422
        assert (
            client.post(
                f"{case}/payments", headers=csrf(client), json={"amount": "9999999999.99"}
            ).json()["amount"]
            == "9999999999.99"
        )
        assert payment(client, case, "0.01")
        assert (
            client.post(
                f"{case}/obligations",
                headers=csrf(client),
                json={
                    "amount": "500.00",
                    "concept": "agreed_remuneration",
                    "period_start": "2024-04-20",
                    "period_end": "2024-04-10",
                },
            ).status_code
            == 422
        )
        assert (
            client.patch(
                f"{case}/obligations/{first}",
                headers=csrf(client),
                json={"period_start": "2024-04-01"},
            ).json()["revision"]
            == 2
        )
        assert (
            client.delete(
                f"{case}/obligations/{unused}",
                headers=csrf(client) | {"Content-Type": "application/json"},
            ).status_code
            == 204
        )

        assigned = client.put(
            f"{abono}/allocations",
            headers=csrf(client),
            json=allocations((first, "100.00"), (second, "25.00")),
        )
        assert assigned.status_code == 200
        assert (assigned.json()["allocated_amount"], assigned.json()["unallocated_credit"]) == (
            "125.00",
            "25.00",
        )
        assert len(assigned.json()["allocations"]) == 2
        response = client.put(
            f"{extra}/allocations", headers=csrf(client), json=allocations((first, "160.00"))
        )
        assert response.json()["unallocated_credit"] == "0.00"
        for body, expected in (
            (allocations((foreign, "50.00")), 404),
            (allocations((str(uuid4()), "50.00")), 404),
            (allocations((first, "150.00"), (second, "0.01")), 409),
            (allocations((first, "50.00"), (first, "50.00")), 422),
        ):
            response = client.put(f"{abono}/allocations", headers=csrf(client), json=body)
            assert response.status_code == expected
        assert client.put(f"{abono}/allocations", json=[]).status_code == 403
        assert (
            client.patch(abono, headers=csrf(client), json={"amount": "100.00"}).status_code == 409
        )
        assert (
            client.delete(
                f"{case}/obligations/{first}",
                headers=csrf(client) | {"Content-Type": "application/json"},
            ).status_code
            == 409
        )
        voided = client.post(f"{abono}/void", headers=csrf(client), json={"reason": "duplicate"})
        assert voided.status_code == 200
        item = voided.json()
        assert item["unallocated_credit"] is None and len(item["allocations"]) == 2
        assert item["paid_on"] == "2024-04-20" and item["voided_at"] is not None
        assert client.put(f"{abono}/allocations", headers=csrf(client), json=[]).status_code == 409

        with TestClient(create_app(settings), base_url="http://localhost") as other:
            assert other.get(f"{case}/payments").status_code == 401
            worker(owner, other, number + 1)
            for method, path, payload in (
                ("GET", f"{case}/obligations", None),
                ("POST", f"{case}/obligations", {"concept": "agreed_remuneration", "amount": "50"}),
                ("PATCH", f"{case}/obligations/{first}", {"amount": "50"}),
                ("DELETE", f"{case}/obligations/{first}", None),
                ("GET", f"{case}/payments", None),
                ("POST", f"{case}/payments", {"amount": "50"}),
                ("PATCH", abono, {"amount": "50"}),
                ("POST", f"{abono}/void", {"reason": "duplicate"}),
                ("PUT", f"{abono}/allocations", []),
            ):
                headers = csrf(other) | {"Content-Type": "application/json"}
                assert other.request(method, path, headers=headers, json=payload).status_code == 404
        assert remove(client, case) == 204
        assert client.get(f"{case}/payments").status_code == 404
        assert client.get(f"{case}/obligations").status_code == 404


def test_finance_transactions_and_database_rls(
    owner: Engine,
    client: TestClient,
    settings: Settings,
) -> None:
    info = invitation(owner, 973)
    credentials(client, info)
    login(client, info)
    actor = client.get("/v1/auth/me").json()["id"]
    with rls_mode(owner, True):
        case_id = create_case(client)
        case = f"/v1/cases/{case_id}"
        target = obligation(client, case)
        other_case = f"/v1/cases/{create_case(client)}"
        foreign = obligation(client, other_case)
        payment_id = payment(client, case)
        path = f"{case}/payments/{payment_id}"
        barrier = Barrier(2)

        def assign() -> int:
            barrier.wait(timeout=10)
            return int(
                client.put(
                    f"{path}/allocations",
                    headers=csrf(client),
                    json=allocations((target, "150.00")),
                ).status_code
            )

        with TestClient(create_app(settings), base_url="http://localhost") as other:
            login(other, info)

            def reduce() -> int:
                barrier.wait(timeout=10)
                return int(
                    other.patch(path, headers=csrf(other), json={"amount": "100.00"}).status_code
                )

            with ThreadPoolExecutor(max_workers=2) as pool:
                first = pool.submit(assign)
                second = pool.submit(reduce)
                assert sorted([first.result(), second.result()]) == [200, 409]
        client.put(f"{path}/allocations", headers=csrf(client), json=allocations((target, "25.00")))
        before = client.get(f"{case}/payments").json()
        with owner.begin() as db:
            db.execute(
                text("""
                CREATE FUNCTION atlas.reject_test_allocations() RETURNS trigger
                LANGUAGE plpgsql AS $$
                BEGIN RAISE EXCEPTION 'synthetic rollback'; END $$;
                CREATE TRIGGER reject_test_allocations BEFORE INSERT ON atlas.casework_allocations
                FOR EACH STATEMENT EXECUTE FUNCTION atlas.reject_test_allocations()
            """)
            )
        try:
            failed = client.put(
                f"{path}/allocations", headers=csrf(client), json=allocations((target, "100.00"))
            )
            assert failed.status_code == 503 and "synthetic rollback" not in failed.text
            assert client.get(f"{case}/payments").json() == before
            with owner.connect() as db:
                assert (
                    db.execute(
                        text("""
                    SELECT outcome FROM atlas.audit_events WHERE request_id=:id
                      AND action='allocation.replace'
                """),
                        {"id": failed.headers["x-request-id"]},
                    ).scalar_one()
                    == "failure"
                )
        finally:
            with owner.begin() as db:
                db.execute(
                    text("""
                    DROP TRIGGER reject_test_allocations ON atlas.casework_allocations;
                    DROP FUNCTION atlas.reject_test_allocations()
                """)
                )
        with owner.begin() as db:
            with pytest.raises(DBAPIError), db.begin_nested():
                db.execute(
                    text("""
                    INSERT INTO atlas.casework_allocations(case_id,payment_id,obligation_id,amount)
                    VALUES (:case,:payment,:obligation,25)
                """),
                    {"case": case_id, "payment": payment_id, "obligation": foreign},
                )

        app = create_engine(
            settings.database_url, pool_size=1, max_overflow=0, hide_parameters=True
        )
        try:
            for phase in ("actor", "absent"):
                with app.begin() as db:
                    current_pid = db.execute(text("SELECT pg_backend_pid()")).scalar_one()
                    if phase == "actor":
                        prior_pid = current_pid
                        db.execute(
                            text("SELECT set_config('app.user_id', :id, true)"), {"id": actor}
                        )
                        with pytest.raises(DBAPIError), db.begin_nested():
                            db.execute(text("DELETE FROM atlas.casework_allocations"))
                    else:
                        assert prior_pid == current_pid
                    for table in TABLES[1:]:
                        count = db.execute(
                            text(f"""
                            SELECT count(*) FROM atlas.casework_{table} WHERE case_id=:id
                        """),
                            {"id": case_id},
                        ).scalar_one()
                        assert count == (0 if phase == "absent" else 1)
        finally:
            app.dispose()
