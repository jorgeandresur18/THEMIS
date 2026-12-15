"""Exercise the actual same-origin web proxy and SSR with disposable dev and demo projects."""

import argparse
import json
import os
import shutil
import subprocess
from datetime import UTC, datetime, timedelta
from http.cookiejar import CookieJar
from pathlib import Path
from typing import Any
from urllib.error import HTTPError
from urllib.request import HTTPCookieProcessor, HTTPRedirectHandler, Request, build_opener
from uuid import uuid4

from lifecycle import Local

ROOT = Path(__file__).resolve().parents[1]

EVIDENCE_TABLES = (
    "scopes",
    "work_links",
    "sources",
    "assertions",
    "checks",
    "check_edges",
    "approvals",
)


def evidence_for_restore(local: Local, *cases: str) -> list[str]:
    """Create a complete witness through the separately granted disposable roles."""
    if "DIKE_TEST_EVIDENCE_PASSWORD" not in os.environ:
        return []
    code = """
from datetime import UTC, datetime, timedelta
from os import environ
from pathlib import Path
from sys import argv
from uuid import UUID, uuid4
import json

from sqlalchemy import create_engine, text
from themis.core.config import Settings
from themis.dike import evidence
from themis.dike.lifecycle.journal import Store

settings = Settings.load('themis_migrator')
owner = create_engine(settings.database_url, hide_parameters=True)
password = environ['DIKE_TEST_EVIDENCE_PASSWORD']
approver, operator = (
    create_engine(settings.database_url.set(username='themis_evidence_'+role,
                                           password=password+'-'+role), hide_parameters=True)
    for role in ('approver','operator')
)
store = Store(Path('/var/lib/themis-lifecycle'), settings.mode)
grants = []
for case in map(UUID, argv[1:]):
    with owner.begin() as db:
        db.execute(text("UPDATE atlas.casework_cases SET company_id = "
                        "(SELECT id FROM atlas.directory_companies WHERE catalog_number=1) "
                        "WHERE id=:case"), {'case': case})
        period = uuid4()
        db.execute(text("INSERT INTO atlas.casework_work_periods(case_id,id,revision,start_date) "
                        "VALUES (:case,:period,1,'2025-01-01')"), {'case': case, 'period': period})
    claim, source, check = (str(uuid4()) for _ in range(3))
    bounds = dict(start_min='2025-01-01',start_max='2025-01-01',
                  end_min='2025-01-20',end_max='2025-01-20')
    common = dict(scope='SYN-REL-A',revision=1)
    check_plan = dict(common, action='check', claim=claim, source=source, source_revision=1,
                      check=check, check_revision=1, result='pending',
                      mask_start='2025-01-01',mask_end='2025-01-20')
    for plan in (dict(common, action='link', period=str(period)),
                 dict(common, action='document', claim=claim, source=source,
                      polarity='affiliation_absent', **bounds),
                 check_plan,
                 dict(check_plan, check_revision=2, result='revoked', predecessors=[[check,1]])):
        permission = evidence.approve(approver, store, case, plan,
                                      datetime.now(UTC)+timedelta(minutes=10))
        assert permission and evidence.execute(operator, store, permission)=='applied'
    grants.append(str(permission))
print(json.dumps(grants))
"""
    result: list[str] = json.loads(
        local.compose(
            "run",
            "--rm",
            "--no-deps",
            "-T",
            "-e",
            "DIKE_TEST_EVIDENCE_PASSWORD",
            "migrate",
            "python",
            "-c",
            code,
            *cases,
        )
    )
    return result


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args: Any, **kwargs: Any) -> None:
        return None


ENV_FILES: dict[str, str] = {}


def issue(mode: str, project: str, role: str = "worker", number: str = "999") -> dict[str, str]:
    result = subprocess.run(
        [
            "docker",
            "compose",
            "--env-file",
            ENV_FILES.get(mode, f".env.{mode}"),
            "--project-name",
            project,
            "run",
            "--rm",
            "--no-deps",
            "migrate",
            "python",
            "-m",
            "themis.dike.identity.cli",
            "invite",
            "--number",
            number,
            "--role",
            role,
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode:
        raise RuntimeError(f"No se pudo emitir la invitación sintética en {mode}")
    return json.loads(result.stdout)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    for mode in ("dev", "demo"):
        parser.add_argument(f"--{mode}-project", required=True)
        parser.add_argument(f"--{mode}-port", required=True, type=int)
        parser.add_argument(f"--{mode}-env-file", default="")
    args = parser.parse_args()
    for mode in ("dev", "demo"):
        if getattr(args, f"{mode}_env_file"):
            ENV_FILES[mode] = getattr(args, f"{mode}_env_file")
    jar = CookieJar()
    opener = build_opener(NoRedirect(), HTTPCookieProcessor(jar))

    def request(
        base: str,
        route: str,
        method: str = "GET",
        payload: dict[str, str] | list[dict[str, str]] | bytes | None = None,
        extra: dict[str, str] | None = None,
    ) -> tuple[int, str, Any]:
        headers = {"Origin": base, **(extra or {})}
        body = None
        if isinstance(payload, bytes):
            body = payload
        elif payload is not None:
            headers["Content-Type"] = "application/json"
            body = json.dumps(payload).encode()
        req = Request(base + route, data=body, method=method, headers=headers)
        try:
            with opener.open(req, timeout=10) as response:
                return response.status, response.read().decode(), response.headers
        except HTTPError as error:
            return error.code, error.read().decode(), error.headers

    bases = {
        "dev": f"http://127.0.0.1:{args.dev_port}",
        "demo": f"http://127.0.0.1:{args.demo_port}",
    }
    tokens: dict[str, str] = {}
    catalogs: dict[str, Any] = {}
    dev_case = ""
    dev_credentials: dict[str, str] = {}
    for mode, base in bases.items():
        status, payload, _ = request(base, "/api/v1/companies?tax_id=SYN0000000001")
        assert status == 200
        catalogs[mode] = json.loads(payload)
        company = catalogs[mode]["items"][0]
        status, listing, _ = request(base, "/directory?q=sintetica")
        assert status == 200 and company["legal_name"] in listing
        status, empty, _ = request(base, "/directory?q=sin-coincidencia")
        assert status == 200 and "Sin coincidencias." in empty
        status, filtered, _ = request(
            base, "/directory?sector_code=services&province=Pichincha&tax_status=unknown"
        )
        assert status == 200
        assert "SYN0000000027" in filtered and company["legal_name"] not in filtered
        status, ficha, _ = request(base, f"/directory/{company['id']}")
        assert status == 200 and company["tax_id"] in ficha and "SYN-DIRECTORY" in ficha
        status, _, headers = request(base, "/workspace")
        assert status in (303, 307) and headers["Location"] == "/access"
        assert request(base, "/api/v1/cases")[0] == 401
        status, _, headers = request(base, "/workspace/cases")
        assert status in (303, 307) and headers["Location"] == "/access"
        data = issue(mode, getattr(args, f"{mode}_project"))
        assert (
            request(base, "/api/v1/auth/invitations/accept", "POST", {"token": data["token"]})[0]
            == 201
        )
        status, _, headers = request(
            base,
            "/api/v1/auth/login",
            "POST",
            {
                "email": data["email"],
                "password": data["password"],
            },
        )
        assert status == 204 and len(headers.get_all("Set-Cookie", [])) == 2
        assert headers["X-Request-ID"] and headers["Cache-Control"] == "no-store"
        status, html, headers = request(base, "/workspace")
        assert status == 200 and data["email"] in html and "no-store" in headers["Cache-Control"]
        assert request(base, "/api/v1/admin/audit-events")[0] == 403
        status, html, headers = request(base, "/workspace/cases")
        assert status == 200 and "Todavía no tienes expedientes" in html
        assert "no-store" in headers["Cache-Control"]
        if mode == "dev":
            dev_credentials = data
            csrf = next(cookie.value for cookie in jar if cookie.name == "themis_dev_csrf")
            headers = {"X-CSRF-Token": csrf}
            status, payload, _ = request(base, "/api/v1/cases", "POST", {}, headers)
            assert status == 201
            dev_case = json.loads(payload)["id"]
            status, payload, _ = request(
                base,
                f"/api/v1/cases/{dev_case}",
                "PATCH",
                {
                    "company_id": company["id"],
                    "start_date": "2024-07-01",
                    "declared_modality": "employment_contract",
                },
                headers,
            )
            assert status == 200 and json.loads(payload)["status"] == "recorded"
            status, html, headers = request(base, f"/workspace/cases/{dev_case}")
            assert status == 200 and "SYN-CASEWORK" in html and company["legal_name"] in html
            assert "no-store" in headers["Cache-Control"]
            assert request(base, f"/api/v1/cases/{dev_case}", "DELETE", {}, headers)[0] == 422
            assert request(base, f"/api/v1/cases/{dev_case}")[0] == 200
        else:
            assert dev_case and request(base, f"/api/v1/cases/{dev_case}")[0] == 404
            status, payload, _ = request(base, "/api/v1/cases")
            assert status == 200 and json.loads(payload)["total"] == 0
        status, listing, _ = request(base, "/directory")
        assert status == 200 and dev_case not in listing
        session_cookie = f"themis_{mode}_session"
        tokens[mode] = next(cookie.value for cookie in jar if cookie.name == session_cookie)

    assert catalogs["dev"] == catalogs["demo"]
    # The same loopback host shares a cookie jar across ports. Cookie names and stores isolate it.
    for mode, base in bases.items():
        assert request(base, "/api/v1/auth/me")[0] == 200
        other = "demo" if mode == "dev" else "dev"
        assert (
            request(
                base, "/api/v1/auth/me", extra={"Cookie": f"themis_{mode}_session={tokens[other]}"}
            )[0]
            == 401
        )
    for mode, base in bases.items():
        csrf = next(cookie.value for cookie in jar if cookie.name == f"themis_{mode}_csrf")
        assert request(base, "/api/v1/auth/logout", "POST", extra={"X-CSRF-Token": csrf})[0] == 204
        assert request(base, "/api/v1/auth/me")[0] == 401

    base = bases["demo"]
    admin = issue("demo", args.demo_project, "data_admin", "998")
    status, _, _ = request(
        base, "/api/v1/auth/invitations/accept", "POST", {"token": admin["token"]}
    )
    assert status == 201
    login = {"email": admin["email"], "password": admin["password"]}
    assert request(base, "/api/v1/auth/login", "POST", login)[0] == 204
    assert request(base, "/api/v1/cases")[0] == 403
    assert request(base, "/api/v1/admin/sources")[:2] == (200, "[]")
    status, html, _ = request(base, "/workspace/imports")
    assert status == 200 and "Fuentes e importaciones sintéticas" in html
    csrf = next(cookie.value for cookie in jar if cookie.name == "themis_demo_csrf")
    headers = {"X-CSRF-Token": csrf}
    status, payload, _ = request(
        base, "/api/v1/admin/sources", "POST", {"code": "SYN-DIRECTORY"}, headers
    )
    assert status == 200
    source = json.loads(payload)
    headers["Content-Type"] = "multipart/form-data; boundary=synthetic"
    csv = (
        "tax_id_kind,tax_id,legal_name,taxpayer_type,tax_status,"
        "sector_code,province,source_updated_at\n"
        "synthetic,SYN0000000001,EMPRESA SINTÉTICA 0000000001 S.A.,"
        "company,active,manufacturing,Azuay,2026-12-14\n"
    )
    for dry_run, expected in (("true", "previewed"), ("false", "committed")):
        parts = [
            f'--synthetic\r\nContent-Disposition: form-data; name="{name}"\r\n\r\n{value}\r\n'
            for name, value in (
                ("source_id", source["id"]),
                ("source_version", "1.0.1"),
                ("dry_run", dry_run),
            )
        ]
        parts.append(
            '--synthetic\r\nContent-Disposition: form-data; name="file"; '
            f'filename="synthetic.csv"\r\nContent-Type: text/csv\r\n\r\n{csv}\r\n'
        )
        form = ("".join(parts) + "--synthetic--\r\n").encode()
        status, payload, _ = request(base, "/api/v1/admin/imports", "POST", form, headers)
        assert status == 201
        batch = json.loads(payload)["import"]
        assert batch["status"] == expected
        assert request(base, f"/api/v1/admin/imports/{batch['id']}/errors")[0] == 200
        for mode, origin in bases.items():
            status, payload, _ = request(origin, "/api/v1/companies?tax_id=SYN0000000001")
            version = "1.0.1" if mode == "demo" and expected == "committed" else "1.0.0"
            assert status == 200
            assert json.loads(payload)["items"][0]["provenance"]["source_version"] == version

    base = bases["dev"]
    local = Local("dev", args.dev_project, ENV_FILES.get("dev", ""))
    assert args.dev_project.startswith("themis-dike-test-") and not local.storage.exists()
    try:
        login = {key: dev_credentials[key] for key in ("email", "password")}
        assert request(base, "/api/v1/auth/login", "POST", login)[0] == 204
        primary_token = next(cookie.value for cookie in jar if cookie.name == "themis_dev_session")
        primary_csrf = next(cookie.value for cookie in jar if cookie.name == "themis_dev_csrf")
        primary = {"Cookie": f"themis_dev_session={primary_token}", "X-CSRF-Token": primary_csrf}
        status, payload, _ = request(base, "/api/v1/cases", "POST", {}, primary)
        assert status == 201
        account_case = json.loads(payload)["id"]
        for case in (dev_case, account_case):
            path = f"/api/v1/cases/{case}"
            for collection in ("work-periods", "affiliation-periods"):
                status, body, _ = request(
                    base,
                    f"{path}/{collection}",
                    "POST",
                    {"start_date": "2024-04-01", "end_date": "2024-10-01"},
                    primary,
                )
                assert status == 201
                period = json.loads(body)["id"]
                status, body, _ = request(
                    base,
                    f"{path}/{collection}/{period}",
                    "PATCH",
                    {"end_date": "2025-01-01"},
                    primary,
                )
                assert status == 200 and json.loads(body)["revision"] == 2
                assert request(bases["demo"], f"{path}/{collection}")[0] == 403
                assert (
                    request(
                        bases["demo"],
                        f"{path}/{collection}",
                        extra={"Cookie": f"themis_demo_session={primary_token}"},
                    )[0]
                    == 401
                )
            status, payload, _ = request(
                base,
                f"{path}/obligations",
                "POST",
                {"amount": "500.00", "concept": "agreed_remuneration"},
                primary,
            )
            assert status == 201
            obligation_id = json.loads(payload)["id"]
            status, payload, _ = request(
                base,
                f"{path}/payments",
                "POST",
                {"amount": "150.00"},
                primary,
            )
            assert status == 201
            payment_id = json.loads(payload)["id"]
            status, payload, _ = request(
                base,
                f"{path}/payments/{payment_id}/allocations",
                "PUT",
                [{"obligation_id": obligation_id, "amount": "125.00"}],
                primary,
            )
            assert status == 200 and json.loads(payload)["unallocated_credit"] == "25.00"
            status, data, _ = request(base, f"/workspace/cases/{case}", extra=primary)
            assert status == 200 and "SYN-CASEWORK-FINANCE" in data and "25.00" in data
            assert "Seguridad social" in data and "SYN-CASEWORK-PERIODS" in data
        pending = issue("dev", args.dev_project, "worker", "996")
        survivor = issue("dev", args.dev_project, "worker", "997")
        assert (
            request(base, "/api/v1/auth/invitations/accept", "POST", {"token": survivor["token"]})[
                0
            ]
            == 201
        )
        survivor_login = {key: survivor[key] for key in ("email", "password")}
        assert request(base, "/api/v1/auth/login", "POST", survivor_login, {"Cookie": ""})[0] == 204
        survivor_token = next(cookie.value for cookie in jar if cookie.name == "themis_dev_session")
        surviving_session = {"Cookie": f"themis_dev_session={survivor_token}"}

        evidence_grants = evidence_for_restore(local, dev_case, account_case)
        backup = local.backup()
        assert request(base, "/api/v1/auth/me", extra=primary)[0] == 200
        assert request(base, "/api/v1/auth/me", extra=surviving_session)[0] == 200
        path = f"/api/v1/cases/{dev_case}"
        confirmation = {"confirm": "DELETE"}
        assert request(base, path, "DELETE", confirmation, primary)[0] == 204
        assert request(base, path, extra=primary)[0] == 404
        assert request(base, "/api/v1/auth/me", "DELETE", confirmation, primary)[0] == 204

        snapshot = local.backup_path(backup) / "snapshot.dump"
        original = snapshot.read_bytes()
        expired = local.backup_path(f"SYN-BACKUP-{uuid4().hex}")
        expired.mkdir()
        metadata = json.loads(snapshot.with_name("manifest.json").read_bytes())
        metadata["created_at"] = (datetime.now(UTC) - timedelta(days=31)).isoformat()
        (expired / "manifest.json").write_text(json.dumps(metadata), encoding="utf-8")
        (expired / "snapshot.dump").write_bytes(original)
        assert local.expire() == 1 and not expired.exists() and snapshot.exists()
        try:
            snapshot.write_bytes(original + b"invalid")
            try:
                local.restore(backup)
            except RuntimeError:
                assert request(base, "/api/v1/health")[0] == 503
            else:
                raise AssertionError("Se aceptó un respaldo corrupto")
        finally:
            snapshot.write_bytes(original)
        assert request(bases["demo"], "/api/v1/health")[0] == 200

        for after_purge in (False, True):
            if after_purge:
                code = """
from datetime import UTC, datetime
from sqlalchemy import create_engine, text
from sys import argv
from themis.core.config import Settings
from themis.dike.lifecycle.database import RETENTION, purge
engine = create_engine(Settings.load('themis_migrator').database_url, hide_parameters=True)
with engine.begin() as db:
    cases, users = purge(db, datetime.now(UTC)+RETENTION)
    assert cases >= 2 and users >= 1
    for table in ('obligations', 'payments', 'allocations', 'work_periods', 'affiliation_periods'):
        result = db.execute(
            text(f'SELECT count(*) FROM atlas.casework_{table} WHERE case_id IN (:a,:b)'),
            {'a': argv[1], 'b': argv[2]},
        )
        assert result.scalar_one() == 0
"""
                local.compose(
                    "run",
                    "--rm",
                    "--no-deps",
                    "-T",
                    "migrate",
                    "python",
                    "-c",
                    code,
                    dev_case,
                    account_case,
                )
                if evidence_grants:
                    cases = "','".join((dev_case, account_case))
                    for table in EVIDENCE_TABLES:
                        count = local.pg(
                            "psql",
                            "-Atc",
                            f"SELECT count(*) FROM atlas.evidence_{table} "
                            f"WHERE case_id IN ('{cases}')",
                        )
                        assert count.strip() == b"0"
            local.restore(backup)
            hidden = local.pg(
                "psql",
                "-Atc",
                "SELECT count(*) FROM atlas.casework_cases "
                f"WHERE id IN ('{dev_case}', '{account_case}') AND deleted_at IS NULL",
            )
            assert hidden.strip() == b"0"
            if evidence_grants:
                code = """
from os import environ
from pathlib import Path
from sys import argv
from uuid import UUID
from sqlalchemy import create_engine
from themis.core.config import Settings
from themis.dike import evidence
from themis.dike.lifecycle.journal import Store

s = Settings.load('themis_migrator')
engine = create_engine(s.database_url.set(username='themis_evidence_operator',
                       password=environ['DIKE_TEST_EVIDENCE_PASSWORD']+'-operator'),
                       hide_parameters=True)
store = Store(Path('/var/lib/themis-lifecycle'), s.mode)
for permission in map(UUID, argv[1:]):
    assert evidence.execute(engine, store, permission)=='denied'
"""
                local.compose(
                    "run",
                    "--rm",
                    "--no-deps",
                    "-T",
                    "-e",
                    "DIKE_TEST_EVIDENCE_PASSWORD",
                    "migrate",
                    "python",
                    "-c",
                    code,
                    *evidence_grants,
                )
            assert request(base, "/api/v1/auth/me", extra=primary)[0] == 401
            assert request(base, "/api/v1/auth/me", extra=surviving_session)[0] == 401
            assert request(base, "/api/v1/auth/login", "POST", login)[0] == 401
            assert (
                request(
                    base, "/api/v1/auth/invitations/accept", "POST", {"token": pending["token"]}
                )[0]
                == 409
            )
            assert request(base, "/api/v1/auth/login", "POST", survivor_login)[0] == 204
            for case in (dev_case, account_case):
                assert request(base, f"/api/v1/cases/{case}")[0] == 404
                assert request(base, f"/api/v1/cases/{case}/obligations")[0] == 404
                assert request(base, f"/api/v1/cases/{case}/payments")[0] == 404
                assert request(base, f"/api/v1/cases/{case}/work-periods")[0] == 404
                assert request(base, f"/api/v1/cases/{case}/affiliation-periods")[0] == 404
        print(
            "Respaldo anterior restaurado antes y después de purga sintética; sesiones revocadas."
        )
        if evidence_grants:
            print("Evidencias internas: purga de siete tablas; reintentos denegados al restaurar.")
    finally:
        if local.storage.exists():
            shutil.rmtree(local.storage)
    print("Identidad HTTP/SSR verificada; cookies, sesiones y cierre aislados entre dev/demo.")
    print("Directorio HTTP/SSR y confirmación HERMES verificados; aislamiento entre perfiles.")
    print("Expedientes HTTP/SSR verificados: sesión, edición, rol y aislamiento dev/demo.")


if __name__ == "__main__":
    main()
