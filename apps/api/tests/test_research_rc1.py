"""030 (ADR-0032): S1 v0.3 of THEMIS RC1. Synthetic data only.

Occupation (V21, CIUO 08 sub-major group), provenance of V06a (V06a_P: derived only from
V05 = yes) and the benefits V14_02 to V14_04, validated with the anchored version's own items.
"""

from __future__ import annotations

from dataclasses import replace

import pytest
from test_research_organisation import COMPANY, ORG_KEY, SMALL, dpa, service, snapshot  # noqa: F401
from test_research_versions import full_inventory

from themis.research.admission.organisations import organisation_ref
from themis.research.admission.service import FormService
from themis.research.domain.catalog import catalog_from_dpa
from themis.research.domain.instrument import (
    CONSENT_VERSION,
    DPA_CATALOG_VERSION,
    FP_V2,
    S1_V03_DICTIONARY_VERSION,
    S1_V03_INSTRUMENT_VERSION,
    S1_V03_ITEMS,
    S1_V03_PINNED_FINGERPRINT,
    V21_CODES,
    fingerprint_of,
)
from themis.research.domain.rules import (
    Rejection,
    UnsupportedInstrument,
    require_derivable,
    require_supported_items,
    validate_record,
)

ITEMS = {i.variable: i for i in S1_V03_ITEMS}
CATALOG = catalog_from_dpa(dpa(SMALL), DPA_CATALOG_VERSION)


def registry() -> dict[str, object]:
    from themis.research.domain.instrument import VersionEntry

    return {
        S1_V03_INSTRUMENT_VERSION: VersionEntry(
            S1_V03_INSTRUMENT_VERSION,
            frozenset({CONSENT_VERSION}),
            DPA_CATALOG_VERSION,
            S1_V03_PINNED_FINGERPRINT,
            FP_V2,
        )
    }


def row(**values: object) -> dict[str, object]:
    record: dict[str, object] = dict.fromkeys(ITEMS, "AB")
    record.update(
        K01="SYN-K01-x",
        K02="SYN-K02-x",
        M01a=S1_V03_INSTRUMENT_VERSION,
        M01b=CONSENT_VERSION,
        V16="SE",
        V06b="SE",
        V06c="SE",
        V06a_P="declared",
        P18="unknown",
        PAR="unknown",
    )
    record.update(values)
    return record


def check(record: dict[str, object]) -> None:
    validate_record(record, CATALOG, registry(), items=ITEMS)  # type: ignore[arg-type]


def test_fingerprint_is_the_anchored_one_and_earlier_items_are_unchanged() -> None:
    assert (
        fingerprint_of(
            S1_V03_ITEMS,
            version=S1_V03_INSTRUMENT_VERSION,
            catalog=DPA_CATALOG_VERSION,
            dictionary=S1_V03_DICTIONARY_VERSION,
            algorithm=FP_V2,
        )
        == S1_V03_PINNED_FINGERPRINT
    )
    assert len(V21_CODES) == 43 and ITEMS["V21"].states == {"NS", "PNR", "OM", "AB"}
    for variable in ("V14_02", "V14_03", "V14_04"):
        assert ITEMS[variable].codes == ("received", "not_received", "not_due_yet")
        assert "NA" in ITEMS[variable].states


def test_v06a_is_derived_only_from_v05_yes() -> None:
    derived = dict(V05="yes", V06a="yes", V06a_P="derived", V06b="from_start", V06c="no")
    check(row(**derived))
    check(row(V05="no", V06a="yes", V06a_P="declared", V06b="after_start", V06c="NS"))
    for state in ("no", "NS", "PNR", "OM", "AB"):
        check(row(V05=state, V06a="OM", V06a_P="declared"))
    for broken in (
        {**derived, "V06a_P": "declared"},  # entailed but marked declared
        {**derived, "V06a": "no", "V06b": "SE", "V06c": "SE"},  # contradicts the entailment
        {"V05": "no", "V06a": "yes", "V06a_P": "derived", "V06b": "NS", "V06c": "NS"},
        {"V05": "AB", "V06a": "yes", "V06a_P": "derived", "V06b": "NS", "V06c": "NS"},
    ):
        with pytest.raises(Rejection) as raised:
            check(row(**broken))
        assert raised.value.rule == "RL-04 (j)"


def test_occupation_and_benefits_are_checked_by_code() -> None:
    check(row(V21="ciuo_25", V14_02="received", V14_03="not_due_yet", V14_04="NA"))
    check(row(V21="NS", V14_02="PNR", V14_03="not_received", V14_04="OM"))
    for broken in (
        {"V21": "2512"},  # a unit group or a title is never stored
        {"V21": "ciuo_99"},
        {"V21": "Desarrollador de software"},
        {"V14_02": "yes"},
        {"V14_04": "SE"},  # no skip: benefits are asked to everybody
    ):
        with pytest.raises(Rejection):
            check(row(**broken))


def test_v03_is_admission_only_and_its_structure_is_fixed() -> None:
    require_supported_items(S1_V03_ITEMS)
    with pytest.raises(UnsupportedInstrument):
        require_derivable(ITEMS)  # S1: no analysis or publication
    altered = tuple(
        replace(i, codes=("derived", "declared", "unknown")) if i.variable == "V06a_P" else i
        for i in S1_V03_ITEMS
    )
    with pytest.raises(UnsupportedInstrument):
        require_supported_items(altered)


def test_v03_is_in_the_inventory_and_keeps_the_reference(tmp_path) -> None:  # type: ignore[no-untyped-def]
    from test_research_form import CODE_KEY, KEY, FakeStorage
    from test_research_versions import resolver

    path, fingerprint = snapshot(tmp_path, [COMPANY])
    storage = FakeStorage()
    storage.pin = ("H11-UED-SEL-9.9.9", fingerprint)
    pinned, artifacts = full_inventory()
    assert S1_V03_INSTRUMENT_VERSION in pinned
    rows = {a.code: a for a in artifacts if a.kind == "instrument" and not a.retired}
    form = FormService(
        storage,
        resolver(rows, pinned),
        "SYN-CAMP-form",
        code_key=CODE_KEY,
        instrument=S1_V03_INSTRUMENT_VERSION,
        catalogs={DPA_CATALOG_VERSION: CATALOG},
        org_key=ORG_KEY,
        catalog_dir=path.parent,
    )
    assert form.open()
    answers = row(V18="SYN-V18-PRIV", P18="derived", V20="act_g01", PAR="derived")
    for technical in ("K01", "K02", "M01a", "M01b"):
        answers.pop(technical)
    result = form.submit(
        key=KEY,
        consent_affirmed=True,
        consent_version=CONSENT_VERSION,
        instrument_version=S1_V03_INSTRUMENT_VERSION,
        answers=answers,
        organisation=COMPANY,
    )[0]
    assert result == "admitted"
    assert storage.calls[-1][1].organisation_ref == organisation_ref(ORG_KEY, COMPANY)
