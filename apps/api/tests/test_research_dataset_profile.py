"""Puerta B (ADR-0033, Proposed): dataset profiles in Python. Fabricated values only.

The database side (r0010) is checked on PostgreSQL by scripts/research/check_real_profile.ps1.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from themis.research.admission.settings import FormSettings, base_version
from themis.research.domain.instrument import (
    S1_V04_INSTRUMENT_VERSION,
    S1_V04_ITEMS,
    canonical_instrument_payload,
)
from themis.research.domain.inventory import (
    REAL_CHECK_CATALOG_VERSION,
    REAL_CHECK_CONSENT_VERSION,
    REAL_CHECK_DICTIONARY_VERSION,
    REAL_CHECK_INSTRUMENT_VERSION,
    inventory_for,
    real_check_inventory,
    retired_codes_for,
    retired_scientific_codes,
    scientific_inventory,
)
from themis.research.domain.profile import (
    PROFILES,
    REAL,
    REAL_CHECK,
    SYNTHETIC,
    profile_for_database,
    profile_for_mode,
)
from themis.research.domain.withdrawal_codes import canonical_code, derived_code, new_code
from themis.research.lifecycle.inventory_manifest import load_inventory_manifest

ROOT = Path(__file__).resolve().parents[3]
ENV = {
    "RESEARCH_DB_APP_PASSWORD": "fabricated",
    "RESEARCH_FORM_CODE_SECRET": "5e" * 32,
    "RESEARCH_FORM_ORG_KEY": "6f" * 32,
    "RESEARCH_FORM_CATALOG_DIR": "/h11",
}


def test_profiles_are_fixed_by_mode_and_database() -> None:
    assert [p.mode for p in PROFILES] == ["synthetic_test", "real_check", "real_r1"]
    for profile in PROFILES:
        assert profile_for_mode(profile.mode) is profile
        assert profile_for_database(profile.database) is profile
    assert profile_for_mode("real") is None and profile_for_mode(None) is None
    assert profile_for_database("themis_dev") is None
    assert not SYNTHETIC.real and REAL_CHECK.real and REAL.real


def test_migration_environment_repeats_the_databases() -> None:
    source = (ROOT / "apps" / "api" / "research_migrations" / "env.py").read_text("utf-8")
    for profile in PROFILES:
        assert f'"{profile.mode}": "{profile.database}",' in source


@pytest.mark.parametrize(
    ("value", "synthetic", "check", "real"),
    [
        ("SYN-CAMP-a", True, False, False),
        ("THM-CHECK-CAMP-a", False, True, False),
        ("THM-CAMP-a", False, False, True),
        # The fingerprint algorithms name a procedure, not data (D33-04).
        ("SYN-FP-2", True, True, True),
        ("SYN-FP-3", True, False, False),
        ("THM-", False, False, False),
        ("thm-CAMP-a", False, False, False),
        (7, False, False, False),
    ],
)
def test_codes_belong_to_one_profile(
    value: object, synthetic: bool, check: bool, real: bool
) -> None:
    assert (SYNTHETIC.is_code(value), REAL_CHECK.is_code(value), REAL.is_code(value)) == (
        synthetic,
        check,
        real,
    )


def test_campaign_codes_per_profile() -> None:
    assert SYNTHETIC.campaign.fullmatch("SYN-CAMP-x")
    assert REAL_CHECK.campaign.fullmatch("THM-CHECK-CAMP-x")
    assert REAL.campaign.fullmatch("THM-CAMP-x")
    assert not REAL.campaign.fullmatch("THM-CHECK-CAMP-x")
    assert not REAL_CHECK.campaign.fullmatch("SYN-CAMP-x")


def test_withdrawal_codes_never_cross_namespaces() -> None:
    key = bytes(range(32))
    synthetic = derived_code(key, "SYN-K02-" + "a" * 32)
    real = derived_code(key, "SYN-K02-" + "a" * 32, "THM")
    assert synthetic.startswith("SYN-RET-") and real.startswith("THM-RET-")
    # The synthetic derivation is unchanged byte for byte by the namespace parameter.
    assert synthetic == derived_code(key, "SYN-K02-" + "a" * 32, "SYN")
    assert synthetic[8:] != real[8:]
    assert canonical_code(real, "THM") == real and canonical_code(real) is None
    assert canonical_code(synthetic, "THM") is None
    assert canonical_code(real.lower().replace("-", " ")[8:], "THM") == real
    assert canonical_code(new_code("THM"), "THM") is not None
    with pytest.raises(ValueError):
        new_code("XYZ")


def test_inventories_per_profile() -> None:
    assert inventory_for(SYNTHETIC) == scientific_inventory()
    assert inventory_for(REAL_CHECK) == real_check_inventory()
    assert inventory_for(REAL) == ()  # empty until B-6: the real form cannot open
    assert retired_codes_for(SYNTHETIC) == retired_scientific_codes()
    assert retired_codes_for(REAL_CHECK) == () == retired_codes_for(REAL)
    for artifact in real_check_inventory():
        assert REAL_CHECK.is_code(artifact.code), artifact.code
        assert not REAL.is_code(artifact.code) or artifact.code.startswith("SYN-FP-")


def test_twin_reproduces_the_items_of_s1_v04() -> None:
    twin = {a.code: a for a in real_check_inventory()}[REAL_CHECK_INSTRUMENT_VERSION]
    assert twin.payload == canonical_instrument_payload(
        S1_V04_ITEMS,
        version=REAL_CHECK_INSTRUMENT_VERSION,
        catalog=REAL_CHECK_CATALOG_VERSION,
        dictionary=REAL_CHECK_DICTIONARY_VERSION,
        algorithm="SYN-FP-2",
    )
    assert twin.consents == (REAL_CHECK_CONSENT_VERSION,)
    assert base_version(REAL_CHECK_INSTRUMENT_VERSION) == S1_V04_INSTRUMENT_VERSION


def test_anchor_files_match_the_inventories() -> None:
    check = ROOT / "docs" / "HERMES-RESEARCH-ANCHORS-REAL-CHECK.json"
    pinned, artifacts = load_inventory_manifest(check, profile=REAL_CHECK)
    assert artifacts == real_check_inventory() and set(pinned) == {a.key for a in artifacts}
    with pytest.raises(ValueError):
        load_inventory_manifest(check, profile=SYNTHETIC)
    real = ROOT / "docs" / "HERMES-RESEARCH-ANCHORS-REAL.json"
    # Empty until B-6: the manifest itself is refused, so no real process can start.
    with pytest.raises(ValueError):
        load_inventory_manifest(real, profile=REAL)


def test_form_settings_per_profile() -> None:
    check = {
        **ENV,
        "RESEARCH_FORM_MODE": "real_check",
        "RESEARCH_FORM_CAMPAIGN": "THM-CHECK-CAMP-a",
        "RESEARCH_FORM_INSTRUMENT": REAL_CHECK_INSTRUMENT_VERSION,
    }
    settings = FormSettings.load(check)
    assert settings is not None and settings.profile is REAL_CHECK
    for broken in (
        {"RESEARCH_FORM_CAMPAIGN": "SYN-CAMP-a"},
        {"RESEARCH_FORM_CAMPAIGN": "THM-CAMP-a"},
        {"RESEARCH_FORM_INSTRUMENT": S1_V04_INSTRUMENT_VERSION},
        {"RESEARCH_FORM_INSTRUMENT": ""},
    ):
        with pytest.raises(ValueError):
            FormSettings.load({**check, **broken})
    # real_r1 has no frozen version until B-6: it cannot be configured.
    with pytest.raises(ValueError):
        FormSettings.load(
            {
                **check,
                "RESEARCH_FORM_MODE": "real_r1",
                "RESEARCH_FORM_CAMPAIGN": "THM-CAMP-a",
            }
        )
    # A synthetic form never serves the twin.
    with pytest.raises(ValueError):
        FormSettings.load(
            {
                **check,
                "RESEARCH_FORM_MODE": "synthetic_test",
                "RESEARCH_FORM_CAMPAIGN": "SYN-CAMP-a",
            }
        )
