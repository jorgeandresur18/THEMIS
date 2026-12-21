"""Integration checks for an already migrated, empty, disposable HER-04 database."""

from __future__ import annotations

import hashlib
import os
import unittest
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path

import psycopg
from psycopg.types.json import Jsonb

from themis.research.domain.instrument import (
    CONSENT_VERSION,
    INSTRUMENT_VERSION,
    ITEMS,
)
from themis.research.lifecycle.inventory_manifest import load_inventory_manifest
from themis.research.storage.postgres import PostgresSubmissionStorage
from themis.research.storage.submissions import submit

# Anchors verified by the startup gate that preceded these checks.
PINNED = load_inventory_manifest(Path("/research/anchors.json"))[0]

UNKNOWN_VERSION = "SYN-INSTR-unknown"
ANSWER = dict.fromkeys((item.variable for item in ITEMS), "AB")
ANSWER.update(V16="SE", V06b="SE", V06c="SE")


def sql(role: str, statement: str, *args: object) -> list[tuple[object, ...]]:
    with psycopg.connect(
        host="research-db",
        dbname="themis_research_test",
        user=f"research_{role}",
        password=os.environ[f"RESEARCH_DB_{role.upper()}_PASSWORD"],
    ) as connection:
        with connection.cursor() as cursor:
            cursor.execute(statement, args)
            return cursor.fetchall() if cursor.description else []


def send(
    campaign: str,
    key: str,
    *,
    consent: bool = True,
    version: str = INSTRUMENT_VERSION,
    value_invalid: bool = False,
) -> object:
    digest = hashlib.sha256(key.encode("ascii")).digest()
    fields = (campaign, digest, consent, CONSENT_VERSION, version)
    if value_invalid:
        return sql("app", "SELECT admission.reject_invalid(%s,%s,%s,%s,%s)", *fields)[0][0]
    return sql(
        "app",
        "SELECT admission.admit(%s,%s,%s,%s,%s,%s, sha256(uuid_send(gen_random_uuid())))",
        *fields,
        Jsonb(ANSWER),
    )[0][0]


def transition(campaign: str, action: str) -> None:
    reason = "SYN-REASON-integration"
    sql("operator", "SELECT admission.request_transition(%s,%s,%s)", campaign, action, reason)
    sql("approver", "SELECT admission.approve_transition(%s,%s,%s)", campaign, action, reason)
    sql("operator", "SELECT admission.apply_transition(%s,%s,%s)", campaign, action, reason)


class AdmissionIntegration(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        if os.environ.get("RESEARCH_INTEGRATION_MODE") != "synthetic_test":
            raise RuntimeError("Se requiere un perfil científico desechable explícito")
        database, session, server = sql(
            "backup",
            """SELECT current_database(), session_user,
                current_setting('server_version_num')::integer / 10000""",
        )[0]
        if (database, session, server) != ("themis_research_test", "research_backup", 17):
            raise RuntimeError("Identidad de PostgreSQL no autorizada")
        if sql("backup", "SELECT EXISTS (SELECT FROM admission.campaigns)")[0][0]:
            raise RuntimeError("Se requiere un perfil sin campañas de pruebas anteriores")

    def campaign(self, suffix: str) -> str:
        name = f"SYN-CAMP-{suffix}"
        day = sql("backup", "SELECT (clock_timestamp() AT TIME ZONE 'America/Guayaquil')::date")[0][
            0
        ]
        if not isinstance(day, date):
            self.fail("Fecha de campaña no disponible")
        sql(
            "operator",
            "SELECT admission.configure_campaign(%s,%s,%s::instrument.synthetic_code[])",
            name,
            day,
            [INSTRUMENT_VERSION],
        )
        transition(name, "opening")
        return name

    def counters(self, campaign: str) -> dict[tuple[object, object], object]:
        rows = sql(
            "backup",
            """SELECT code, instrument_version, value FROM admission.counters
                          WHERE campaign = %s""",
            campaign,
        )
        return {(code, version): value for code, version, value in rows}

    def test_precedence_residual_and_retry(self) -> None:
        campaign = self.campaign("precedence")
        self.assertEqual(send(campaign, "SYN-K02-A"), "admitted")
        for invalid_values in (False, True):
            self.assertEqual(
                send(
                    campaign,
                    "SYN-K02-A",
                    consent=False,
                    version=UNKNOWN_VERSION,
                    value_invalid=invalid_values,
                ),
                "duplicate",
            )
            self.assertEqual(
                send(
                    campaign,
                    "SYN-K02-B",
                    consent=False,
                    version=UNKNOWN_VERSION,
                    value_invalid=invalid_values,
                ),
                "consent_missing",
            )
        self.assertEqual(send(campaign, "SYN-K02-B"), "admitted")
        transition(campaign, "early_termination")
        self.assertEqual(
            send(campaign, "SYN-K02-A", version=UNKNOWN_VERSION, value_invalid=True), "closed_early"
        )
        self.assertEqual(
            self.counters(campaign),
            {
                ("CNT-06", INSTRUMENT_VERSION): 2,
                ("CNT-07", None): 2,
                ("CNT-16", None): 2,
                ("CNT-17", None): 1,
            },
        )

    def test_concurrency_does_not_admit_a_duplicate(self) -> None:
        campaign = self.campaign("concurrency")
        with ThreadPoolExecutor(max_workers=6) as pool:
            outcomes = list(pool.map(lambda _: send(campaign, "SYN-K02-concurrent"), range(6)))
        self.assertCountEqual(outcomes, ["admitted", *["duplicate"] * 5])
        self.assertEqual(
            self.counters(campaign),
            {
                ("CNT-06", INSTRUMENT_VERSION): 1,
                ("CNT-07", INSTRUMENT_VERSION): 5,
            },
        )

    def test_only_one_concurrent_admission_when_one_slot_remains(self) -> None:
        campaign = self.campaign("one-slot")
        prefill = sql(
            "app",
            """SELECT admission.admit(
                %s, sha256(convert_to('SYN-K02-prefill-' || n, 'UTF8')), true, %s, %s, %s,
                    sha256(uuid_send(gen_random_uuid()))
            ) FROM generate_series(1, 499) AS series(n)""",
            campaign,
            CONSENT_VERSION,
            INSTRUMENT_VERSION,
            Jsonb(ANSWER),
        )
        self.assertEqual(prefill, [("admitted",)] * 499)
        with ThreadPoolExecutor(max_workers=6) as pool:
            outcomes = list(pool.map(lambda n: send(campaign, f"SYN-K02-last-{n}"), range(6)))
        self.assertCountEqual(outcomes, ["admitted", *["closed_limit"] * 5])
        self.assertEqual(
            self.counters(campaign),
            {
                ("CNT-06", INSTRUMENT_VERSION): 500,
                ("CNT-11", INSTRUMENT_VERSION): 5,
            },
        )

    def test_app_cannot_read_corpus_or_execute_internal_counter_function(self) -> None:
        with self.assertRaises(psycopg.errors.InsufficientPrivilege):
            sql("app", "SELECT * FROM corpus.responses")
        with self.assertRaises(psycopg.errors.InsufficientPrivilege):
            sql("app", "SELECT admission.increment('SYN-CAMP-A',NULL,'CNT-09')")

    def test_ported_validator_and_sqlalchemy_adapter(self) -> None:
        campaign = self.campaign("storage-adapter")
        storage = PostgresSubmissionStorage.disposable(os.environ["RESEARCH_DB_APP_PASSWORD"])
        try:
            for answers, expected in (
                ({**ANSWER, "V08": "SYN-bad"}, "invalid"),
                (ANSWER, "admitted"),
            ):
                self.assertEqual(
                    submit(
                        storage,
                        versions=storage.anchored_versions(PINNED),
                        campaign=campaign,
                        k02="SYN-K02-adapter",
                        consent_affirmed=True,
                        consent_version=CONSENT_VERSION,
                        instrument_version=INSTRUMENT_VERSION,
                        answers=answers,
                    ),
                    expected,
                )
        finally:
            storage.close()
        self.assertEqual(
            self.counters(campaign),
            {
                ("CNT-06", INSTRUMENT_VERSION): 1,
                ("CNT-09", INSTRUMENT_VERSION): 1,
            },
        )


if __name__ == "__main__":
    unittest.main()
