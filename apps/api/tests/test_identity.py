import logging
import os
from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor
from secrets import token_urlsafe

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine, create_engine, text
from sqlalchemy.exc import DBAPIError

from themis.core.config import Settings
from themis.core.main import create_app
from themis.dike.identity.cli import administer, issue
from themis.dike.identity.security import token_digest

pytestmark = pytest.mark.skipif(
    not os.environ.get("DIKE_TEST_APP_PASSWORD"),
    reason="Run scripts/test-dike.ps1 against local test DB",
)
ORIGIN = {"Origin": "http://127.0.0.1:3000"}
ACCOUNT = "/v1/auth/me"
LOGIN = "/v1/auth/login"
ACCEPT = "/v1/auth/invitations/accept"
LOGOUT = "/v1/auth/logout"
AUDIT = "/v1/admin/audit-events"
SESSION = "themis_dev_session"
CSRF = "themis_dev_csrf"


@pytest.fixture(scope="module")
def owner() -> Iterator[Engine]:
    settings = Settings.load("themis_migrator")
    assert settings.mode == "dev"
    engine = create_engine(settings.database_url, hide_parameters=True)
    yield engine
    engine.dispose()


@pytest.fixture(scope="module")
def settings() -> Settings:
    return Settings.load(
        "themis_app",
        {
            "THEMIS_MODE": "dev",
            "DB_HOST": "db",
            "DB_PASSWORD": os.environ["DIKE_TEST_APP_PASSWORD"],
        },
    )


@pytest.fixture
def client(settings: Settings) -> Iterator[TestClient]:
    with TestClient(create_app(settings), base_url="http://localhost") as instance:
        yield instance


def invitation(owner: Engine, number: int, role: str = "worker") -> dict[str, str]:
    with owner.begin() as db:
        return issue(db, role, number)


def credentials(client: TestClient, info: dict[str, str]) -> None:
    assert client.post(ACCEPT, json={"token": info["token"]}, headers=ORIGIN).status_code == 201


def login(client: TestClient, info: dict[str, str]) -> None:
    result = client.post(
        LOGIN, json={"email": info["email"], "password": info["password"]}, headers=ORIGIN
    )
    assert result.status_code == 204
    cookies = result.headers.get_list("set-cookie")
    assert len(cookies) == 2
    assert any(value.startswith(f"{SESSION}=") and "HttpOnly" in value for value in cookies)
    assert any(value.startswith(f"{CSRF}=") and "HttpOnly" not in value for value in cookies)
    assert all("SameSite=lax" in value for value in cookies)


def test_single_use_and_synthetic_origin(owner: Engine, client: TestClient) -> None:
    info = invitation(owner, 901)
    assert client.post(ACCEPT, json={"token": info["token"]}).status_code == 403
    illegal = client.post(
        ACCEPT, json={"token": info["token"], "email": "outside@example.test"}, headers=ORIGIN
    )
    assert illegal.status_code == 422
    assert "outside" not in illegal.text and info["token"] not in illegal.text
    credentials(client, info)
    assert client.post(ACCEPT, json={"token": info["token"]}, headers=ORIGIN).status_code == 409
    with owner.connect() as db:
        assert db.execute(
            text("""
            SELECT intended_password_hash IS NULL AND consumed_at IS NOT NULL
              FROM atlas.identity_invitations WHERE token_hash=:digest
        """),
            {"digest": token_digest(info["token"])},
        ).scalar_one()


def test_expires_and_concurrent_invitation(owner: Engine, client: TestClient) -> None:
    expired = invitation(owner, 902)
    with owner.begin() as db:
        db.execute(
            text("""
            UPDATE atlas.identity_invitations SET expires_at=now()-interval '1 sec'
             WHERE token_hash=:digest
        """),
            {"digest": token_digest(expired["token"])},
        )
    assert client.post(ACCEPT, json={"token": expired["token"]}, headers=ORIGIN).status_code == 409
    info = invitation(owner, 903)

    def submit(_: int) -> int:
        return int(client.post(ACCEPT, json={"token": info["token"]}, headers=ORIGIN).status_code)

    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sorted(pool.map(submit, range(2))) == [201, 409]
    with owner.connect() as db:
        assert (
            db.execute(
                text("SELECT count(*) FROM atlas.identity_users WHERE email=:email"),
                {"email": info["email"]},
            ).scalar_one()
            == 1
        )


def test_login_wrong_inputs_and_logs(
    owner: Engine, client: TestClient, caplog: pytest.LogCaptureFixture
) -> None:
    info = invitation(owner, 904)
    wrong = token_urlsafe(24)
    credentials(client, info)
    caplog.set_level(logging.INFO)
    unknown = "unknown@example.test"
    for email, password in ((unknown, wrong), (info["email"], wrong)):
        result = client.post(LOGIN, json={"email": email, "password": password}, headers=ORIGIN)
        assert result.status_code == 401
        assert result.json()["type"].endswith(":unauthenticated")
        request_id = result.headers["x-request-id"]
        assert result.json()["request_id"] == request_id in caplog.text
    login(client, info)
    assert client.get(ACCOUNT).json()["email"] == info["email"]
    for secret in (*info.values(), wrong, unknown, client.cookies[SESSION], client.cookies[CSRF]):
        assert secret not in caplog.text
    with owner.connect() as db:
        assert db.execute(
            text("""
            SELECT bucket_key FROM atlas.identity_login_attempts WHERE bucket_key='unknown'
        """)
        ).first()
        assert not db.execute(
            text("""
            SELECT bucket_key FROM atlas.identity_login_attempts WHERE bucket_key=:unknown
        """),
            {"unknown": unknown},
        ).first()


def test_session_rotation_expiry_and_csrf(
    owner: Engine, client: TestClient, settings: Settings
) -> None:
    info = invitation(owner, 905)
    credentials(client, info)
    login(client, info)
    original = client.cookies[SESSION]
    old_csrf = client.cookies[CSRF]
    login(client, info)
    assert client.cookies[SESSION] != original
    with TestClient(create_app(settings), base_url="http://localhost") as replay:
        replay.cookies.set(SESSION, original)
        assert replay.get(ACCOUNT).status_code == 401
    live = client.cookies[SESSION]
    assert client.post(LOGOUT, headers=ORIGIN | {"X-CSRF-Token": old_csrf}).status_code == 403
    assert client.post(LOGOUT, headers={"X-CSRF-Token": client.cookies[CSRF]}).status_code == 403
    assert client.get(ACCOUNT).status_code == 200
    assert (
        client.post(LOGOUT, headers=ORIGIN | {"X-CSRF-Token": client.cookies[CSRF]}).status_code
        == 204
    )
    assert client.get(ACCOUNT, headers={"Cookie": f"{SESSION}={live}"}).status_code == 401

    for assignments in (
        "created_at=now()-interval '1 hour', last_seen_at=now()-interval '31 min'",
        "created_at=now()-interval '13 hours', expires_at=now()-interval '1 hour'",
    ):
        login(client, info)
        with owner.begin() as db:
            db.execute(
                text(f"UPDATE atlas.identity_sessions SET {assignments} WHERE token_hash=:id"),
                {"id": token_digest(client.cookies[SESSION])},
            )
        assert client.get(ACCOUNT).status_code == 401


def test_reissuing_revokes_credentials_and_sessions(owner: Engine, client: TestClient) -> None:
    info = invitation(owner, 909)
    credentials(client, info)
    login(client, info)
    with owner.begin() as db:
        updated = administer(db, "reissue", info["email"], None)
    assert client.get(ACCOUNT).status_code == 401
    assert (
        client.post(
            LOGIN, json={"email": info["email"], "password": info["password"]}, headers=ORIGIN
        ).status_code
        == 401
    )
    login(client, updated)


def test_method_route_authorization_and_audit(owner: Engine, client: TestClient) -> None:
    for method, path in (("GET", ACCOUNT), ("GET", AUDIT), ("POST", LOGOUT)):
        assert client.request(method, path, headers=ORIGIN).status_code == 401
    assert client.get(LOGIN).status_code == 405
    assert client.delete(ACCOUNT).status_code == 405
    assert client.get(f"{ACCOUNT}/00000000-0000-0000-0000-000000000000").status_code == 404
    worker = invitation(owner, 906)
    credentials(client, worker)
    login(client, worker)
    denied = client.get(AUDIT)
    assert denied.status_code == 403
    auditor = invitation(owner, 906, "auditor")
    credentials(client, auditor)
    login(client, auditor)
    response = client.get(AUDIT, params={"action": "audit.read", "page_size": 15})
    assert response.status_code == 200
    assert any(
        row["request_id"] == denied.headers["x-request-id"] and row["outcome"] == "denied"
        for row in response.json()["items"]
    )
    assert not any(secret in response.text for secret in (*worker.values(), *auditor.values()))
    with owner.begin() as db:
        administer(db, "revoke-role", auditor["email"], "auditor")
    assert client.get(AUDIT).status_code == 403


def test_audit_is_append_only_and_failed_write_rolls_back(
    owner: Engine,
    settings: Settings,
    client: TestClient,
) -> None:
    info = invitation(owner, 907)
    app_engine = create_engine(settings.database_url, hide_parameters=True)
    try:
        for statement in (
            "DELETE FROM atlas.audit_events",
            "TRUNCATE atlas.audit_events",
            "UPDATE atlas.audit_events SET outcome='success'",
        ):
            for engine in (owner, app_engine):
                with pytest.raises(DBAPIError), engine.begin() as db:
                    db.execute(text(statement))
        with owner.begin() as db:
            db.execute(text("REVOKE INSERT ON atlas.audit_events FROM themis_app"))
        try:
            response = client.post(ACCEPT, headers=ORIGIN, json={"token": info["token"]})
            assert response.status_code == 503
            assert "atlas" not in response.text
            with owner.connect() as db:
                assert (
                    db.execute(
                        text("""
                    SELECT count(*) FROM atlas.identity_users WHERE email=:email
                """),
                        {"email": info["email"]},
                    ).scalar_one()
                    == 0
                )
        finally:
            with owner.begin() as db:
                db.execute(text("GRANT INSERT ON atlas.audit_events TO themis_app"))
        credentials(client, info)
    finally:
        app_engine.dispose()


def test_login_limits_even_invalid_catalog_accounts(owner: Engine, client: TestClient) -> None:
    info = invitation(owner, 908)
    credentials(client, info)
    for _ in range(5):
        assert (
            client.post(
                LOGIN,
                headers=ORIGIN,
                json={
                    "email": info["email"],
                    "password": "invalid-test-password",
                },
            ).status_code
            == 401
        )
    exhausted = client.post(
        LOGIN,
        headers=ORIGIN,
        json={
            "email": info["email"],
            "password": info["password"],
        },
    )
    assert exhausted.status_code == 429
    assert int(exhausted.headers["retry-after"]) > 0


def test_directory_read_contract(client: TestClient) -> None:
    path = "/v1/companies"
    response = client.get(path, params={"tax_id": "SYN0000000001"})
    assert response.status_code == 200
    page = response.json()
    assert page["total"] == 1
    row = page["items"][0]
    assert row == {
        "id": "00000000-0000-4000-8000-000000000001",
        "tax_id": "SYN0000000001",
        "tax_id_kind": "synthetic",
        "legal_name": "EMPRESA SINTÉTICA 0000000001 S.A.",
        "sector_code": "manufacturing",
        "province": "Azuay",
        "tax_status": "active",
        "is_synthetic": True,
        "provenance": {
            "source_code": "SYN-DIRECTORY",
            "source_version": "1.0.0",
            "source_updated_at": "2026-12-13",
        },
    }
    assert client.get(f"{path}/{row['id']}").json() == row
    assert client.get(f"{path}/00000000-0000-0000-0000-000000000000").status_code == 404
    assert client.post(path, json={}).status_code == 405
    for params in (
        {"tax_id": "0000000000000"},
        {"q": " a "},
        {"tax_id": row["tax_id"], "q": "sintetica"},
        {"province": "other"},
        {"page_size": "51"},
        {"q": "abc\0"},
    ):
        assert client.get(path, params=params).status_code == 422
    assert client.get(path, params={"tax_id": "SYN9999999999"}).json()["items"] == []
    assert client.get(path, params={"q": "%%_"}).json()["items"] == []


def test_directory_normalization_filters_and_stable_pagination(client: TestClient) -> None:
    path = "/v1/companies"
    canonical = client.get(path, params={"q": "empresa SINTÉTICA", "page_size": 50}).json()
    normalized = client.get(path, params={"q": "  EMPRESA SINTE\u0301TICA  ", "page_size": 50})
    assert normalized.json() == canonical
    assert canonical["total"] == 36
    assert len({row["tax_id"] for row in canonical["items"]}) == 36
    filters = {
        "q": "sintetica",
        "sector_code": "services",
        "province": "Pichincha",
        "tax_status": "unknown",
        "page_size": "1",
    }
    first = client.get(path, params=filters).json()
    assert first["total"] == 1
    assert first["items"][0]["tax_id"] == "SYN0000000027"
    assert client.get(path, params=filters | {"page": "2"}).json()["items"] == []
    for index in range(3):
        page = client.get(path, params={"page_size": 12, "page": index + 1}).json()
        assert page["items"] == canonical["items"][index * 12 : (index + 1) * 12]


def test_directory_catalog_rejects_foreign_writes(owner: Engine, settings: Settings) -> None:
    for sql in (
        "INSERT INTO atlas.directory_companies (catalog_number) VALUES (37)",
        "INSERT INTO atlas.directory_companies (catalog_number) VALUES (1)",
        "UPDATE atlas.directory_companies SET legal_name='outside' WHERE catalog_number=1",
    ):
        with pytest.raises(DBAPIError), owner.begin() as db:
            db.execute(text(sql))
    app_engine = create_engine(settings.database_url, hide_parameters=True)
    try:
        with pytest.raises(DBAPIError), app_engine.begin() as db:
            db.execute(text("DELETE FROM atlas.directory_companies"))
    finally:
        app_engine.dispose()
