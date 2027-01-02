"""Private research panel (053, ADR-0035, Proposed). Fabricated counts only.

The aggregate and export tests need no database. The panel tests run in scripts/test-dike.ps1
against the disposable domain A database at the code head (0013), with a fake scientific reader:
the panel never reads the scientific cluster here.
"""

from __future__ import annotations

import csv
import io
import os
import re
from collections.abc import Iterator
from datetime import date
from fractions import Fraction
from pathlib import Path
from typing import cast
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine, create_engine, text

from themis.core.config import Settings
from themis.research.domain.profile import REAL
from themis.research.monitor.aggregates import (
    GOAL,
    SUPPRESSED,
    Campaign,
    DailyTotals,
    Progress,
    Snapshot,
    digest,
    export_csv,
    progress,
    suppress,
    table,
)
from themis.research.monitor.postgres import MonitorReader, MonitorUnavailable
from themis.research.monitor.results import percent

PORT = 13270
SCRIPT = '<script src="/admin/static/panel.js">'
SECTIONS = (
    "/admin",
    "/admin/participacion",
    "/admin/resultados",
    "/admin/resultados?vista=tabla",
    "/admin/laboratorio",
    "/admin/calidad",
    "/admin/territorio",
    "/admin/organizaciones",
    "/admin/exportaciones",
    "/admin/informe",
    "/admin/retiros",
    "/admin/respaldos",
    "/admin/infraestructura",
    "/admin/auditoria",
)
ORIGIN = {"Origin": f"http://127.0.0.1:{PORT}"}
FORM = {"Content-Type": "application/x-www-form-urlencoded"}
SESSION, CSRF = "themis_admin_session", "themis_admin_csrf"


def snapshot(**overrides: object) -> Snapshot:
    values: dict[str, object] = {
        "profile": "real/production",
        "campaigns": (
            Campaign(
                "THM-CAMP-r1-a1b2c3d4",
                "open",
                date(2027, 1, 4),
                date(2027, 2, 28),
                None,
                ("THM-INSTR-S1-v1.0",),
            ),
        ),
        "counters": {"CNT-01": 140, "CNT-02": 120, "CNT-06": 104, "CNT-10": 3},
        "stored": 101,
        "with_organisation": 37,
        "organisations": 21,
        "withdrawals_pending": 2,
        "marginals": {
            "V02": {"01": 40, "17": 52, "09": 6, "multi_province": 3},
            "V18": {"SYN-V18-PRIV": 70, "SYN-V18-PUB": 31},
            "V03": {"act_g04": 60, "act_g07": 38, "NS": 2, "PNR": 1},
            "V20": {},
        },
    }
    values.update(overrides)
    return Snapshot(**values)  # type: ignore[arg-type]


def test_progress_counts_received_and_stored() -> None:
    total = progress(snapshot())
    assert total == Progress(104, 101, GOAL, 500)
    assert total.percent == 25
    assert progress(snapshot(stored=900)).percent == 100


def test_suppression_hides_small_cells_and_one_complement() -> None:
    assert suppress([("a", 40), ("b", 52)]) == [("a", "40"), ("b", "52")]
    # One small cell would be the total minus the others: the smallest visible one is hidden too.
    assert suppress([("a", 40), ("b", 52), ("c", 6)]) == [
        ("a", SUPPRESSED),
        ("b", "52"),
        ("c", SUPPRESSED),
    ]
    assert suppress([("a", 40), ("b", 3), ("c", 6)]) == [
        ("a", "40"),
        ("b", SUPPRESSED),
        ("c", SUPPRESSED),
    ]
    assert suppress([("a", 0), ("b", 12)]) == [("a", "0"), ("b", "12")]


def test_tables_group_the_states_of_an_item_and_name_the_categories() -> None:
    rows = table("V03", snapshot().marginals["V03"], {})
    assert rows[-1] == ("Sin respuesta, no sabe o no aplica", 3)
    assert rows[0] == ("Grupo 4 (CIIU G)", 60)
    assert table("V02", {"17": 5, "multi_province": 1}, {"17": "PICHINCHA"}) == [
        ("PICHINCHA", 5),
        ("Varias provincias", 1),
    ]


def test_export_holds_only_suppressed_aggregates() -> None:
    payload = export_csv(snapshot(), {"17": "PICHINCHA"}, date(2027, 1, 20))
    assert payload == export_csv(snapshot(), {"17": "PICHINCHA"}, date(2027, 1, 20))
    rows = list(csv.reader(io.StringIO(payload.decode("utf-8"))))
    cells = {(r[0], r[1]): r[2] for r in rows if len(r) == 3 and r[0] not in ("tabla", "THEMIS")}
    assert cells[("totales", "Recibidas")] == "104"
    assert cells[("Provincia del lugar de trabajo", "PICHINCHA")] == "52"
    assert cells[("Provincia del lugar de trabajo", "Varias provincias")] == SUPPRESSED
    for value in cells.values():
        assert value == SUPPRESSED or value == "0" or int(value) >= 10
    text_ = payload.decode("utf-8")
    for forbidden in ("ORG-", "THM-CAMP", "response", "K02", "@"):
        assert forbidden not in text_
    assert len(digest(payload)) == 64


def test_daily_totals_keep_one_cumulative_row_per_day(tmp_path: Path) -> None:
    daily = DailyTotals(tmp_path / "daily.json")
    assert daily.daily() == []
    daily.record(date(2027, 1, 4), Progress(10, 10, GOAL, 500))
    daily.record(date(2027, 1, 4), Progress(14, 13, GOAL, 500))
    daily.record(date(2027, 1, 5), Progress(30, 28, GOAL, 500))
    assert daily.daily() == [("2027-01-04", 14, 14), ("2027-01-05", 16, 30)]
    (tmp_path / "daily.json").write_text("not json", encoding="utf-8")
    assert daily.daily() == []


# --- Panel against the disposable domain A database ---------------------------------------

needs_db = pytest.mark.skipif(
    not os.environ.get("DIKE_TEST_APP_PASSWORD"),
    reason="Run scripts/test-dike.ps1 against local test DB",
)


class FakeReader:
    def __init__(self) -> None:
        self.down = False

    def snapshot(self) -> Snapshot:
        if self.down:
            raise MonitorUnavailable
        return snapshot()

    def available(self) -> bool:
        return not self.down

    def close(self) -> None:
        pass


@pytest.fixture(scope="module")
def owner() -> Iterator[Engine]:
    settings = Settings.load("themis_migrator")
    engine = create_engine(settings.database_url, hide_parameters=True)
    yield engine
    engine.dispose()


@pytest.fixture
def reader() -> FakeReader:
    return FakeReader()


@pytest.fixture
def client(tmp_path: Path, reader: FakeReader) -> Iterator[TestClient]:
    from themis.admin.app import create_app
    from themis.admin.settings import AdminSettings

    domain_a = Settings.load(
        "themis_app",
        {
            "THEMIS_MODE": "dev",
            "DB_HOST": "db",
            "DB_PASSWORD": os.environ["DIKE_TEST_APP_PASSWORD"],
        },
    )
    settings = AdminSettings(
        domain_a=domain_a,
        profile=REAL,
        research_password="unused",  # noqa: S106
        port=PORT,
        backups=tmp_path / "backups",
        journal=tmp_path / "journal.jsonl",
        state=tmp_path / "state",
        names=None,
        api_health="http://127.0.0.1:9/v1/health",
    )
    app = create_app(settings, cast(MonitorReader, reader))
    with TestClient(app, base_url=f"http://127.0.0.1:{PORT}", follow_redirects=False) as instance:
        yield instance


def account(owner: Engine, role: str, number: int) -> dict[str, str]:
    from themis.dike.identity import service
    from themis.dike.identity.cli import issue

    with owner.begin() as db:
        issued = issue(db, role, number)
        assert service.accept(db, issued["token"], uuid4()) is not None
    return issued


def sign_in(client: TestClient, info: dict[str, str], headers: dict[str, str] = ORIGIN) -> int:
    result = client.post(
        "/admin/acceso",
        content=f"email={info['email']}&password={info['password']}",
        headers={**FORM, **headers},
    )
    return int(result.status_code)


@needs_db
def test_panel_requires_the_research_admin_role(owner: Engine, client: TestClient) -> None:
    assert client.get("/admin").headers["location"] == "/admin/acceso"
    page = client.get("/admin/acceso")
    assert page.status_code == 200
    assert "default-src 'none'" in page.headers["content-security-policy"]
    assert page.headers["cache-control"] == "no-store"
    # 053-C: no-referrer made browsers send `Origin: null` on the sign-in form.
    assert page.headers["referrer-policy"] == "same-origin"
    worker = account(owner, "worker", 976)
    assert sign_in(client, worker) == 403
    # The session of an account without the role is revoked at once.
    with owner.begin() as db:
        open_sessions = db.execute(
            text("""
            SELECT count(*) FROM atlas.identity_sessions s JOIN atlas.identity_users u
              ON u.id = s.user_id WHERE u.email = :email AND s.revoked_at IS NULL
        """),
            {"email": worker["email"]},
        ).scalar_one()
    assert open_sessions == 0
    assert client.get("/admin").status_code == 303
    # Another host or origin is refused.
    admin = account(owner, "research_admin", 1)
    assert sign_in(client, admin, {"Origin": "https://themis.example.test"}) == 403
    # An opaque origin (`null`) stays refused: the fix is the policy, not a looser check.
    assert sign_in(client, admin, {"Origin": "null"}) == 403
    assert client.get("/admin/acceso", headers={"Host": "themis.example.test"}).status_code == 400


@needs_db
def test_panel_shows_aggregates_and_exports_with_audit(
    owner: Engine, client: TestClient, reader: FakeReader
) -> None:
    admin = account(owner, "research_admin", 2)
    assert sign_in(client, admin) == 303
    page = client.get("/admin")
    assert page.status_code == 200
    html = page.text
    for expected in (
        "Respuestas recibidas",
        "104",
        percent(Fraction(101, GOAL)),
        "Con organización confirmada",
        "THM-CAMP",
    ):
        assert expected in html
    assert re.findall(r"<script[^>]*>", html) == [SCRIPT] and "ORG-" not in html
    # 058: every section is a page of its own, behind the session and audited.
    for path in SECTIONS:
        section = client.get(path)
        assert section.status_code == 200, path
        assert re.findall(r"<script[^>]*>", section.text) == [SCRIPT], path
        assert "style=" not in section.text and "ORG-" not in section.text, path
        assert section.headers["cache-control"] == "no-store", path
    assert client.get("/admin/resultados?dimension=nada&vista=x").status_code == 200
    assert "Inicio de sesión" in client.get("/admin/auditoria?accion=auth.login").text
    dictionary = client.get("/admin/exportaciones/diccionario.csv")
    assert dictionary.status_code == 200 and dictionary.headers["x-sha256"]
    csrf = client.cookies.get(CSRF)
    assert csrf
    # Exports need the session's CSRF token and the panel's origin.
    refused = client.post("/admin/exportar", content="csrf=x", headers={**FORM, **ORIGIN})
    assert refused.status_code == 403
    exported = client.post("/admin/exportar", content=f"csrf={csrf}", headers={**FORM, **ORIGIN})
    assert exported.status_code == 200
    assert exported.headers["content-type"].startswith("text/csv")
    assert exported.headers["x-sha256"] == digest(exported.content)
    assert SUPPRESSED.encode() in exported.content
    with owner.begin() as db:
        outcomes = db.execute(
            text("""
            SELECT e.outcome, e.actor_role, e.target_type FROM atlas.audit_events e
              JOIN atlas.identity_users u ON u.id = e.actor_id
             WHERE u.email = :email AND e.action = 'research.export' ORDER BY e.id
        """),
            {"email": admin["email"]},
        ).all()
    assert [tuple(r) for r in outcomes] == [
        ("success", "research_admin", "research"),  # the dictionary
        ("denied", "research_admin", "research"),
        ("success", "research_admin", "research"),
    ]
    assert exported.headers["x-sha256"][:16] in client.get("/admin/exportaciones").text
    with owner.begin() as db:
        reads = db.execute(
            text("""
            SELECT count(*) FROM atlas.audit_events e
              JOIN atlas.identity_users u ON u.id = e.actor_id
             WHERE u.email = :email AND e.action = 'research.panel_read' AND e.outcome = 'success'
        """),
            {"email": admin["email"]},
        ).scalar_one()
    assert reads >= len(SECTIONS) + 3
    # The scientific cluster unavailable: the panel says so and exports nothing.
    reader.down = True
    assert client.get("/admin").status_code == 503
    down = client.post("/admin/exportar", content=f"csrf={csrf}", headers={**FORM, **ORIGIN})
    assert down.status_code == 503
    reader.down = False
    # Sign out revokes the session.
    out = client.post("/admin/salir", content=f"csrf={csrf}", headers={**FORM, **ORIGIN})
    assert out.status_code == 303
    client.cookies.clear()
    assert client.get("/admin").status_code == 303
    for path in (*SECTIONS, "/admin/exportaciones/diccionario.csv"):
        assert client.get(path).status_code == 303, path  # no session: sign in


@needs_db
def test_static_files_are_a_closed_list(client: TestClient) -> None:
    page = client.get("/admin/acceso")
    policy = page.headers["content-security-policy"]
    assert "script-src 'self'" in policy and "font-src 'self'" in policy
    assert "unsafe-inline" not in policy and "http" not in policy
    assert re.findall(r"<script[^>]*>", page.text) == [SCRIPT]
    assert 'autocomplete="current-password"' in page.text and "..And justice for all" in page.text
    script = client.get("/admin/static/panel.js")
    assert script.status_code == 200 and script.headers["content-type"].startswith(
        "text/javascript"
    )
    assert "fetch(" not in script.text and "XMLHttpRequest" not in script.text
    assert client.get("/admin/static/outfit-400.ttf").headers["content-type"] == "font/ttf"
    for path in ("/admin/static/..%2Fapp.py", "/admin/static/app.py", "/admin/static/"):
        assert client.get(path).status_code in (400, 404), path


@needs_db
def test_role_catalogue_admits_research_admin(owner: Engine) -> None:
    # The role exists at the head; the role CHECK of 0013 admits it and nothing more.
    with owner.begin() as db:
        definition = db.execute(
            text("""
            SELECT pg_get_constraintdef(oid) FROM pg_constraint
             WHERE conname = 'identity_user_roles_role_check'
        """)
        ).scalar_one()
    assert "research_admin" in definition
