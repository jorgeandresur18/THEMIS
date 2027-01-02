"""Microdata of the private panel (057, ADR-0036). Fabricated records only.

- Compatibility with consent P-v1.0, checked against the frozen sheet and the function of r0013.
- CSV, dictionary and view: no key, organisation reference, campaign or time; states kept.
- Settings: the view stays closed without its secret and listed accounts.
- Routes (with the disposable domain A database, scripts/test-dike.ps1): only a listed account
  sees each response; any other account and a closed view answer 404; every access is audited.
The SQL side (privileges, access log, seal, obsolescence) runs on a disposable cluster in
scripts/research/check_postgres_extended.py and check_real_profile.ps1.
"""

from __future__ import annotations

import csv
import io
import os
import re
from collections.abc import Iterator
from datetime import UTC, datetime
from pathlib import Path
from typing import cast

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine, create_engine, text

from themis.admin import pages
from themis.admin.design import Shell
from themis.admin.settings import AdminSettings
from themis.research.domain.instrument import S1_V04_ITEMS
from themis.research.domain.inventory import R1_CONSENT_VERSION, REAL_CHECK_CONSENT_VERSION
from themis.research.microdata.dataset import (
    FORBIDDEN,
    INSTRUMENT_ORDER,
    META_COLUMNS,
    Names,
    Record,
    columns,
    csv_bytes,
    dictionary_bytes,
    view,
)
from themis.research.microdata.postgres import Export, MicrodataReader
from themis.research.monitor.aggregates import Snapshot

ROOT = Path(__file__).resolve().parents[3]
SQL = (
    Path(__file__).resolve().parents[1]
    / "research_migrations/versions/r0013_microdata/01_microdata.sql"
)
SHEET = ROOT / "apps/web/app/research-prototype/instrument.ts"
TEXT_VERSION = ROOT / "apps/web/app/research-prototype/text-version.ts"
P_V1_FINGERPRINT = "c4b8a26cba3952fcc1c7e0aee00f62d0b10131234f71290bfdf878ce6efe0fe4"

ANSWERS: dict[str, object] = {item.variable: "OM" for item in S1_V04_ITEMS}
ANSWERS.update(
    V17="fixed_site",
    V02="09",
    V16="0901",
    V05="no",
    V06a="yes",
    V06a_P="declared",
    V06b="after_start",
    V12="NA",
    V13=["ss_contribution", "other_explained"],
    V18="SYN-V18-PRIV",
    P18="derived",
)
RECORD = Record("0123456789abcdef", "THM-INSTR-S1-v1.0", R1_CONSENT_VERSION, ANSWERS)
NAMES = Names({"09": "GUAYAS"}, {"0901": "GUAYAQUIL"}, {"ciuo_22": "22 · Salud"})


# --- Consent P-v1.0 (checked before enabling the access) -------------------------------------


@pytest.mark.skipif(not SHEET.exists(), reason="web sources not mounted")
def test_the_frozen_sheet_allows_only_the_responsable_to_see_each_response() -> None:
    sheet = SHEET.read_text(encoding="utf-8")
    assert (
        "Solo el investigador responsable (Ing. Jorge Andrés Urgilés) puede ver las respuestas "
        "individuales." in sheet
    )
    assert "ninguna cuenta de análisis puede leerlo" in sheet
    assert "se eliminarán su respuesta y los datos no agrupados que salieron de ella" in sheet
    assert P_V1_FINGERPRINT in TEXT_VERSION.read_text(encoding="utf-8")


def test_the_database_serves_only_the_consents_reviewed_for_this_access() -> None:
    sql = SQL.read_text(encoding="utf-8")
    listed = re.search(r"consent_text_version IN \(([^)]*)\)", sql)
    assert listed is not None
    assert set(re.findall(r"'([^']+)'", listed.group(1))) == {
        R1_CONSENT_VERSION,
        REAL_CHECK_CONSENT_VERSION,
    }
    # No table privilege for the role; the organisation reference never leaves the function.
    assert "GRANT SELECT" not in sql and "GRANT INSERT" not in sql
    assert "- ARRAY['K01', 'K02', 'M02', 'organisation_ref']" in sql


# --- CSV, dictionary and view -----------------------------------------------------------------


def test_csv_has_the_instrument_columns_and_never_a_key_or_a_reference() -> None:
    leaked = {**ANSWERS, "organisation_ref": "ORG-" + "0" * 32, "K02": "x", "S0_OLD": "yes"}
    other = Record("fedcba9876543210", "THM-INSTR-S1-v1.0", R1_CONSENT_VERSION, leaked)
    payload = csv_bytes([other, RECORD])
    rows = list(csv.reader(io.StringIO(payload.decode("utf-8"))))
    header = rows[0]
    assert tuple(header) == (*META_COLUMNS, *INSTRUMENT_ORDER, "S0_OLD")
    assert not FORBIDDEN & set(header)
    assert "ORG-" not in payload.decode("utf-8")
    # Ordered by pseudonym, never by arrival.
    assert [r[0] for r in rows[1:]] == ["0123456789abcdef", "fedcba9876543210"]
    first = dict(zip(header, rows[1], strict=True))
    assert first["V13"] == "ss_contribution|other_explained"
    assert first["V12"] == "NA" and first["V09"] == "OM"  # states kept as states
    assert columns([RECORD])[: len(META_COLUMNS)] == META_COLUMNS


def test_dictionary_names_every_column_code_and_state() -> None:
    text_ = dictionary_bytes(NAMES).decode("utf-8")
    rows = list(csv.reader(io.StringIO(text_)))
    variables = {r[0] for r in rows[2:]}
    assert set(INSTRUMENT_ORDER) <= variables and set(META_COLUMNS) <= variables
    by = {(r[0], r[4]): r[5] for r in rows[2:]}
    assert by[("V02", "09")] == "GUAYAS" and by[("V16", "0901")] == "GUAYAQUIL"
    assert by[("V05", "NS")] == "No sé"
    assert by[("V06a_P", "declared")] == "Declarada por la persona"
    assert any(r[0] == "V13" and r[3].startswith("múltiple") for r in rows)
    assert "THM-CAMP" not in text_ and "ORG-" not in text_


def test_view_labels_answers_states_and_provenance() -> None:
    sections = view(RECORD, NAMES)
    answers = {a.code: a for _, items in sections for a in items}
    labels = [a.label for _, items in sections for a in items]
    assert "GUAYAS" in labels and "GUAYAQUIL" in labels
    assert answers["NA"].label.startswith("No aplica")
    assert "Declarada por la persona" in labels
    assert answers["OM"].label == "En blanco (presentada sin respuesta)"


SHELL = Shell("research_admin-001@example.test", "x", True, "Campaña", "ok", "2027-01-02 10:00")
SCRIPT = '<script src="/admin/static/panel.js">'


def test_pages_say_who_may_see_and_carry_no_inline_script() -> None:
    now = datetime(2027, 1, 2, 15, tzinfo=UTC)
    export = Export(7, now, "operator", 1, 0, "a" * 64, True)
    other = Record("fedcba9876543210", "THM-INSTR-S1-v1.0", R1_CONSENT_VERSION, ANSWERS)
    # 058: two panes, ordered by pseudonym whatever the order received.
    listing = pages.microdata(SHELL, records=[other, RECORD], query="", page_number=1)
    one = pages.microdata(
        SHELL,
        records=[other, RECORD],
        query="",
        page_number=1,
        selected=RECORD,
        sections=view(RECORD, NAMES),
    )
    for html in (listing, one):
        assert re.findall(r"<script[^>]*>", html) == [SCRIPT] and "style=" not in html
        assert "Solo el investigador responsable" in html
        assert "ORG-" not in html and "THM-CAMP" not in html
    assert 'href="/admin/microdatos/0123456789abcdef"' in listing
    assert listing.index("0123456789abcdef") < listing.index("fedcba9876543210")
    assert 'aria-current="page"' in one and "GUAYAS" in one
    assert 'href="/admin/microdatos/fedcba9876543210">Siguiente' in one
    # Search by pseudonym prefix only; anything else is ignored.
    found = pages.microdata(SHELL, records=[other, RECORD], query="fedc", page_number=1)
    assert "fedcba9876543210" in found and "0123456789abcdef" not in found
    # The sealed exports and the SSH procedure live on the exports page.
    snap = Snapshot("real/production", (), {}, 0, 0, 0, 0)
    exported = pages.exports(SHELL, snap, [], [export])
    assert "Obsoleta" in exported and "up.sh microdata-export" in exported
    closed = pages.exports(SHELL, snap, [], None)
    assert "up.sh microdata-export" not in closed and "no está habilitada" in closed


# --- Settings ----------------------------------------------------------------------------------


def _env(**extra: str) -> dict[str, str]:
    return {
        "THEMIS_MODE": "dev",
        "DB_HOST": "db",
        "DB_PASSWORD": "x",
        "RESEARCH_ADMIN_MODE": "real_check",
        "RESEARCH_DB_MONITOR_PASSWORD": "m",
        **extra,
    }


def test_the_view_is_closed_without_its_secret_and_listed_accounts() -> None:
    assert not AdminSettings.load(_env()).microdata
    assert not AdminSettings.load(
        _env(
            RESEARCH_DB_MICRODATA_PASSWORD="none",
            THEMIS_ADMIN_MICRODATA_ACCOUNTS="research_admin-001",
        )
    ).microdata
    assert not AdminSettings.load(_env(RESEARCH_DB_MICRODATA_PASSWORD="s")).microdata
    opened = AdminSettings.load(
        _env(
            RESEARCH_DB_MICRODATA_PASSWORD="s", THEMIS_ADMIN_MICRODATA_ACCOUNTS="research_admin-001"
        )
    )
    assert opened.microdata and opened.microdata_accounts == {"research_admin-001"}
    with pytest.raises(ValueError):
        AdminSettings.load(_env(THEMIS_ADMIN_MICRODATA_ACCOUNTS="someone@example.test"))


# --- Routes (disposable domain A database) ----------------------------------------------------

needs_db = pytest.mark.skipif(
    not os.environ.get("DIKE_TEST_APP_PASSWORD"),
    reason="Run scripts/test-dike.ps1 against local test DB",
)


class FakeMicrodata:
    def __init__(self) -> None:
        self.reads: list[tuple[str, str]] = []

    def responses(self, account: str) -> list[Record]:
        self.reads.append((account, "list"))
        return [RECORD]

    def response(self, account: str, pseudonym: str) -> Record | None:
        self.reads.append((account, pseudonym))
        return RECORD if pseudonym == RECORD.pseudonym else None

    def exports(self) -> list[Export]:
        return []

    def close(self) -> None:
        pass


@pytest.fixture
def microdata() -> FakeMicrodata:
    return FakeMicrodata()


def _client(
    tmp_path: Path, microdata: FakeMicrodata | None, accounts: frozenset[str]
) -> TestClient:
    from test_research_admin import PORT, FakeReader

    from themis.admin.app import create_app
    from themis.core.config import Settings
    from themis.research.domain.profile import REAL
    from themis.research.monitor.postgres import MonitorReader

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
        microdata_password="unused" if microdata is not None else None,  # noqa: S106
        microdata_accounts=accounts,
    )
    app = create_app(settings, cast(MonitorReader, FakeReader()), cast(MicrodataReader, microdata))
    return TestClient(app, base_url=f"http://127.0.0.1:{PORT}", follow_redirects=False)


@pytest.fixture(scope="module")
def owner() -> Iterator[Engine]:
    from themis.core.config import Settings

    engine = create_engine(Settings.load("themis_migrator").database_url, hide_parameters=True)
    yield engine
    engine.dispose()


@needs_db
def test_only_a_listed_account_sees_each_response(
    tmp_path: Path, owner: Engine, microdata: FakeMicrodata
) -> None:
    from test_research_admin import account, sign_in

    listed, other = account(owner, "research_admin", 3), account(owner, "research_admin", 4)
    with _client(tmp_path, microdata, frozenset({"research_admin-003"})) as client:
        assert client.get("/admin/microdatos").status_code == 303  # no session: sign in
        assert sign_in(client, other) == 303
        assert "/admin/microdatos" not in client.get("/admin").text
        assert client.get("/admin/microdatos").status_code == 404
        assert client.get(f"/admin/microdatos/{RECORD.pseudonym}").status_code == 404
        client.cookies.clear()
        assert sign_in(client, listed) == 303
        assert 'href="/admin/microdatos"' in client.get("/admin").text
        listing = client.get("/admin/microdatos")
        assert listing.status_code == 200 and RECORD.pseudonym in listing.text
        one = client.get(f"/admin/microdatos/{RECORD.pseudonym}")
        assert one.status_code == 200 and "GUAYAS" not in one.text  # names not mounted
        assert client.get("/admin/microdatos/ffffffffffffffff").status_code == 404
        assert client.get("/admin/microdatos/not-a-pseudonym").status_code == 404
        # 058: the exports page shows the sealed exports only to the listed account.
        assert "up.sh microdata-export" in client.get("/admin/exportaciones").text
    # 058: the detail also reads the list (both reads are logged by r0013) for prev/next.
    assert microdata.reads == [
        ("research_admin-003", "list"),
        ("research_admin-003", RECORD.pseudonym),
        ("research_admin-003", "list"),
        ("research_admin-003", "ffffffffffffffff"),
    ]
    with owner.begin() as db:
        outcomes = db.execute(
            text("""
            SELECT u.email, e.outcome FROM atlas.audit_events e
              JOIN atlas.identity_users u ON u.id = e.actor_id
             WHERE u.email IN (:a, :b) AND e.action = 'research.panel_read' ORDER BY e.id
        """),
            {"a": listed["email"], "b": other["email"]},
        ).all()
    assert (other["email"], "denied") in [tuple(r) for r in outcomes]
    assert [tuple(r) for r in outcomes].count((listed["email"], "success")) >= 3


@needs_db
def test_a_closed_view_answers_404_even_to_a_listed_account(tmp_path: Path, owner: Engine) -> None:
    from test_research_admin import account, sign_in

    listed = account(owner, "research_admin", 5)
    with _client(tmp_path, None, frozenset({"research_admin-005"})) as client:
        assert sign_in(client, listed) == 303
        assert client.get("/admin/microdatos").status_code == 404
        assert "/admin/microdatos" not in client.get("/admin").text


# --- 059: «Organización vinculada» in the responsable's view --------------------------------


def test_the_frozen_sheet_keeps_the_organisation_apart_and_never_its_name_or_ruc() -> None:
    # The block of name, RUC, province and profile link rests on these sentences of P-v1.0.
    sheet = SHEET.read_text(encoding="utf-8")
    assert "THEMIS no guarda ni el RUC ni el nombre" in sheet
    assert "se guarda aparte de sus respuestas y ninguna cuenta de análisis puede leerlo" in sheet
    assert "exige la clave secreta, que custodia solo el investigador responsable" in sheet


@pytest.mark.parametrize(
    ("v18", "p18", "state", "text"),
    [
        ("SYN-V18-PRIV", "derived", "linked", "Organización elegida en el listado"),
        ("SYN-V18-PNAT", "declared", "none", "persona particular"),
        ("SYN-V18-PUB", "declared", "none", "No la identificó en el listado"),
        ("NS", "unknown", "none", "No sabe"),
        ("PNR", "unknown", "none", "Prefirió no decir"),
        ("OM", "unknown", "none", "No respondió"),
        ("AB", "unknown", "none", "No llegó"),
        (None, None, "none", "No respondió"),
    ],
)
def test_link_state_follows_v18_and_p18_only(
    v18: str | None, p18: str | None, state: str, text: str
) -> None:
    found = pages.link_state({"V18": v18, "P18": p18})
    assert found[0] == state and text in found[1]


def test_the_view_shows_the_linked_organisation_without_name_ruc_or_reference() -> None:
    linked = dict(ANSWERS, V20="act_g04", PAR="derived")
    one = pages.microdata(
        SHELL,
        records=[Record(RECORD.pseudonym, RECORD.instrument, RECORD.consent, linked)],
        query="",
        page_number=1,
        selected=Record(RECORD.pseudonym, RECORD.instrument, RECORD.consent, linked),
        sections=view(RECORD, NAMES),
    )
    assert "Organización vinculada" in one and "Vinculada" in one
    assert "Empresa o sociedad privada" in one and "Comercio o reparación de vehículos" in one
    for field in ("Nombre o razón social", "RUC", "Provincia de la organización", "Ficha"):
        assert field in one
    assert one.count("Bloqueado (ADR-0031 D31-05") == 4
    assert "ORG-" not in one and not re.search(r"\b\d{13}\b", one) and "/directorio" not in one
    unlinked = dict(ANSWERS, V18="SYN-V18-PNAT", P18="declared")
    other = Record(RECORD.pseudonym, RECORD.instrument, RECORD.consent, unlinked)
    none = pages.microdata(
        SHELL, records=[other], query="", page_number=1, selected=other, sections=view(other, NAMES)
    )
    assert "Sin organización vinculada." in none and "Bloqueado" not in none
