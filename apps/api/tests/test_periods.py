from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine, create_engine, text
from sqlalchemy.exc import DBAPIError
from test_casework import csrf, worker
from test_identity import client as client
from test_identity import owner as owner
from test_identity import pytestmark as pytestmark
from test_identity import settings as settings
from test_lifecycle import create_case, remove

from themis.core.config import Settings
from themis.core.main import create_app

TABLES = ("casework_work_periods", "casework_affiliation_periods")


@pytest.mark.parametrize("rls", [False, True])
def test_social_security_periods(
    owner: Engine, settings: Settings, client: TestClient, rls: bool
) -> None:
    worker(owner, client, 981 if rls else 983)
    actor_id = client.get("/v1/auth/me").json()["id"]
    case = create_case(client)
    other_case = create_case(client)
    root = f"/v1/cases/{case}"
    if rls:
        with owner.begin() as db:
            for table in TABLES:
                db.execute(text(f"ALTER TABLE atlas.{table} ENABLE ROW LEVEL SECURITY"))
                db.execute(text(f"ALTER TABLE atlas.{table} FORCE ROW LEVEL SECURITY"))
    app = create_engine(settings.database_url, pool_size=1, max_overflow=0, hide_parameters=True)
    try:
        with TestClient(create_app(settings), base_url="http://localhost") as other:
            worker(owner, other, 982 if rls else 984)
            for kind in ("work", "affiliation"):
                path = f"{root}/{kind}-periods"
                data = {"start_date": "2024-04-01", "end_date": "2024-10-01"}
                if kind == "affiliation":
                    data["declared_origin"] = "SYN-SELF-REPORT"
                assert client.get(path).json()["items"] == []
                created = client.post(path, json=data, headers=csrf(client))
                assert created.status_code == 201
                item = created.json()
                detail = f"{path}/{item['id']}"
                assert item["case_id"] == str(case) and item["revision"] == 1
                assert item["catalog_code"] == "SYN-CASEWORK-PERIODS"
                assert item["verification_level"] == "declared"
                if kind == "affiliation":
                    assert item["declared_origin"] == "SYN-SELF-REPORT"

                for invalid in (
                    {"start_date": "2023-12-31"},
                    {"verification_level": "official"},
                    {"start_date": "2024-10-01", "end_date": "2024-01-01"},
                    {"accredited_absence": True},
                    {"declared_origin": "unregistered"},
                ):
                    assert client.post(path, json=invalid, headers=csrf(client)).status_code == 422
                assert (
                    client.patch(
                        detail, json={"start_date": "2025-01-01"}, headers=csrf(client)
                    ).status_code
                    == 422
                )
                assert client.patch(detail, json={}).status_code == 403
                assert (
                    client.post(
                        path,
                        json=data,
                        headers=csrf(client)
                        | {
                            "Origin": "http://example.invalid",
                        },
                    ).status_code
                    == 403
                )
                corrected = client.patch(detail, json={"end_date": None}, headers=csrf(client))
                assert corrected.status_code == 200
                assert corrected.json()["revision"] == 2 and corrected.json()["end_date"] is None
                assert corrected.json()["created_at"] == item["created_at"]
                assert corrected.json()["updated_at"] >= item["updated_at"]
                assert client.get(path).json()["items"] == [corrected.json()]
                with owner.connect() as db:
                    assert db.execute(
                        text("""
                        SELECT action,outcome,target_id FROM atlas.audit_events
                        WHERE request_id=:id
                    """),
                        {"id": corrected.headers["x-request-id"]},
                    ).one() == (
                        "case.update",
                        "success",
                        case,
                    )
                    table = f"casework_{kind}_periods"
                    assert db.execute(
                        text(f"""
                        SELECT end_date::text FROM atlas.{table}
                        WHERE case_id=:case ORDER BY revision
                    """),
                        {"case": case},
                    ).scalars().all() == ["2024-10-01", None]
                for method, uri, body in (
                    ("GET", path, None),
                    ("POST", path, data),
                    ("PATCH", detail, {}),
                    ("DELETE", detail, None),
                ):
                    assert (
                        other.request(
                            method,
                            uri,
                            json=body,
                            headers=csrf(other)
                            | {
                                "Content-Type": "application/json",
                            },
                        ).status_code
                        == 404
                    )
                foreign = f"/v1/cases/{other_case}/{kind}-periods/"
                for period_id in (item["id"], str(uuid4())):
                    assert (
                        client.patch(
                            f"{foreign}{period_id}", json={}, headers=csrf(client)
                        ).status_code
                        == 404
                    )
                assert (
                    client.delete(
                        detail,
                        headers=csrf(client)
                        | {
                            "Content-Type": "application/json",
                        },
                    ).status_code
                    == 204
                )
                assert client.get(path).json()["items"] == []
                assert client.patch(detail, json={}, headers=csrf(client)).status_code == 404
        with app.begin() as db:
            pid = db.execute(text("SELECT pg_backend_pid()")).scalar_one()
            db.execute(text("SELECT set_config('app.user_id', :id, true)"), {"id": actor_id})
            for table in TABLES:
                count = db.execute(
                    text(f"SELECT count(*) FROM atlas.{table} WHERE case_id=:case"), {"case": case}
                ).scalar_one()
                assert count == 3
                with pytest.raises(DBAPIError), db.begin_nested():
                    db.execute(text(f"UPDATE atlas.{table} SET revision=99"))
        with app.connect() as db:
            assert db.execute(text("SELECT pg_backend_pid()")).scalar_one() == pid
            for table in TABLES:
                count = db.execute(
                    text(f"SELECT count(*) FROM atlas.{table} WHERE case_id=:case"), {"case": case}
                ).scalar_one()
                assert count == (0 if rls else 3)
        assert remove(client, root) == 204
        for kind in ("work", "affiliation"):
            assert client.get(f"{root}/{kind}-periods").status_code == 404
    finally:
        app.dispose()
        if rls:
            with owner.begin() as db:
                for table in TABLES:
                    db.execute(text(f"ALTER TABLE atlas.{table} NO FORCE ROW LEVEL SECURITY"))
                    db.execute(text(f"ALTER TABLE atlas.{table} DISABLE ROW LEVEL SECURITY"))


def test_common_daily_domain(owner: Engine, client: TestClient) -> None:
    """A-03: inclusive civil days in one synthetic domain shared with evidence."""
    worker(owner, client, 985)
    case = create_case(client)
    path = f"/v1/cases/{case}/work-periods"
    listing = client.get(path).json()
    assert (listing["date_min"], listing["date_max"]) == ("2024-01-01", "2025-12-31")
    assert "dates" not in listing
    for start, end in (("2025-01-01", "2025-03-31"), ("2025-04-01", "2025-06-30")):
        response = client.post(
            path, json={"start_date": start, "end_date": end}, headers=csrf(client)
        )
        assert response.status_code == 201, response.text
    items = client.get(path).json()["items"]
    # Consecutive, non-overlapping periods: the first ends the day before the second starts.
    assert [(i["start_date"], i["end_date"]) for i in items] == [
        ("2025-01-01", "2025-03-31"),
        ("2025-04-01", "2025-06-30"),
    ]
    for invalid in ("2026-01-01", "2023-12-31", "2025-1-5", "2025-02-30", "2025-01-01T00:00"):
        response = client.post(path, json={"start_date": invalid}, headers=csrf(client))
        assert response.status_code == 422, invalid
    assert client.post(path, json={"start_date": None}, headers=csrf(client)).status_code == 201
