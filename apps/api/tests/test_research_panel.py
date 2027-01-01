"""Private research panel, 056: every closed question of S1, evidence components and the public
follow-up of R1. Fabricated counts only; no database (the SQL side is checked against the Python
derivation by scripts/research/check_postgres_extended.py on a disposable cluster).
"""

from __future__ import annotations

import csv
import io
import json
import re
from datetime import UTC, date, datetime
from fractions import Fraction
from pathlib import Path

import pytest

from themis.admin import pages
from themis.admin.system import Host, JournalState
from themis.research.domain.instrument import S1_V04_ITEMS, V21_CODES
from themis.research.monitor.aggregates import (
    PUBLIC_FILE,
    SUPPRESSED,
    Campaign,
    PublicProgress,
    Snapshot,
    distributions,
    export_csv,
    public_progress,
)
from themis.research.monitor.questions import (
    PANEL_VARIABLES,
    QUESTION_BY_VAR,
    QUESTIONS,
    SECTIONS,
)
from themis.research.monitor.results import (
    INSUFFICIENT,
    distribution,
    indicators,
    single_indicator,
)

ROOT = Path(__file__).resolve().parents[2]
SQL = (
    Path(__file__).resolve().parents[1]
    / "research_migrations/versions/r0012_panel_distributions/01_panel_distributions.sql"
)
FORM = ROOT / "web/app/research-prototype/instrument.ts"
ITEMS = {item.variable: item for item in S1_V04_ITEMS}


def snapshot(stored: int = 24, **overrides: object) -> Snapshot:
    values: dict[str, object] = {
        "profile": "real/production",
        "campaigns": (
            Campaign(
                "THM-CAMP-r1-a1b2c3d4",
                "open",
                date(2026, 12, 29),
                date(2027, 2, 22),
                None,
                ("THM-INSTR-S1-v1.0",),
            ),
        ),
        "counters": {"CNT-01": 60, "CNT-02": 30, "CNT-04": 1, "CNT-05": 2, "CNT-06": 25},
        "stored": stored,
        "with_organisation": 8,
        "organisations": 5,
        "withdrawals_pending": 0,
        "marginals": {
            "V02": {"17": 15, "09": 6, "OM": 3},
            "V05": {"yes": 12, "no": 6, "NS": 2, "OM": 4},
            "V06a": {"yes": 14, "no": 5, "PNR": 1, "AB": 4},
            "V06a_P": {"derived": 12, "declared": 12},
            "V06b": {"from_start": 9, "after_start": 3, "NS": 2, "SE": 10},
            "V13": {"ss_contribution": 11, "other_explained": 4, "none": 3, "NS": 2, "OM": 4},
            "V12": {"never": 10, "occasional": 3, "NA": 7, "OM": 4},
        },
        "shapes": {"V13": {"array": 18, "string": 6}},
        "classes": {
            "CD-3": {"V": 4, "F": 14, "I_UNK": 2, "I_OMIT": 4},
            "CD-4": {"V": 3, "F": 8, "NAP": 5, "I_UNK": 2, "I_OMIT": 6},
            "CD-5": {"V": 1, "F": 20, "I_OMIT": 3},
        },
    }
    values.update(overrides)
    return Snapshot(**values)  # type: ignore[arg-type]


# --- The catalogue of questions is the frozen instrument ----------------------------------


def test_questions_have_the_codes_and_states_of_the_frozen_instrument() -> None:
    for q in QUESTIONS:
        item = ITEMS[q.variable]
        assert q.states == item.states, q.variable
        assert q.multi == item.multi, q.variable
        if q.variable == "V21":
            assert item.codes == V21_CODES and not q.labels
        else:
            assert tuple(q.labels) == item.codes, q.variable
    # Every closed item of S1 is in the panel except the canton; provenance rides with its item.
    closed = {v for v in ITEMS if v not in ("V16", "V06a_P", "P18", "PAR")}
    assert {q.variable for q in QUESTIONS} == closed
    assert {v for _, _, vs in SECTIONS for v in vs} == closed


def test_the_panel_asks_only_for_the_closed_list_of_r0012() -> None:
    sql = SQL.read_text(encoding="utf-8")
    block = sql.split("NOT IN (", 1)[1].split(")", 1)[0]
    listed = re.findall(r"'([A-Za-z0-9_]+)'", block)
    assert sorted(listed) == sorted(PANEL_VARIABLES) and len(set(listed)) == len(listed)
    assert "V16" not in PANEL_VARIABLES and "K02" not in PANEL_VARIABLES


@pytest.mark.skipif(not FORM.exists(), reason="web sources not mounted")
def test_texts_are_the_ones_of_the_form() -> None:
    form = FORM.read_text(encoding="utf-8") + (FORM.parent / "employer.ts").read_text(
        encoding="utf-8"
    )
    for q in QUESTIONS:
        if q.variable not in ("V20",):  # V20 is never asked: it comes from the list
            assert q.prompt in form, q.variable
        for label in q.labels.values():
            assert label in form, (q.variable, label)
        if q.na_label:
            assert q.na_label in form, q.variable


# --- Denominators (protocol §13.2) --------------------------------------------------------


def test_skipped_item_keeps_se_out_of_the_base_and_never_as_no() -> None:
    d = distribution(QUESTION_BY_VAR["V06b"], snapshot().marginals["V06b"], 24)
    assert (d.total, d.n_apl, d.n_sus) == (24, 14, 12)
    values = {r.code: r for r in d.values}
    assert values["after_start"].share == Fraction(3, 14)
    assert values["after_start"].secondary == Fraction(3, 12)
    assert {r.code: r.n for r in d.applicability} == {"SE": 10}
    assert {r.code: r.n for r in d.missing} == {"NS": 2, "PNR": 0, "OM": 0, "AB": 0}


def test_declared_not_applicable_is_applicability_not_missing() -> None:
    d = distribution(QUESTION_BY_VAR["V12"], snapshot().marginals["V12"], 24)
    assert (d.n_apl, d.n_sus) == (17, 13)
    assert [r.n for r in d.applicability] == [7]
    assert d.applicability[0].label.startswith("No aplica: en esos 12 meses")
    # Every option is listed, even with no response.
    assert [r.code for r in d.values] == ["never", "occasional", "frequent", "always"]


def test_multiple_answer_uses_the_responses_holding_a_set() -> None:
    d = distribution(QUESTION_BY_VAR["V13"], snapshot().marginals["V13"], 24, answered_sets=18)
    assert (d.n_apl, d.n_sus, d.absent) == (24, 18, 0)
    values = {r.code: r for r in d.values}
    assert values["ss_contribution"].secondary == Fraction(11, 18)


def test_empty_base_is_not_computable() -> None:
    d = distribution(QUESTION_BY_VAR["V05"], {}, 0)
    assert all(r.share is None for r in d.values)


def test_catalogue_items_name_their_codes_and_order_by_count() -> None:
    dists = distributions(snapshot(), {"17": "PICHINCHA", "09": "GUAYAS"})
    v02 = dists["V02"]
    assert [r.label for r in v02.values][:2] == ["PICHINCHA", "GUAYAS"]
    assert v02.values[0].share == Fraction(15, 24)


# --- Evidence components ----------------------------------------------------------------


def test_single_item_components_split_unknown_from_omitted() -> None:
    e1 = single_indicator("E1", snapshot().marginals["V05"], 24)
    assert (e1.v, e1.f, e1.unknown, e1.omitted, e1.nap) == (6, 12, 2, 4, 0)
    assert e1.sufficient and e1.n_apl == 24 and e1.n_det == 18
    assert e1.conventional == Fraction(6, 18)
    assert e1.limits == (Fraction(6, 24), Fraction(12, 24))
    # E3: the skip is NAp, never a negative answer.
    e3 = single_indicator("E3", snapshot().marginals["V06b"], 24)
    assert (e3.v, e3.f, e3.nap, e3.unknown) == (3, 9, 10, 2)
    assert e3.n_apl == 14


def test_small_bases_say_insufficient_information() -> None:
    e1 = single_indicator("E1", {"no": 2, "yes": 3, "NS": 1}, 6)
    assert not e1.sufficient
    assert e1.over_apl(e1.v) is None and e1.limits is None and e1.conventional is None
    html = pages._indicator(e1)
    assert INSUFFICIENT in html and "%" not in html.split("Medidas descriptivas")[1]


def test_configurations_come_classified_and_cd5_has_no_limits() -> None:
    found = {i.definition.code: i for i in indicators(snapshot().marginals, snapshot().classes, 24)}
    assert list(found) == ["E1", "E2", "E3", "E4", "CD-3", "CD-4", "CD-5"]
    assert (found["CD-4"].n_apl, found["CD-4"].indeterminate) == (19, 8)
    assert found["CD-5"].limits is None and found["CD-5"].sufficient


# --- Export ------------------------------------------------------------------------------


def test_export_holds_every_question_suppressed_and_the_instrument() -> None:
    payload = export_csv(snapshot(), {"17": "PICHINCHA"}, date(2027, 1, 20))
    text = payload.decode("utf-8")
    rows = list(csv.reader(io.StringIO(text)))
    assert ["instrumento", "THM-INSTR-S1-v1.0"] in rows
    assert ["diccionario", "THM-DICT-S1-v1.0"] in rows
    tables = {r[0] for r in rows if len(r) == 3}
    legacy = {"V02", "V03", "V18", "V20"}  # the table titles of 053, unchanged
    for q in QUESTIONS:
        assert q.variable in legacy or f"{q.item} {q.title}" in tables, q.variable
    assert "Actividad del trabajo (grupo CIIU)" in tables
    for code in ("E1", "CD-3", "CD-4", "CD-5"):
        assert any(t.startswith(code + " ") for t in tables)
    for r in rows:
        if len(r) == 3 and r[0] not in ("tabla", "THEMIS"):
            assert r[2] in (SUPPRESSED, "0") or int(r[2]) >= 10, r
    for forbidden in ("ORG-", "THM-CAMP", "K02", "@", "%"):
        assert forbidden not in text


# --- Public follow-up -------------------------------------------------------------------


def test_public_progress_rounds_down_and_never_gives_small_counts() -> None:
    low = public_progress(snapshot(stored=7), date(2027, 1, 2))
    assert low is not None
    assert low["participation"] == {"below_threshold": True, "at_least": 0}
    assert low["results"] == {"status": "not_published"}
    mid = public_progress(snapshot(stored=27), date(2027, 1, 2))
    assert mid is not None and mid["participation"] == {"below_threshold": False, "at_least": 20}
    assert 27 not in mid.values() and "valid" not in json.dumps(mid)
    assert public_progress(snapshot(profile="synthetic/test"), date(2027, 1, 2)) is None
    synthetic = snapshot(
        campaigns=(
            Campaign("SYN-CAMP-x", "open", date(2027, 1, 1), date(2027, 2, 1), None, ("SYN-I",)),
        )
    )
    assert public_progress(synthetic, date(2027, 1, 2)) is None


def test_public_progress_is_written_once_per_day_or_on_a_status_change(tmp_path: Path) -> None:
    public = PublicProgress(tmp_path)
    day = date(2027, 1, 2)
    assert public.record(snapshot(stored=12), day)
    assert not public.record(snapshot(stored=19), day)  # same day: not rewritten
    written = json.loads((tmp_path / PUBLIC_FILE).read_text(encoding="utf-8"))
    assert written["participation"]["at_least"] == 10
    assert public.record(snapshot(stored=21), date(2027, 1, 3))
    closed = snapshot(
        stored=21,
        campaigns=(
            Campaign(
                "THM-CAMP-r1-a1b2c3d4",
                "closed",
                date(2026, 12, 29),
                date(2027, 2, 22),
                "deadline",
                ("THM-INSTR-S1-v1.0",),
            ),
        ),
    )
    assert public.record(closed, date(2027, 1, 3))
    assert not PublicProgress(None).record(snapshot(), day)


# --- Page --------------------------------------------------------------------------------


def render(s: Snapshot) -> str:
    return pages.dashboard(
        user="research_admin-001@example.test",
        csrf="x",
        snapshot=s,
        names={"17": "PICHINCHA"},
        daily=[("2026-12-29", 3, 3), ("2026-12-30", 10, 13), ("2026-12-31", 11, 24)],
        backups=[],
        backups_stale=True,
        journal=JournalState(False, 0, 0),
        host=Host(None, None, None, None, None, None),
        health={"Base científica": True},
        exports=[],
        now=datetime(2027, 1, 1, 17, 0, tzinfo=UTC),
        today=date(2027, 1, 1),
    )


def test_dashboard_has_sections_every_question_and_no_script() -> None:
    html = render(snapshot())
    assert "<script" not in html and "style=" not in html and "ORG-" not in html
    for key, _name in pages.NAV:
        assert f'id="{key}"' in html and f'href="#{key}"' in html
    for q in QUESTIONS:
        assert f'id="q-{q.variable}"' in html
    for text in (
        "Días restantes",
        "Necesarias por día",
        "Provisional",
        "Exploratorio",
        "eventos registrados",
        "no revisada para S1 v0.4",
        "<polyline",
    ):
        assert text in html
    # 2027-01-01 to 2027-02-22, today included: 53 days.
    assert '<div class="v">53</div>' in html


def test_dashboard_empty_state() -> None:
    html = render(snapshot(stored=0, marginals={}, shapes={}, classes={}))
    assert "Aún no hay respuestas" in html and INSUFFICIENT in html
