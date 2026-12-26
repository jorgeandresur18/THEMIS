"""029 (ADR-0031): stable organisation reference and external DPA catalogue. Synthetic data only."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

import pytest
from test_research_form import CODE_KEY, KEY, FakeStorage, answers
from test_research_versions import full_inventory, resolver

from themis.research.admission.organisations import (
    company_ruc,
    load_members,
    organisation_ref,
)
from themis.research.admission.service import FormService
from themis.research.admission.settings import FormSettings
from themis.research.domain.catalog import CatalogError, catalog_from_dpa
from themis.research.domain.instrument import (
    CONSENT_VERSION,
    DPA_CATALOG_VERSION,
    S1_V02_INSTRUMENT_VERSION,
)

ORG_KEY = b"\x11" * 32
# Synthetic identifiers with the RUC shape: third digit 9 (company), 6 (public) and 0.
COMPANY, PUBLIC, PERSON_LIKE, OUTSIDE = (
    "1790000000001",
    "1760000000001",
    "1700000000001",
    ("0990000000001"),
)


def snapshot(tmp_path: Path, ids: list[str]) -> tuple[Path, str]:
    entries = [{"id": i, "name": f'SINTÉTICA "id":"{"9" * 13}" {n}'} for n, i in enumerate(ids)]
    document = {"entries": entries, "format": "UED-SEL v1"}
    # Compact and sorted, as HERMES writes the snapshot.
    payload = json.dumps(document, sort_keys=True, separators=(",", ":")).encode()
    path = tmp_path / "H11-UED-SEL-9.9.9.json"
    path.write_bytes(payload)
    return path, hashlib.sha256(payload).hexdigest()


def test_reference_is_keyed_stable_and_never_the_ruc() -> None:
    ref = organisation_ref(ORG_KEY, COMPANY)
    assert ref == organisation_ref(ORG_KEY, COMPANY)
    assert ref != organisation_ref(b"\x12" * 32, COMPANY)
    assert ref != organisation_ref(ORG_KEY, PUBLIC)
    assert ref.startswith("ORG-") and len(ref) == 36 and COMPANY not in ref
    with pytest.raises(ValueError):
        organisation_ref(b"short", COMPANY)


def test_membership_reads_only_entry_ids_and_checks_the_pin(tmp_path: Path) -> None:
    path, fingerprint = snapshot(tmp_path, [COMPANY, PUBLIC, PERSON_LIKE])
    members = load_members(path, fingerprint)
    # The quoted id inside a name is escaped JSON text, never an entry identifier.
    assert members == frozenset({COMPANY, PUBLIC, PERSON_LIKE})
    assert load_members(path, "0" * 64) is None
    assert load_members(tmp_path / "missing.json", fingerprint) is None


def test_only_company_members_are_accepted(tmp_path: Path) -> None:
    path, fingerprint = snapshot(tmp_path, [COMPANY, PUBLIC, PERSON_LIKE])
    members = load_members(path, fingerprint)
    assert members is not None
    assert company_ruc(COMPANY, members) == COMPANY
    assert company_ruc(PUBLIC, members) == PUBLIC
    assert company_ruc(PERSON_LIKE, members) is None  # member, but not a company RUC
    assert company_ruc(OUTSIDE, members) is None  # company shape, not in the pinned list
    for bad in (None, 1790000000001, "179000000000", "17900000000011", "SYN1790000000"):
        assert company_ruc(bad, members) is None


def dpa(units: list[dict[str, object]]) -> bytes:
    document = {"catalog": DPA_CATALOG_VERSION, "format": "THEMIS-DPA v1", "units": units}
    return json.dumps(document).encode()


def unit(code: str, level: str, parent: str | None, region: str | None) -> dict[str, object]:
    special = level == "special"
    return {
        "code": code,
        "level": level,
        "name": f"UNIDAD SINTÉTICA {code}",
        "parent": parent,
        "region": region,
        "selectable": not special,
        "type": "special" if special else "regular",
    }


SMALL = [
    unit("01", "province", None, "R2"),
    unit("0101", "canton", "01", None),
    unit("90", "special", None, None),
    unit("9006", "special", "90", None),
]


def test_dpa_catalogue_follows_the_territorial_rules() -> None:
    good = SMALL
    catalog = catalog_from_dpa(dpa(good), DPA_CATALOG_VERSION)
    assert catalog.is_canton_of("0101", "01") and catalog.is_special("9006")
    assert not catalog.is_regular_province("90")
    for broken in (
        [*good[:1], unit("0201", "canton", "02", None)],  # TC-03 orphan canton
        [unit("01", "province", None, None), good[1]],  # TC-07 province without a region
        [*good, {**unit("91", "special", None, None), "selectable": True}],  # TC-06
        [*good, {**unit("0102", "canton", "01", None), "parish": "x"}],  # TC-09
    ):
        with pytest.raises(CatalogError):
            catalog_from_dpa(dpa(broken), DPA_CATALOG_VERSION)
    with pytest.raises(CatalogError):
        catalog_from_dpa(dpa(good), "SYN-CAT-other")


def test_s1_v02_settings_need_the_key_and_the_folder() -> None:
    env = {
        "RESEARCH_FORM_MODE": "synthetic_test",
        "RESEARCH_DB_APP_PASSWORD": "synthetic",
        "RESEARCH_FORM_CAMPAIGN": "SYN-CAMP-form",
        "RESEARCH_FORM_CODE_SECRET": "5e" * 32,
        "RESEARCH_FORM_INSTRUMENT": S1_V02_INSTRUMENT_VERSION,
    }
    full = {**env, "RESEARCH_FORM_ORG_KEY": "6f" * 32, "RESEARCH_FORM_CATALOG_DIR": "/h11"}
    settings = FormSettings.load(full)
    assert settings is not None and settings.org_key == bytes.fromhex("6f" * 32)
    for missing in ("RESEARCH_FORM_ORG_KEY", "RESEARCH_FORM_CATALOG_DIR"):
        with pytest.raises(ValueError):
            FormSettings.load({k: v for k, v in full.items() if k != missing})
    with pytest.raises(ValueError):  # the key only goes with S1 v0.2
        FormSettings.load({**full, "RESEARCH_FORM_INSTRUMENT": "SYN-INSTR-S0-v0.2"})


def employer(route: str) -> dict[str, object]:
    row = answers()
    if route == "selected":
        row.update(V18="SYN-V18-PRIV", P18="derived", V20="act_g01", PAR="derived")
    else:
        row.update(V18="SYN-V18-PRIV", P18="declared", V20="NS", PAR="unknown")
    return row


@pytest.fixture
def service(tmp_path: Path) -> tuple[FormService, FakeStorage]:
    path, fingerprint = snapshot(tmp_path, [COMPANY, PERSON_LIKE])
    storage = FakeStorage()
    storage.pin = ("H11-UED-SEL-9.9.9", fingerprint)
    pinned, artifacts = full_inventory()
    rows = {a.code: a for a in artifacts if a.kind == "instrument" and not a.retired}
    form = FormService(
        storage,
        resolver(rows, pinned),
        "SYN-CAMP-form",
        code_key=CODE_KEY,
        instrument=S1_V02_INSTRUMENT_VERSION,
        catalogs={DPA_CATALOG_VERSION: catalog_from_dpa(dpa(SMALL), DPA_CATALOG_VERSION)},
        org_key=ORG_KEY,
        catalog_dir=path.parent,
    )
    return form, storage


def submit(form: FormService, row: dict[str, Any], organisation: str | None) -> str:
    return form.submit(
        key=KEY,
        consent_affirmed=True,
        consent_version=CONSENT_VERSION,
        instrument_version=S1_V02_INSTRUMENT_VERSION,
        answers=row,
        organisation=organisation,
    )[0]


def test_reference_only_with_the_selected_route(service: tuple[FormService, FakeStorage]) -> None:
    form, storage = service
    assert form.open()
    assert submit(form, employer("selected"), COMPANY) == "admitted"
    stored = storage.calls[-1]
    assert stored[0] == "admit" and stored[1].organisation_ref == organisation_ref(ORG_KEY, COMPANY)
    assert COMPANY not in json.dumps(stored[2]) and "organisation" not in (stored[2] or {})
    assert submit(form, employer("declared"), None) == "admitted"
    assert storage.calls[-1][1].organisation_ref is None
    for row, organisation in (
        (employer("selected"), None),  # selected without its organisation
        (employer("selected"), PERSON_LIKE),  # member, not a company RUC
        (employer("selected"), OUTSIDE),  # not in the pinned list
        (employer("declared"), COMPANY),  # another route never carries one
    ):
        assert submit(form, row, organisation) == "invalid"
        assert storage.calls[-1][0] == "reject_invalid"
        assert storage.calls[-1][1].organisation_ref is None


def test_s1_v02_fails_closed_without_the_pinned_list(tmp_path: Path) -> None:
    storage = FakeStorage()
    storage.pin = ("H11-UED-SEL-9.9.9", "0" * 64)
    pinned, artifacts = full_inventory()
    rows = {a.code: a for a in artifacts if a.kind == "instrument" and not a.retired}
    form = FormService(
        storage,
        resolver(rows, pinned),
        "SYN-CAMP-form",
        code_key=CODE_KEY,
        instrument=S1_V02_INSTRUMENT_VERSION,
        org_key=ORG_KEY,
        catalog_dir=tmp_path,
    )
    assert not form.open()
