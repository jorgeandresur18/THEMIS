from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import cast
from uuid import UUID, uuid4

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import Engine, text
from test_casework import CASES, csrf, worker
from test_identity import ACCEPT, LOGIN, ORIGIN, SESSION, invitation
from test_identity import client as client
from test_identity import owner as owner
from test_identity import pytestmark as pytestmark
from test_identity import settings as settings

from themis.core.config import Settings
from themis.core.main import create_app
from themis.dike.lifecycle.database import RETENTION, checkpoint, exact, purge
from themis.dike.lifecycle.journal import Store, Unavailable
from themis.dike.lifecycle.operator import recover

CONFIRM = {"confirm": "DELETE"}


def create_case(client: TestClient) -> UUID:
    response = client.post(CASES, json={}, headers=csrf(client))
    assert response.status_code == 201
    return UUID(response.json()["id"])


def remove(client: TestClient, path: str) -> int:
    return int(client.request("DELETE", path, headers=csrf(client), json=CONFIRM).status_code)


@pytest.mark.parametrize("rls", [False, True])
def test_deletions(
    owner: Engine,
    settings: Settings,
    client: TestClient,
    rls: bool,
    caplog: pytest.LogCaptureFixture,
) -> None:
    number = 962 if rls else 960
    actor = worker(owner, client, number)
    store: Store = cast(FastAPI, client.app).state.lifecycle_store
    if rls:
        with owner.begin() as db:
            db.execute(
                text("""
                ALTER TABLE atlas.casework_cases ENABLE ROW LEVEL SECURITY;
                ALTER TABLE atlas.casework_cases FORCE ROW LEVEL SECURITY
            """)
            )
    try:
        case_id = create_case(client)
        path = f"{CASES}/{case_id}"
        caplog.set_level("INFO", logger="themis.core.main")
        assert client.request("DELETE", path, headers=ORIGIN, json=CONFIRM).status_code == 403
        assert client.request("DELETE", path, headers=csrf(client), json={}).status_code == 422
        before = len(store.read().entries)
        with TestClient(create_app(settings), base_url="http://localhost") as other:
            worker(owner, other, number + 1)
            assert remove(other, path) == remove(other, f"{CASES}/{uuid4()}") == 404
        with ThreadPoolExecutor(max_workers=2) as pool:
            assert sorted(pool.map(lambda _: remove(client, path), range(2))) == [204, 404]
        assert remove(client, path) == client.get(path).status_code == 404
        assert len(store.read().entries) == before + 1
        owned = create_case(client)
        with owner.connect() as db:
            live = db.execute(
                text("""
                SELECT count(*) FROM atlas.identity_sessions
                WHERE user_id=:id AND revoked_at IS NULL
            """),
                {"id": actor},
            ).scalar_one()
            assert live == 1
        prior = client.cookies[SESSION]
        assert remove(client, "/v1/auth/me") == 204
        assert (
            client.get("/v1/auth/me", headers={"Cookie": f"{SESSION}={prior}"}).status_code == 401
        )
        assert client.get(CASES).status_code == 401
        journal = store.read()
        assert len(journal.entries) == before + 2
        account = journal.entries[-1]
        assert account.kind == "user" and account.target == actor
        with owner.begin() as db:
            assert checkpoint(db) == exact(journal)
            assert (
                db.execute(
                    text("""
                SELECT deleted_at FROM atlas.casework_cases WHERE id=:id
            """),
                    {"id": owned},
                ).scalar_one()
                == account.requested_at
            )
            assert (
                db.execute(
                    text("""
                SELECT count(*) FROM atlas.identity_sessions
                WHERE user_id=:id AND revoked_at IS NULL
            """),
                    {"id": actor},
                ).scalar_one()
                == 0
            )
            purge(db, account.requested_at + RETENTION - timedelta(seconds=1))
            assert (
                db.execute(
                    text("SELECT status FROM atlas.identity_users WHERE id=:id"), {"id": actor}
                ).scalar_one()
                == "deleted"
            )
            purge(db, account.requested_at + RETENTION)
            assert (
                db.execute(
                    text("SELECT id FROM atlas.identity_users WHERE id=:id"), {"id": actor}
                ).first()
                is None
            )
            assert (
                db.execute(
                    text("SELECT id FROM atlas.casework_cases WHERE id=:id"), {"id": owned}
                ).first()
                is None
            )
        application_log = "\n".join(
            r.getMessage() for r in caplog.records if r.name == "themis.core.main"
        )
        assert "/v1/cases/{case_id}" in application_log
        assert str(case_id) not in application_log and prior not in application_log
        assert "example.test" not in store.file.read_text()
    finally:
        if rls:
            with owner.begin() as db:
                db.execute(
                    text("""
                    ALTER TABLE atlas.casework_cases NO FORCE ROW LEVEL SECURITY;
                    ALTER TABLE atlas.casework_cases DISABLE ROW LEVEL SECURITY
                """)
                )


def test_journal_failures_and_reconciliation(
    owner: Engine,
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    worker(owner, client, 965)
    store: Store = cast(FastAPI, client.app).state.lifecycle_store
    case_id = create_case(client)
    path = f"{CASES}/{case_id}"
    before = store.read()

    def fail(_journal: object) -> None:
        raise Unavailable

    with monkeypatch.context() as patch:
        patch.setattr(store, "write", fail)
        assert remove(client, path) == 503
    assert store.read() == before and client.get(path).status_code == 200

    with owner.begin() as db:
        db.execute(
            text("""
            CREATE FUNCTION atlas.reject_test_deletion() RETURNS trigger LANGUAGE plpgsql AS $$
            BEGIN RAISE EXCEPTION 'synthetic only'; END $$;
            CREATE TRIGGER reject_test_deletion BEFORE UPDATE OF deleted_at ON atlas.casework_cases
            FOR EACH ROW EXECUTE FUNCTION atlas.reject_test_deletion()
        """)
        )
    try:
        assert remove(client, path) == 503
        assert store.read().entries[-1].target == case_id
        assert client.get(path).status_code == client.get("/v1/health").status_code == 503
        with owner.connect() as db:
            assert checkpoint(db) == exact(before)
    finally:
        with owner.begin() as db:
            db.execute(
                text("""
                DROP TRIGGER reject_test_deletion ON atlas.casework_cases;
                DROP FUNCTION atlas.reject_test_deletion()
            """)
            )
    with store.lock(exclusive=True):
        recover(owner, store)
    assert client.get(path).status_code == remove(client, path) == 404

    other = create_case(client)
    with store.lock(exclusive=True):
        journal = store.read()
        entry = store.append(journal, "case", other, datetime.now(UTC))
    assert client.get(f"{CASES}/{other}").status_code == 503
    with store.lock(exclusive=True):
        recover(owner, store)
        recover(owner, store)
    assert client.get(f"{CASES}/{other}").status_code == 404
    assert store.read().entries[-1] == entry

    # Simulate unavailable/corrupt/truncated storage; only the verified original may reopen it.
    original = store.file.read_bytes()
    try:
        store.file.unlink()
        assert client.get("/v1/auth/me").status_code == 503
        store.file.write_bytes(b"{")
        assert client.get("/v1/health").status_code == 503
        store.write(before)
        assert client.get("/v1/auth/me").status_code == 503
    finally:
        store.file.write_bytes(original)
    assert client.get("/v1/auth/me").status_code == 200
    journal = store.read()
    with store.lock(exclusive=True):
        store.write(journal.model_copy(update={"phase": "restore"}))
    try:
        assert client.get("/v1/health").status_code == 503
    finally:
        with store.lock(exclusive=True):
            store.write(journal)


def test_restored_session_and_invitation_revocation(
    owner: Engine,
    client: TestClient,
    tmp_path: Path,
) -> None:
    # The physical pg_dump/pg_restore round-trip also runs through the Compose smoke.
    from themis.dike.lifecycle.database import revoke_restored

    worker(owner, client, 966)
    pending = invitation(owner, 967)
    with owner.begin() as db:
        revoke_restored(db, datetime.now(UTC))
    assert client.get("/v1/auth/me").status_code == 401
    assert client.post(ACCEPT, json={"token": pending["token"]}, headers=ORIGIN).status_code == 409
    assert (
        client.post(
            LOGIN, json={"email": pending["email"], "password": pending["password"]}, headers=ORIGIN
        ).status_code
        == 401
    )
    store = Store(tmp_path, "demo")
    store.initialize()
    with pytest.raises(Unavailable):
        Store(tmp_path, "dev").read()
