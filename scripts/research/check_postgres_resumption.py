"""AC-19 · resumption after an immediate stop with a second, test-only synthetic instrument.

Run only in a separate, freshly migrated and provisioned disposable project (own project
name), in two phases separated by a real restart of the startup chain:

1. ``BeforeRestart``: the process holds only the scientific anchors. The operator registers
   ``SYN-INSTR-x-resume`` (defined in scripts/research/fixtures and pinned there in its own
   anchor file); the approver approves it; the campaign is stopped, corrected, approved and
   resumed. Through ``submit()`` the new version is refused because it is not anchored.
2. The orchestrator restarts: the gate with only the scientific anchors must refuse; the gate
   with the scientific and the independent test anchors must open; then storage-ready.
3. ``AfterRestart``: through ``submit()`` the anchored new version is validated against its
   own items and admitted; unknown, draft, retired and unanchored versions are refused.
4. ``VersionRules`` (R-AC19-01, after ``AfterRestart``): two approved test versions that
   remove and add a V13 code, and one approved version whose structure the validator cannot
   represent, in their own campaign. Their anchors are pinned in this process only (no anchor
   file), so the startup gate keeps refusing them; the phase checks the admission path.

The closed scientific instruments and the pinned scientific manifest are not modified.
Every evaluated operation runs as an operational role. Synthetic data only.
"""

from __future__ import annotations

import hashlib
import os
import unittest
from dataclasses import replace
from datetime import date
from pathlib import Path

import psycopg

from themis.research.domain.instrument import (
    CATALOG_VERSION,
    CONSENT_VERSION,
    DICTIONARY_VERSION,
    FP_V2,
    INSTRUMENT_VERSION,
    ITEMS,
    canonical_instrument_payload,
    instrument_from_payload,
)
from themis.research.lifecycle.inventory_manifest import load_inventory_manifest
from themis.research.storage.postgres import PostgresSubmissionStorage
from themis.research.storage.submissions import submit

SCIENTIFIC_ANCHORS = Path("/research/anchors.json")
TEST_ANCHORS = Path("/research/fixtures/syn-test-anchors.json")
TEST_INVENTORY = Path("/research/fixtures/syn-test-instrument.json")
TEST_INSTRUMENT = "SYN-INSTR-x-resume"
DRAFT_INSTRUMENT = "SYN-INSTR-x-resume-draft"
UNANCHORED_INSTRUMENT = "SYN-INSTR-x-unanchored"
HISTORICAL = "SYN-INSTR-S0-v0.1"
CAMPAIGN = "SYN-CAMP-x-resume"
REASON = "SYN-REASON-resume"
DEVIATION = "SYN-DEV-resume"
ANSWER: dict[str, object] = dict.fromkeys((item.variable for item in ITEMS), "AB")
ANSWER.update(V16="SE", V06b="SE", V06c="SE")
HYBRID = {**ANSWER, "V17": "hybrid_site"}


def sql(role: str, statement: str, *args: object) -> list[tuple[object, ...]]:
    with (
        psycopg.connect(
            host="research-db",
            dbname="themis_research_test",
            user=f"research_{role}",
            password=os.environ[f"RESEARCH_DB_{role.upper()}_PASSWORD"],
        ) as connection,
        connection.cursor() as cursor,
    ):
        cursor.execute(statement, args)
        return cursor.fetchall() if cursor.description else []


def test_payload(code: str) -> bytes:
    """Canonical payload of the fixture instrument, optionally under another test code."""
    _, artifacts = load_inventory_manifest(
        SCIENTIFIC_ANCHORS, test_anchors=TEST_ANCHORS, test_inventory=TEST_INVENTORY
    )
    fixture = next(a for a in artifacts if a.code == TEST_INSTRUMENT)
    if code == TEST_INSTRUMENT:
        return fixture.payload
    items = instrument_from_payload(fixture.payload, algorithm=FP_V2).items
    return canonical_instrument_payload(
        items,
        version=code,
        catalog=CATALOG_VERSION,
        dictionary=DICTIONARY_VERSION,
        algorithm=FP_V2,
    )


def register(code: str, payload: bytes | None = None) -> None:
    payload = test_payload(code) if payload is None else payload
    sql(
        "operator",
        "SELECT instrument.register_version(%s,'instrument','SYN-FP-2',%s,%s,%s,%s,"
        "%s::instrument.synthetic_code[])",
        code,
        payload,
        hashlib.sha256(payload).hexdigest(),
        DICTIONARY_VERSION,
        CATALOG_VERSION,
        [CONSENT_VERSION],
    )


def send(
    pinned: dict[str, tuple[str, str]],
    key: str,
    version: str,
    answers: dict[str, object],
    campaign: str = CAMPAIGN,
) -> object:
    storage = PostgresSubmissionStorage.disposable(os.environ["RESEARCH_DB_APP_PASSWORD"])
    try:
        return submit(
            storage,
            versions=storage.anchored_versions(pinned),
            campaign=campaign,
            k02=key,
            consent_affirmed=True,
            consent_version=CONSENT_VERSION,
            instrument_version=version,
            answers=answers,
        )
    finally:
        storage.close()


def step(role: str, function: str, action: str, campaign: str = CAMPAIGN) -> None:
    sql(role, f"SELECT admission.{function}(%s,%s,%s)", campaign, action, REASON)


def counters(campaign: str = CAMPAIGN) -> dict[tuple[object, object], int]:
    rows = sql(
        "backup",
        "SELECT code, instrument_version, value FROM admission.counters WHERE campaign = %s",
        campaign,
    )
    return {(code, version): int(str(value)) for code, version, value in rows}


def responses(campaign: str = CAMPAIGN) -> dict[object, object]:
    rows = sql(
        "backup",
        "SELECT instrument_version, count(*) FROM corpus.responses WHERE campaign = %s GROUP BY 1",
        campaign,
    )
    return {version: count for version, count in rows}


def status() -> tuple[object, ...]:
    return sql(
        "backup",
        "SELECT status, pause_reason, close_reason, correction_recorded "
        "FROM admission.campaigns WHERE code = %s",
        CAMPAIGN,
    )[0]


def closed_instruments() -> list[tuple[object, ...]]:
    return sql(
        "backup",
        "SELECT code, fingerprint, lifecycle, approved_by, retired_by "
        "FROM instrument.versions WHERE code LIKE 'SYN-INSTR-S0-%%' ORDER BY code",
    )


def identity() -> None:
    if os.environ.get("RESEARCH_INTEGRATION_MODE") != "synthetic_test":
        raise RuntimeError("Se requiere un perfil científico desechable explícito")
    row = sql(
        "backup",
        """SELECT current_database(), session_user,
        current_setting('server_version_num')::integer / 10000""",
    )[0]
    if row != ("themis_research_test", "research_backup", 17):
        raise RuntimeError("Identidad de PostgreSQL no autorizada")


class BeforeRestart(unittest.TestCase):
    pinned: dict[str, tuple[str, str]]

    @classmethod
    def setUpClass(cls) -> None:
        identity()
        fresh = sql(
            "backup",
            """SELECT NOT EXISTS (SELECT FROM admission.campaigns)
            AND NOT EXISTS (SELECT FROM instrument.versions WHERE code LIKE 'SYN-INSTR-x-%%')""",
        )
        if fresh != [(True,)]:
            raise RuntimeError("Se requiere un proyecto desechable recién aprovisionado")
        # The running process started with the scientific anchors only.
        cls.pinned = load_inventory_manifest(SCIENTIFIC_ANCHORS)[0]

    def test_stop_correction_approval_and_resumption(self) -> None:
        closed = closed_instruments()
        register(TEST_INSTRUMENT)
        with self.assertRaises(psycopg.errors.InsufficientPrivilege):
            sql("operator", "SELECT instrument.approve_version(%s)", TEST_INSTRUMENT)
        sql("approver", "SELECT instrument.approve_version(%s)", TEST_INSTRUMENT)
        register(DRAFT_INSTRUMENT)

        day = sql("backup", "SELECT (clock_timestamp() AT TIME ZONE 'America/Guayaquil')::date")
        self.assertIsInstance(day[0][0], date)
        sql(
            "operator",
            "SELECT admission.configure_campaign(%s,%s,%s::instrument.synthetic_code[])",
            CAMPAIGN,
            day[0][0],
            [INSTRUMENT_VERSION],
        )
        for role, function in (
            ("operator", "request_transition"),
            ("approver", "approve_transition"),
            ("operator", "apply_transition"),
        ):
            step(role, function, "opening")
        self.assertEqual(send(self.pinned, "SYN-K02-r-1", INSTRUMENT_VERSION, ANSWER), "admitted")

        sql("operator", "SELECT admission.pause_campaign(%s,'immediate_stop')", CAMPAIGN)
        self.assertEqual(send(self.pinned, "SYN-K02-r-2", INSTRUMENT_VERSION, ANSWER), "paused")
        with self.assertRaises(psycopg.errors.RaiseException):
            step("operator", "request_transition", "resumption")

        correct = "SELECT admission.correct_campaign(%s,%s,%s,%s)"
        with self.assertRaises(psycopg.errors.InsufficientPrivilege):
            sql("operator", correct, CAMPAIGN, INSTRUMENT_VERSION, TEST_INSTRUMENT, DEVIATION)
        with self.assertRaises(psycopg.errors.RaiseException):  # replacement still in draft
            sql("approver", correct, CAMPAIGN, INSTRUMENT_VERSION, DRAFT_INSTRUMENT, DEVIATION)
        sql("approver", correct, CAMPAIGN, INSTRUMENT_VERSION, TEST_INSTRUMENT, DEVIATION)
        self.assertEqual(status(), ("paused", "immediate_stop", None, True))
        self.assertEqual(
            sql(
                "backup",
                "SELECT previous_version, new_version, deviation_code, approved_by "
                "FROM admission.campaign_corrections WHERE campaign = %s",
                CAMPAIGN,
            ),
            [(INSTRUMENT_VERSION, TEST_INSTRUMENT, DEVIATION, "research_approver")],
        )
        with self.assertRaises(psycopg.errors.RaiseException):  # one correction per stop
            sql("approver", correct, CAMPAIGN, INSTRUMENT_VERSION, TEST_INSTRUMENT, DEVIATION)

        step("operator", "request_transition", "resumption")
        with self.assertRaises(psycopg.errors.RaiseException):
            step("operator", "apply_transition", "resumption")
        step("approver", "approve_transition", "resumption")
        step("operator", "apply_transition", "resumption")
        self.assertEqual(status(), ("open", None, None, False))

        # Not restarted yet: the new version is approved but not anchored for this process.
        before = counters()
        self.assertEqual(send(self.pinned, "SYN-K02-r-3", TEST_INSTRUMENT, HYBRID), "invalid")
        self.assertEqual(send(self.pinned, "SYN-K02-r-4", TEST_INSTRUMENT, ANSWER), "invalid")
        self.assertEqual(send(self.pinned, "SYN-K02-r-5", INSTRUMENT_VERSION, ANSWER), "invalid")
        self.assertEqual(
            counters(),
            {
                **before,
                ("CNT-09", TEST_INSTRUMENT): 2,
                ("CNT-09", INSTRUMENT_VERSION): 1,
            },
        )
        self.assertEqual(responses(), {INSTRUMENT_VERSION: 1})
        self.assertEqual(closed_instruments(), closed)


class AfterRestart(unittest.TestCase):
    pinned: dict[str, tuple[str, str]]

    @classmethod
    def setUpClass(cls) -> None:
        identity()
        if status() != ("open", None, None, False) or responses() != {INSTRUMENT_VERSION: 1}:
            raise RuntimeError("Se requiere la fase previa al reinicio")
        # Restarted with the scientific anchors plus the independent test anchors.
        cls.pinned = load_inventory_manifest(
            SCIENTIFIC_ANCHORS, test_anchors=TEST_ANCHORS, test_inventory=TEST_INVENTORY
        )[0]

    def test_admission_through_submit_uses_the_anchored_new_version(self) -> None:
        closed = closed_instruments()
        before = counters()
        p = self.pinned
        self.assertEqual(send(p, "SYN-K02-a-1", TEST_INSTRUMENT, HYBRID), "admitted")
        self.assertEqual(send(p, "SYN-K02-a-2", TEST_INSTRUMENT, ANSWER), "admitted")
        # Validated against the new version's items: an unlisted code goes to reject_invalid.
        self.assertEqual(
            send(p, "SYN-K02-a-3", TEST_INSTRUMENT, {**ANSWER, "V17": "SYN-bad"}), "invalid"
        )
        self.assertEqual(send(p, "SYN-K02-a-1", TEST_INSTRUMENT, HYBRID), "duplicate")
        # The replaced version is anchored but no longer eligible in this campaign.
        self.assertEqual(send(p, "SYN-K02-a-4", INSTRUMENT_VERSION, ANSWER), "invalid")
        # Retired, draft and unknown versions are refused (residual slot, not in campaign).
        for key, version in (
            ("SYN-K02-a-5", HISTORICAL),
            ("SYN-K02-a-6", DRAFT_INSTRUMENT),
            ("SYN-K02-a-7", "SYN-INSTR-x-unknown"),
        ):
            self.assertEqual(send(p, key, version, ANSWER), "invalid")
        # An approved version outside every anchor file is never validated by the adapter.
        register(UNANCHORED_INSTRUMENT)
        sql("approver", "SELECT instrument.approve_version(%s)", UNANCHORED_INSTRUMENT)
        self.assertEqual(send(p, "SYN-K02-a-8", UNANCHORED_INSTRUMENT, HYBRID), "invalid")

        self.assertEqual(
            counters(),
            {
                **before,
                ("CNT-06", TEST_INSTRUMENT): 2,
                ("CNT-09", TEST_INSTRUMENT): before[("CNT-09", TEST_INSTRUMENT)] + 1,
                ("CNT-07", TEST_INSTRUMENT): 1,
                ("CNT-09", INSTRUMENT_VERSION): before[("CNT-09", INSTRUMENT_VERSION)] + 1,
                ("CNT-09", None): 4,
            },
        )
        self.assertEqual(responses(), {INSTRUMENT_VERSION: 1, TEST_INSTRUMENT: 2})
        stored = sql(
            "backup",
            "SELECT answers->>'V17' FROM corpus.responses "
            "WHERE campaign = %s AND instrument_version = %s ORDER BY 1",
            CAMPAIGN,
            TEST_INSTRUMENT,
        )
        self.assertEqual(stored, [("AB",), ("hybrid_site",)])
        sql("approver", "SELECT instrument.retire_version(%s)", DRAFT_INSTRUMENT)
        self.assertEqual(closed_instruments(), closed)


V13_CAMPAIGN = "SYN-CAMP-x-v13"
V13_DROP = "SYN-INSTR-x-v13-drop"
V13_ADD = "SYN-INSTR-x-v13-add"
UNSUPPORTED = "SYN-INSTR-x-unsupported"
V13_CODES = next(item for item in ITEMS if item.variable == "V13").codes


def variant(code: str, variable: str, **changes: object) -> bytes:
    items = tuple(
        replace(item, **changes) if item.variable == variable else item  # type: ignore[arg-type]
        for item in ITEMS
    )
    return canonical_instrument_payload(
        items,
        version=code,
        catalog=CATALOG_VERSION,
        dictionary=DICTIONARY_VERSION,
        algorithm=FP_V2,
    )


class VersionRules(unittest.TestCase):
    """R-AC19-01 in PostgreSQL 17: V13 follows the anchored version; no S0 v0.2 fallback."""

    pinned: dict[str, tuple[str, str]]

    @classmethod
    def setUpClass(cls) -> None:
        identity()
        if status() != ("open", None, None, False) or sql(
            "backup", "SELECT count(*) FROM admission.campaigns WHERE code = %s", V13_CAMPAIGN
        ) != [(0,)]:
            raise RuntimeError("Se requiere la fase posterior al reinicio, sin la campaña V13")
        payloads = {
            V13_DROP: variant(
                V13_DROP, "V13", codes=tuple(c for c in V13_CODES if c != "other_unexplained")
            ),
            V13_ADD: variant(V13_ADD, "V13", codes=(*V13_CODES[:-1], "shared_cost", "none")),
            UNSUPPORTED: variant(UNSUPPORTED, "V04", multi=True),  # not representable
        }
        pinned = load_inventory_manifest(
            SCIENTIFIC_ANCHORS, test_anchors=TEST_ANCHORS, test_inventory=TEST_INVENTORY
        )[0]
        # In-process anchors only: no anchor file lists these versions (see module docstring).
        cls.pinned = {
            **pinned,
            **{code: (FP_V2, hashlib.sha256(p).hexdigest()) for code, p in payloads.items()},
        }
        for code, payload in payloads.items():
            register(code, payload)
            sql("approver", "SELECT instrument.approve_version(%s)", code)
        day = sql("backup", "SELECT (clock_timestamp() AT TIME ZONE 'America/Guayaquil')::date")
        sql(
            "operator",
            "SELECT admission.configure_campaign(%s,%s,%s::instrument.synthetic_code[])",
            V13_CAMPAIGN,
            day[0][0],
            list(payloads),
        )
        for role, function in (
            ("operator", "request_transition"),
            ("approver", "approve_transition"),
            ("operator", "apply_transition"),
        ):
            step(role, function, "opening", V13_CAMPAIGN)

    def test_v13_follows_the_anchored_version_in_postgres(self) -> None:
        closed = closed_instruments()

        def go(key: str, version: str, value: object) -> object:
            return send(self.pinned, key, version, {**ANSWER, "V13": value}, V13_CAMPAIGN)

        self.assertEqual(go("SYN-K02-v-1", V13_DROP, ["other_unexplained"]), "invalid")
        self.assertEqual(go("SYN-K02-v-2", V13_DROP, ["ss_contribution"]), "admitted")
        self.assertEqual(go("SYN-K02-v-3", V13_ADD, ["shared_cost", "ss_contribution"]), "admitted")
        self.assertEqual(go("SYN-K02-v-4", V13_ADD, ["shared_cost", "none"]), "invalid")
        # Approved, in the campaign and anchored, but not representable: never validated.
        self.assertEqual(go("SYN-K02-v-5", UNSUPPORTED, "AB"), "invalid")
        self.assertEqual(
            counters(V13_CAMPAIGN),
            {  # value rejections and unvalidated versions both count in CNT-09
                ("CNT-06", V13_DROP): 1,
                ("CNT-09", V13_DROP): 1,
                ("CNT-06", V13_ADD): 1,
                ("CNT-09", V13_ADD): 1,
                ("CNT-09", UNSUPPORTED): 1,
            },
        )
        self.assertEqual(responses(V13_CAMPAIGN), {V13_DROP: 1, V13_ADD: 1})
        stored = sql(
            "backup",
            "SELECT instrument_version, answers->'V13' FROM corpus.responses "
            "WHERE campaign = %s ORDER BY 1",
            V13_CAMPAIGN,
        )
        self.assertEqual(
            stored, [(V13_ADD, ["shared_cost", "ss_contribution"]), (V13_DROP, ["ss_contribution"])]
        )
        self.assertEqual(closed_instruments(), closed)


if __name__ == "__main__":
    unittest.main()
