"""HER-10b: the synthetic S1 variant in the scientific domain (R0/S0, synthetic data only).

RL-04 (i) combinations of V18, P18, V20 and PAR, the structure the validator accepts, the
refusal to analyse S1, and the domain boundary of the campaign script (AC28-26).
"""

from __future__ import annotations

from dataclasses import replace
from itertools import product
from pathlib import Path

import pytest

from themis.research.domain.catalog import syn_cat_v1
from themis.research.domain.instrument import (
    CATALOG_VERSION,
    CONSENT_VERSION,
    FP_V2,
    ITEM_BY_VAR,
    S1_INSTRUMENT_VERSION,
    S1_ITEMS,
    STATE_CODES,
    V18_CODES,
    V18_DERIVABLE,
    VersionEntry,
)
from themis.research.domain.rules import (
    Rejection,
    UnsupportedInstrument,
    require_derivable,
    require_supported_items,
    validate_record,
)

ITEMS = {item.variable: item for item in S1_ITEMS}
REGISTRY = {
    S1_INSTRUMENT_VERSION: VersionEntry(
        S1_INSTRUMENT_VERSION, frozenset({CONSENT_VERSION}), CATALOG_VERSION, "0" * 64, FP_V2
    )
}
ROOT = Path(__file__).resolve().parents[3]


def record(**employer: str) -> dict[str, object]:
    row: dict[str, object] = dict.fromkeys(ITEM_BY_VAR, "AB")
    row.update(V16="SE", V06b="SE", V06c="SE", K01="SYN-K01-x", K02="SYN-K02-x")
    row.update(M01a=S1_INSTRUMENT_VERSION, M01b=CONSENT_VERSION, **employer)
    return row


def coherent(v18: str, p18: str, v20: str, par: str) -> bool:
    """Independent statement of the routes of design HER-07 §6.1 (oracle of RL-04 (i))."""
    no_activity = (v20, par) in {("NS", "unknown")}
    if p18 == "derived":  # a confirmed entry: its activity group, or none
        return v18 in V18_DERIVABLE and (
            no_activity or (v20.startswith("act_g") and par == "derived")
        )
    if p18 == "declared":  # natural person or a declared type: no registered activity
        return v18 in V18_CODES and no_activity
    if (v18, v20, par) == ("OM", "NS", "unknown"):  # not found, declared type left blank
        return True
    if v18 in ("OM", "AB"):  # blank or unreached item
        return (v20, par) == (v18, "unknown")
    return (
        (v18, par) in {("NS", "unknown"), ("PNR", "unknown")}
        and v20 in {"NS", "PNR"}
        and (v20 != "PNR" or v18 == "PNR")
    )


def test_every_combination_matches_the_routes() -> None:
    """All 11 x 3 x 16 x 2 combinations of V18, P18, V20 and PAR against the oracle."""
    values = {v: (*ITEMS[v].codes, *sorted(ITEMS[v].states)) for v in ("V18", "P18", "V20", "PAR")}
    accepted = 0
    for v18, p18, v20, par in product(*values.values()):
        expected = coherent(v18, p18, v20, par)
        try:
            validate_record(
                record(V18=v18, P18=p18, V20=v20, PAR=par), syn_cat_v1(), REGISTRY, items=ITEMS
            )
            admitted = True
        except Rejection as rejection:
            assert rejection.rule == "RL-04 (i)"
            admitted = False
        assert admitted == expected, (v18, p18, v20, par)
        accepted += admitted
    # 5 derived types x 13 activities, 7 declared types, NS/NS, PNR/NS, PNR/PNR, OM/NS (type
    # omitted, R10B-09), OM and AB.
    assert accepted == 5 * 13 + 7 + 6


def test_only_the_whole_s1_item_is_representable() -> None:
    require_supported_items(S1_ITEMS)
    partial = tuple(item for item in S1_ITEMS if item.variable != "PAR")
    widened = tuple(
        replace(item, codes=(*item.codes, "declared")) if item.variable == "PAR" else item
        for item in S1_ITEMS
    )
    for items in (partial, widened):
        with pytest.raises(UnsupportedInstrument):
            require_supported_items(items)
    missing = record(V18="NS", P18="unknown", V20="NS")
    with pytest.raises(Rejection) as caught:
        validate_record(missing, syn_cat_v1(), REGISTRY, items=ITEMS)
    assert caught.value.rule == "RL-04 (b)"
    assert not STATE_CODES & set(ITEMS["P18"].codes + ITEMS["PAR"].codes)


def test_s1_is_admitted_but_never_analysed() -> None:
    """Decision 024-F.15: no T-16 and no disclosure of V18 or V20 yet (AC28-28 by refusal)."""
    with pytest.raises(UnsupportedInstrument):
        require_derivable(ITEMS)
    require_derivable(ITEM_BY_VAR)


def test_campaign_script_reads_the_snapshot_as_bytes_only_ac28_26() -> None:
    script = (ROOT / "scripts/research/open_form_campaign.py").read_text("utf-8")
    assert "themis.hermes" not in script and "register_selector" in script
