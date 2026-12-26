"""035 (ADR-0032 D32-14, Proposed): S1 v0.4 adds one V04 code to S1 v0.3. Synthetic only."""

from __future__ import annotations

from collections.abc import Mapping

import pytest
from test_research_rc1 import CATALOG
from test_research_rc1 import row as v03_row

from themis.research.domain.instrument import (
    CONSENT_VERSION,
    DPA_CATALOG_VERSION,
    FP_V2,
    REFERENCE_INSTRUMENTS,
    S1_INSTRUMENTS,
    S1_V03_INSTRUMENT_VERSION,
    S1_V03_ITEMS,
    S1_V03_PINNED_FINGERPRINT,
    S1_V04_DICTIONARY_VERSION,
    S1_V04_INSTRUMENT_VERSION,
    S1_V04_ITEMS,
    S1_V04_PINNED_FINGERPRINT,
    V04_UNINVOICED,
    Item,
    VersionEntry,
    fingerprint_of,
)
from themis.research.domain.rules import (
    Rejection,
    UnsupportedInstrument,
    require_derivable,
    validate_record,
)

V03 = {i.variable: i for i in S1_V03_ITEMS}
V04 = {i.variable: i for i in S1_V04_ITEMS}


def registry() -> dict[str, VersionEntry]:
    current = frozenset({CONSENT_VERSION})
    return {
        version: VersionEntry(version, current, DPA_CATALOG_VERSION, fingerprint, FP_V2)
        for version, fingerprint in (
            (S1_V03_INSTRUMENT_VERSION, S1_V03_PINNED_FINGERPRINT),
            (S1_V04_INSTRUMENT_VERSION, S1_V04_PINNED_FINGERPRINT),
        )
    }


def check(record: dict[str, object], items: Mapping[str, Item]) -> None:
    validate_record(record, CATALOG, registry(), items=items)


def test_only_v04_changes_and_only_by_one_code() -> None:
    assert (
        fingerprint_of(
            S1_V04_ITEMS,
            version=S1_V04_INSTRUMENT_VERSION,
            catalog=DPA_CATALOG_VERSION,
            dictionary=S1_V04_DICTIONARY_VERSION,
            algorithm=FP_V2,
        )
        == S1_V04_PINNED_FINGERPRINT
    )
    assert [i.variable for i in S1_V04_ITEMS] == [i.variable for i in S1_V03_ITEMS]
    changed = [v for v in V04 if V04[v] != V03[v]]
    assert changed == ["V04"]
    assert [c for c in V04["V04"].codes if c not in V03["V04"].codes] == [V04_UNINVOICED]
    # The agreed-invoice code keeps its place before the new one; verbal stays after both.
    codes = V04["V04"].codes
    assert codes.index("invoiced_services") < codes.index(V04_UNINVOICED)
    assert codes.index(V04_UNINVOICED) < codes.index("verbal_agreement")
    assert V04["V04"].states == V03["V04"].states
    assert V04_UNINVOICED not in V03["V04"].codes  # S1 v0.3 is not altered
    assert S1_V04_INSTRUMENT_VERSION in S1_INSTRUMENTS
    assert S1_V04_INSTRUMENT_VERSION in REFERENCE_INSTRUMENTS


def v04_row(**values: object) -> dict[str, object]:
    return v03_row(M01a=S1_V04_INSTRUMENT_VERSION, **values)


def test_services_without_invoice_combine_with_invoices_schedule_and_no_affiliation() -> None:
    # Q5, Q6 and Q7 are independent: nothing is deduced from one another.
    for v10 in ("yes", "no", "NS"):
        for v11 in ("yes", "partial", "no"):
            check(
                v04_row(V04=V04_UNINVOICED, V10=v10, V11=v11, V05="no", V06a="no"),
                V04,
            )
    check(v04_row(V04="invoiced_services", V10="no", V11="yes"), V04)
    check(v04_row(V04="verbal_agreement", V10="yes", V11="yes"), V04)


def test_new_code_is_refused_in_v03() -> None:
    with pytest.raises(Rejection):
        check(v03_row(V04=V04_UNINVOICED), V03)


def test_v04_is_admission_only() -> None:
    with pytest.raises(UnsupportedInstrument):
        require_derivable(V04)
