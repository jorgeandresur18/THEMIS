"""Complementary HER-04 integration checks for the disposable scientific database.

Run after ``check_postgres.py`` on the same migrated and provisioned cluster. The bootstrap
role ``research_admin`` is used only as a test fixture, to move a deadline forward, to hold
a campaign lock or to inject a fault; every evaluated operation runs as an operational role.
Synthetic data only.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import threading
import time
import unittest
from datetime import date
from pathlib import Path
from typing import cast

import psycopg
from psycopg.types.json import Jsonb

from themis.research.domain.instrument import CONSENT_VERSION, INSTRUMENT_VERSION, ITEMS
from themis.research.lifecycle.inventory_manifest import load_inventory_manifest
from themis.research.storage.postgres import PostgresSubmissionStorage, ResearchStorageError
from themis.research.storage.submissions import submit

# Anchors verified by the startup gate that preceded these checks.
PINNED = load_inventory_manifest(Path("/research/anchors.json"))[0]

HISTORICAL = "SYN-INSTR-S0-v0.1"
ANSWER = dict.fromkeys((item.variable for item in ITEMS), "AB")
ANSWER.update(V16="SE", V06b="SE", V06c="SE")
ROLES = ("app", "operator", "approver", "analyst", "backup", "migrator")
REASON = "SYN-REASON-extended"


def connect(role: str) -> psycopg.Connection[tuple[object, ...]]:
    # MNE-09: the analyst is read-only by default (init-research.sh). These checks evaluate
    # the privilege layer, so that default is lifted for the session; check_snapshots.py
    # verifies the default itself.
    options = "-c default_transaction_read_only=off" if role == "analyst" else ""
    return psycopg.connect(
        host="research-db",
        dbname="themis_research_test",
        user=f"research_{role}",
        password=os.environ[f"RESEARCH_DB_{role.upper()}_PASSWORD"],
        options=options,
    )


def sql(role: str, statement: str, *args: object) -> list[tuple[object, ...]]:
    with connect(role) as connection, connection.cursor() as cursor:
        cursor.execute(statement, args)
        return cursor.fetchall() if cursor.description else []


def digest(key: str) -> bytes:
    return hashlib.sha256(key.encode("ascii")).digest()


def send(
    campaign: str, key: str, *, version: str = INSTRUMENT_VERSION, consent: bool = True
) -> object:
    return sql(
        "app",
        "SELECT admission.admit(%s,%s,%s,%s,%s,%s, sha256(uuid_send(gen_random_uuid())))",
        campaign,
        digest(key),
        consent,
        CONSENT_VERSION,
        version,
        Jsonb(ANSWER),
    )[0][0]


def transition(campaign: str, action: str) -> None:
    sql("operator", "SELECT admission.request_transition(%s,%s,%s)", campaign, action, REASON)
    sql("approver", "SELECT admission.approve_transition(%s,%s,%s)", campaign, action, REASON)
    sql("operator", "SELECT admission.apply_transition(%s,%s,%s)", campaign, action, REASON)


def today() -> date:
    day = sql("backup", "SELECT (clock_timestamp() AT TIME ZONE 'America/Guayaquil')::date")[0][0]
    assert isinstance(day, date)
    return day


def campaign(
    suffix: str, versions: tuple[str, ...] = (INSTRUMENT_VERSION,), *, open_it: bool = True
) -> str:
    name = f"SYN-CAMP-x-{suffix}"
    sql(
        "operator",
        "SELECT admission.configure_campaign(%s,%s,%s::instrument.synthetic_code[])",
        name,
        today(),
        list(versions),
    )
    if open_it:
        transition(name, "opening")
    return name


def counters(name: str) -> dict[tuple[object, object], object]:
    rows = sql(
        "backup",
        "SELECT code, instrument_version, value FROM admission.counters WHERE campaign = %s",
        name,
    )
    return {(code, version): value for code, version, value in rows}


def state(name: str) -> tuple[object, ...]:
    return sql(
        "backup",
        "SELECT status, pause_reason, close_reason FROM admission.campaigns WHERE code = %s",
        name,
    )[0]


def stored(name: str) -> tuple[object, object]:
    responses = sql("backup", "SELECT count(*) FROM corpus.responses WHERE campaign = %s", name)
    keys = sql("backup", "SELECT count(*) FROM admission.submission_keys WHERE campaign = %s", name)
    return responses[0][0], keys[0][0]


def expire_in(name: str, seconds: float) -> None:
    # Fixture only: shorten the deadline of a disposable campaign.
    sql(
        "admin",
        "UPDATE admission.campaigns SET deadline = clock_timestamp() + "
        "make_interval(secs => %s) WHERE code = %s",
        seconds,
        name,
    )


class ExtendedAdmission(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        if os.environ.get("RESEARCH_INTEGRATION_MODE") != "synthetic_test":
            raise RuntimeError("Se requiere un perfil científico desechable explícito")
        identity = sql(
            "admin",
            """SELECT current_database(), session_user,
            current_setting('server_version_num')::integer / 10000""",
        )[0]
        if identity != ("themis_research_test", "research_admin", 17):
            raise RuntimeError("Identidad de PostgreSQL no autorizada")
        if sql(
            "backup",
            "SELECT EXISTS (SELECT FROM admission.campaigns WHERE code LIKE 'SYN-CAMP-x-%%')",
        )[0][0]:
            raise RuntimeError("Se requiere un perfil sin campañas complementarias previas")

    # --- Deadline -----------------------------------------------------------------------

    def test_deadline_expiry_closes_and_counts_without_storing(self) -> None:
        name = campaign("deadline")
        self.assertEqual(send(name, "SYN-K02-before"), "admitted")
        expire_in(name, 0.5)
        time.sleep(1.0)
        self.assertEqual(send(name, "SYN-K02-after-1"), "deadline")
        self.assertEqual(state(name), ("closed", None, "deadline"))
        self.assertEqual(send(name, "SYN-K02-after-2"), "closed_deadline")
        self.assertEqual(
            sql("app", "SELECT admission.record_event(%s,%s,'CNT-02')", name, INSTRUMENT_VERSION)[
                0
            ][0],
            "not_open",
        )
        self.assertEqual(
            counters(name),
            {
                ("CNT-06", INSTRUMENT_VERSION): 1,
                ("CNT-12", INSTRUMENT_VERSION): 2,
            },
        )
        self.assertEqual(stored(name), (1, 1))
        transitions = sql(
            "backup",
            "SELECT from_status, to_status, reason FROM "
            "admission.campaign_transitions WHERE campaign = %s "
            "ORDER BY occurred_at",
            name,
        )
        self.assertEqual(transitions[-1], ("open", "closed", "deadline"))

    def test_deadline_passing_while_waiting_for_the_campaign_lock(self) -> None:
        name = campaign("lock-wait")
        expire_in(name, 1.0)
        outcome: list[object] = []
        with connect("admin") as holder:
            holder.execute("SELECT 1 FROM admission.campaigns WHERE code = %s FOR UPDATE", (name,))
            worker = threading.Thread(target=lambda: outcome.append(send(name, "SYN-K02-waiting")))
            worker.start()
            time.sleep(2.0)
            self.assertTrue(worker.is_alive(), "La admisión debía esperar el bloqueo")
            holder.commit()
        worker.join(30)
        self.assertEqual(outcome, ["deadline"])
        self.assertEqual(counters(name), {("CNT-12", INSTRUMENT_VERSION): 1})
        self.assertEqual(stored(name), (0, 0))

    def test_deadline_while_paused(self) -> None:
        name = campaign("paused-deadline")
        sql("operator", "SELECT admission.pause_campaign(%s,'pause')", name)
        self.assertEqual(send(name, "SYN-K02-paused"), "paused")
        expire_in(name, 0.5)
        time.sleep(1.0)
        self.assertEqual(send(name, "SYN-K02-paused-late"), "deadline")
        self.assertEqual(state(name), ("closed", None, "deadline"))
        self.assertEqual(counters(name), {("CNT-12", INSTRUMENT_VERSION): 1})

    # --- Limit and states --------------------------------------------------------------

    def test_limit_closes_campaign_and_later_submissions_are_counted(self) -> None:
        name = campaign("limit")
        result = sql(
            "app",
            """SELECT admission.admit(
                %s, sha256(convert_to('SYN-K02-limit-' || n, 'UTF8')), true, %s, %s, %s,
                    sha256(uuid_send(gen_random_uuid()))
            ) FROM generate_series(1, 500) AS series(n)""",
            name,
            CONSENT_VERSION,
            INSTRUMENT_VERSION,
            Jsonb(ANSWER),
        )
        self.assertEqual(result, [("admitted",)] * 500)
        self.assertEqual(state(name), ("closed", None, "limit"))
        self.assertEqual(send(name, "SYN-K02-limit-1"), "closed_limit")
        self.assertEqual(send(name, "SYN-K02-limit-new"), "closed_limit")
        self.assertEqual(
            counters(name),
            {
                ("CNT-06", INSTRUMENT_VERSION): 500,
                ("CNT-11", INSTRUMENT_VERSION): 2,
            },
        )
        self.assertEqual(stored(name), (500, 500))

    def test_draft_unknown_campaign_and_record_event(self) -> None:
        draft = campaign("draft", open_it=False)
        self.assertEqual(send(draft, "SYN-K02-draft"), "not_open")
        self.assertEqual(send("SYN-CAMP-x-missing", "SYN-K02-missing"), "not_open")
        self.assertEqual(counters(draft), {})
        name = campaign("events")
        record = "SELECT admission.record_event(%s,%s,%s,%s)"
        self.assertEqual(
            sql("app", record, name, INSTRUMENT_VERSION, "CNT-01c", "CH-01")[0][0], "recorded"
        )
        self.assertEqual(
            sql("app", record, name, INSTRUMENT_VERSION, "CNT-02", None)[0][0], "recorded"
        )
        for version, code, channel in (
            ("SYN-INSTR-unknown", "CNT-02", None),
            (INSTRUMENT_VERSION, "CNT-06", None),
            (INSTRUMENT_VERSION, "CNT-01c", None),
            (INSTRUMENT_VERSION, "CNT-02", "CH-01"),
        ):
            self.assertEqual(sql("app", record, name, version, code, channel)[0][0], "invalid")
        self.assertEqual(
            counters(name),
            {
                ("CNT-01c", INSTRUMENT_VERSION): 1,
                ("CNT-02", INSTRUMENT_VERSION): 1,
            },
        )

    def test_retired_version_is_recognized_but_not_admitted(self) -> None:
        name = campaign("retired", (INSTRUMENT_VERSION, HISTORICAL))
        self.assertEqual(send(name, "SYN-K02-retired", version=HISTORICAL), "invalid")
        self.assertEqual(send(name, "SYN-K02-unknown", version="SYN-INSTR-unknown"), "invalid")
        self.assertEqual(
            counters(name),
            {
                ("CNT-09", HISTORICAL): 1,
                ("CNT-09", None): 1,
            },
        )
        self.assertEqual(stored(name), (0, 0))

    def test_campaign_with_only_retired_version_cannot_open(self) -> None:
        name = campaign("only-retired", (HISTORICAL,), open_it=False)
        sql("operator", "SELECT admission.request_transition(%s,'opening',%s)", name, REASON)
        sql("approver", "SELECT admission.approve_transition(%s,'opening',%s)", name, REASON)
        with self.assertRaises(psycopg.errors.RaiseException):
            sql("operator", "SELECT admission.apply_transition(%s,'opening',%s)", name, REASON)
        self.assertEqual(state(name), ("draft", None, None))

    def test_quality_flags_and_key_storage_only_on_admission(self) -> None:
        name = campaign("flags")
        self.assertEqual(send(name, "SYN-K02-flags"), "admitted")
        self.assertEqual(send(name, "SYN-K02-noconsent", consent=False), "consent_missing")
        flags = sql(
            "backup", "SELECT quality_flags FROM corpus.responses WHERE campaign = %s", name
        )
        self.assertEqual(flags, [({"Q01": False, "Q02": None},)])
        keys = sql(
            "backup", "SELECT digest FROM admission.submission_keys WHERE campaign = %s", name
        )
        self.assertEqual(keys, [(digest("SYN-K02-flags"),)])

    # --- Transitions and segregation of duties ------------------------------------------

    def test_transitions_require_independent_approval(self) -> None:
        name = campaign("segregation", open_it=False)
        with self.assertRaises(psycopg.errors.InsufficientPrivilege):
            sql("operator", "SELECT admission.approve_transition(%s,'opening',%s)", name, REASON)
        with self.assertRaises(psycopg.errors.RaiseException):
            sql("operator", "SELECT admission.apply_transition(%s,'opening',%s)", name, REASON)
        sql("operator", "SELECT admission.request_transition(%s,'opening',%s)", name, REASON)
        with self.assertRaises(psycopg.errors.RaiseException):
            sql("operator", "SELECT admission.apply_transition(%s,'opening',%s)", name, REASON)
        with self.assertRaises(psycopg.errors.InsufficientPrivilege):
            sql("approver", "SELECT admission.apply_transition(%s,'opening',%s)", name, REASON)
        with self.assertRaises(psycopg.errors.RaiseException):
            sql(
                "approver",
                "SELECT admission.approve_transition(%s,'opening',%s)",
                name,
                "SYN-REASON-other",
            )
        sql("approver", "SELECT admission.approve_transition(%s,'opening',%s)", name, REASON)
        sql("operator", "SELECT admission.apply_transition(%s,'opening',%s)", name, REASON)
        self.assertEqual(state(name), ("open", None, None))
        row = sql(
            "backup",
            "SELECT actor, approved_by, recorded_reason FROM "
            "admission.campaign_transitions WHERE campaign = %s",
            name,
        )
        self.assertEqual(row, [("research_operator", "research_approver", REASON)])

    def test_immediate_stop_requires_correction_before_resumption(self) -> None:
        name = campaign("immediate-stop")
        sql("operator", "SELECT admission.pause_campaign(%s,'immediate_stop')", name)
        with self.assertRaises(psycopg.errors.RaiseException):
            sql("operator", "SELECT admission.request_transition(%s,'resumption',%s)", name, REASON)
        with self.assertRaises(psycopg.errors.InsufficientPrivilege):
            sql(
                "operator",
                "SELECT admission.correct_campaign(%s,%s,%s,%s)",
                name,
                INSTRUMENT_VERSION,
                HISTORICAL,
                "SYN-DEV-01",
            )
        with self.assertRaises(psycopg.errors.RaiseException):
            # Replacement must be an approved instrument; the historical one is retired.
            sql(
                "approver",
                "SELECT admission.correct_campaign(%s,%s,%s,%s)",
                name,
                INSTRUMENT_VERSION,
                HISTORICAL,
                "SYN-DEV-01",
            )
        self.assertEqual(state(name), ("paused", "immediate_stop", None))
        self.assertEqual(send(name, "SYN-K02-stopped"), "paused")
        self.assertEqual(counters(name), {})

    def test_early_termination_is_final(self) -> None:
        name = campaign("early")
        transition(name, "early_termination")
        self.assertEqual(state(name), ("closed", None, "early_termination"))
        with self.assertRaises(psycopg.errors.RaiseException):
            sql("operator", "SELECT admission.request_transition(%s,'resumption',%s)", name, REASON)
        self.assertEqual(send(name, "SYN-K02-early"), "closed_early")
        self.assertEqual(counters(name), {("CNT-17", INSTRUMENT_VERSION): 1})

    def test_closed_is_terminal_for_every_close_reason(self) -> None:
        # ADR-0021 test 21 and AC-19: closed -> paused and closed -> open are refused.
        for status in ("limit", "deadline", "early"):
            with self.subTest(close=status):
                name = build(status)
                before = (state(name), self.transitions(name), counters(name))
                for statement, args in (
                    ("SELECT admission.pause_campaign(%s,'pause')", ()),
                    ("SELECT admission.pause_campaign(%s,'immediate_stop')", ()),
                    ("SELECT admission.request_transition(%s,'resumption',%s)", (REASON,)),
                    ("SELECT admission.request_transition(%s,'opening',%s)", (REASON,)),
                    ("SELECT admission.request_transition(%s,'early_termination',%s)", (REASON,)),
                ):
                    with self.assertRaises(psycopg.errors.RaiseException):
                        sql("operator", statement, name, *args)
                with self.assertRaises(psycopg.errors.RaiseException):
                    sql(
                        "approver",
                        "SELECT admission.correct_campaign(%s,%s,%s,%s)",
                        name,
                        INSTRUMENT_VERSION,
                        INSTRUMENT_VERSION,
                        "SYN-DEV-closed",
                    )
                with self.assertRaises(psycopg.errors.UniqueViolation):
                    sql(
                        "operator",
                        "SELECT admission.configure_campaign("
                        "%s,%s,%s::instrument.synthetic_code[])",
                        name,
                        today(),
                        [INSTRUMENT_VERSION],
                    )
                self.assertEqual((state(name), self.transitions(name), counters(name)), before)

    def test_plain_pause_resumes_with_independent_approval(self) -> None:
        name = campaign("pause-resume")
        self.assertEqual(send(name, "SYN-K02-pr-1"), "admitted")
        sql("operator", "SELECT admission.pause_campaign(%s,'pause')", name)
        self.assertEqual(send(name, "SYN-K02-pr-2"), "paused")
        sql("operator", "SELECT admission.request_transition(%s,'resumption',%s)", name, REASON)
        with self.assertRaises(psycopg.errors.RaiseException):
            sql("operator", "SELECT admission.apply_transition(%s,'resumption',%s)", name, REASON)
        sql("approver", "SELECT admission.approve_transition(%s,'resumption',%s)", name, REASON)
        sql("operator", "SELECT admission.apply_transition(%s,'resumption',%s)", name, REASON)
        self.assertEqual(state(name), ("open", None, None))
        self.assertEqual(send(name, "SYN-K02-pr-2"), "admitted")
        self.assertEqual(
            self.transitions(name)[-2:],
            [
                ("open", "paused", "pause", "research_operator", None),
                ("paused", "open", "resumption", "research_operator", "research_approver"),
            ],
        )

    @staticmethod
    def transitions(name: str) -> list[tuple[object, ...]]:
        return sql(
            "backup",
            "SELECT from_status, to_status, reason, actor, approved_by FROM "
            "admission.campaign_transitions WHERE campaign = %s "
            "ORDER BY occurred_at",
            name,
        )

    # --- Atomicity -----------------------------------------------------------------------

    def test_failure_after_storing_rolls_back_the_whole_admission(self) -> None:
        name = campaign("rollback")
        self.assertEqual(send(name, "SYN-K02-ok"), "admitted")
        before = (counters(name), stored(name), state(name))
        # Fixture only: a fault in the counter step, after the response and key inserts.
        sql(
            "admin",
            """
            CREATE FUNCTION ops.syn_fault() RETURNS trigger LANGUAGE plpgsql
                SET search_path = pg_catalog AS $$
            BEGIN RAISE EXCEPTION 'SYN fault injection'; END $$;
            CREATE TRIGGER syn_fault BEFORE INSERT OR UPDATE ON admission.counters
                FOR EACH ROW EXECUTE FUNCTION ops.syn_fault();
        """,
        )
        storage = PostgresSubmissionStorage.disposable(os.environ["RESEARCH_DB_APP_PASSWORD"])
        try:
            with self.assertRaises(psycopg.errors.RaiseException):
                send(name, "SYN-K02-fault")
            with self.assertRaises(ResearchStorageError) as caught:
                submit(
                    storage,
                    versions=storage.anchored_versions(PINNED),
                    campaign=name,
                    k02="SYN-K02-fault-adapter",
                    consent_affirmed=True,
                    consent_version=CONSENT_VERSION,
                    instrument_version=INSTRUMENT_VERSION,
                    answers=ANSWER,
                )
            message = str(caught.exception)
            self.assertNotIn("SYN-K02", message)
            self.assertNotIn("SYN fault", message)
            self.assertIsNone(caught.exception.__cause__)
        finally:
            storage.close()
            sql(
                "admin",
                "DROP TRIGGER syn_fault ON admission.counters; DROP FUNCTION ops.syn_fault()",
            )
        self.assertEqual((counters(name), stored(name), state(name)), before)
        self.assertEqual(send(name, "SYN-K02-fault"), "admitted")

    def test_admission_requires_read_committed(self) -> None:
        name = campaign("isolation")
        with connect("app") as connection:
            connection.isolation_level = psycopg.IsolationLevel.SERIALIZABLE
            with self.assertRaises(psycopg.errors.RaiseException):
                connection.execute(
                    "SELECT admission.admit(%s,%s,true,%s,%s,%s,"
                    " sha256(uuid_send(gen_random_uuid())))",
                    (
                        name,
                        digest("SYN-K02-iso"),
                        CONSENT_VERSION,
                        INSTRUMENT_VERSION,
                        Jsonb(ANSWER),
                    ),
                )
        self.assertEqual(stored(name), (0, 0))


class Privileges(unittest.TestCase):
    """Least privilege of each login role, and immutability of versioned records."""

    def test_login_roles_have_no_cluster_privileges(self) -> None:
        rows = sql(
            "admin",
            """SELECT rolname FROM pg_roles WHERE rolname LIKE 'research_%%'
            AND rolname <> 'research_admin'
            AND (rolsuper OR rolcreaterole OR rolcreatedb OR rolreplication OR rolbypassrls)""",
        )
        self.assertEqual(rows, [])

    def test_function_execute_matrix(self) -> None:
        rows = sql(
            "admin",
            """
            SELECT n.nspname || '.' || p.proname, r.rolname
            FROM pg_proc p JOIN pg_namespace n ON n.oid = p.pronamespace
            CROSS JOIN pg_roles r
            WHERE n.nspname IN ('instrument', 'admission', 'ops', 'snapshot', 'aggregate',
                                'withdrawal')
              AND r.rolname IN ('research_app', 'research_operator', 'research_approver',
                                'research_analyst', 'research_backup', 'research_importer')
              AND has_function_privilege(r.oid, p.oid, 'EXECUTE')
            ORDER BY 1, 2""",
        )
        self.assertEqual(
            set(rows),
            {
                # MNE-09 (ADR-0024): only the operator freezes a snapshot.
                ("snapshot.freeze", "research_operator"),
                # MNE-11 (ADR-0026): the form requests a withdrawal; only the operator lists
                # and applies them; only the analyst registers a verified publication.
                ("withdrawal.request", "research_app"),
                ("withdrawal.pending", "research_operator"),
                ("withdrawal.apply", "research_operator"),
                ("snapshot.record_publication", "research_analyst"),
                # 024-F.1 E2 (r0005, ADR-0027): the form asks the status of an earlier
                # submission; only the operator reads the aggregate failure signal (U2).
                ("admission.submission_status", "research_app"),
                ("withdrawal.failure_windows", "research_operator"),
                # HER-10b (r0006 since 024-F.28): the operator fixes the snapshot of a draft S1
                # campaign; the form only reads it for the opening.
                ("admission.register_selector", "research_operator"),
                ("admission.selector_pin", "research_app"),
                # HER-05 (ADR-0023 §7, AC23-08): batch functions only for the importer.
                ("admission.batch_status", "research_importer"),
                ("admission.batch_capacity", "research_importer"),
                ("admission.admit_batch", "research_importer"),
                ("admission.admit", "research_app"),
                ("admission.reject_invalid", "research_app"),
                ("admission.record_event", "research_app"),
                ("admission.configure_campaign", "research_operator"),
                ("admission.request_transition", "research_operator"),
                ("admission.apply_transition", "research_operator"),
                ("admission.pause_campaign", "research_operator"),
                ("admission.approve_transition", "research_approver"),
                ("admission.correct_campaign", "research_approver"),
                ("instrument.register_algorithm", "research_operator"),
                ("instrument.register_version", "research_operator"),
                ("instrument.register_retired_code", "research_approver"),
                ("instrument.approve_version", "research_approver"),
                ("instrument.retire_version", "research_approver"),
                # 027 (r0007, R-E2-1 and R-E2-2): the operator purges failure windows and closes
                # the withdrawals of a closed campaign (missing from this list until 041).
                ("withdrawal.purge_failed_attempts", "research_operator"),
                ("withdrawal.close_campaign", "research_operator"),
                # 041 (r0010, ADR-0033): every process reads the dataset profile at startup.
                ("instrument.dataset_profile", "research_app"),
                ("instrument.dataset_profile", "research_operator"),
                ("instrument.dataset_profile", "research_approver"),
                ("instrument.dataset_profile", "research_backup"),
            },
        )
        public = sql(
            "admin",
            """SELECT count(*) FROM pg_proc p
            JOIN pg_namespace n ON n.oid = p.pronamespace
            WHERE n.nspname IN ('instrument', 'admission', 'ops', 'snapshot', 'aggregate',
                                'withdrawal')
              AND has_function_privilege('public', p.oid, 'EXECUTE')""",
        )
        self.assertEqual(public, [(0,)])

    def test_panel_monitor_role_reaches_only_the_aggregate_functions(self) -> None:
        # 053 (r0011, ADR-0035, RR-053-1): research_monitor executes only the aggregate functions
        # of schema monitor and the profile check; no table, sequence or other function. 056
        # (r0012) adds shape and indicator; cd_class, which they call, is granted to nobody.
        functions = sql(
            "admin",
            """
            SELECT n.nspname || '.' || p.proname FROM pg_proc p
            JOIN pg_namespace n ON n.oid = p.pronamespace
            WHERE n.nspname NOT IN ('pg_catalog', 'information_schema')
              AND has_function_privilege('research_monitor', p.oid, 'EXECUTE')
            ORDER BY 1""",
        )
        self.assertEqual(
            [row[0] for row in functions],
            [
                "instrument.dataset_profile",
                "monitor.campaigns",
                "monitor.counters",
                "monitor.indicator",
                "monitor.marginal",
                "monitor.shape",
                "monitor.totals",
            ],
        )
        self.assertEqual(
            sql(
                "admin",
                "SELECT has_function_privilege('research_monitor', "
                "'monitor.cd_class(text, jsonb)', 'EXECUTE'), has_function_privilege("
                "'public', 'monitor.cd_class(text, jsonb)', 'EXECUTE')",
            ),
            [(False, False)],
        )
        tables = sql(
            "admin",
            """
            SELECT count(*) FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
            WHERE n.nspname NOT IN ('pg_catalog', 'information_schema')
              AND c.relkind IN ('r', 'p', 'v', 'm', 'S', 'f')
              AND (has_table_privilege('research_monitor', c.oid, 'SELECT')
                   OR has_table_privilege('research_monitor', c.oid, 'INSERT')
                   OR has_table_privilege('research_monitor', c.oid, 'UPDATE')
                   OR has_table_privilege('research_monitor', c.oid, 'DELETE'))""",
        )
        self.assertEqual(tables, [(0,)])
        role = sql(
            "admin",
            """SELECT rolinherit, rolsuper, rolcreaterole, rolcreatedb, rolbypassrls,
                      pg_has_role('research_monitor', 'pg_read_all_data', 'MEMBER'),
                      'default_transaction_read_only=on' = ANY(
                          SELECT unnest(setconfig) FROM pg_db_role_setting
                          WHERE setrole = r.oid AND setdatabase = 0)
               FROM pg_roles r WHERE rolname = 'research_monitor'""",
        )
        self.assertEqual(role, [(False, False, False, False, False, False, True)])

    def test_panel_functions_refuse_variables_outside_their_closed_lists(self) -> None:
        # 056: the canton, technical columns and unknown names stay out; one variable per call.
        with connect("admin") as connection, connection.cursor() as cursor:
            cursor.execute("SET ROLE research_monitor")
            for call, argument in (
                ("monitor.marginal", "V16"),
                ("monitor.marginal", "K02"),
                ("monitor.marginal", "organisation_ref"),
                ("monitor.shape", "V05"),
                ("monitor.indicator", "CD-1"),
                ("monitor.indicator", "E1"),
            ):
                cursor.execute("SAVEPOINT s")
                with self.assertRaises(psycopg.errors.InvalidParameterValue, msg=argument):
                    cursor.execute(f"SELECT * FROM {call}(%s)", (argument,))
                cursor.execute("ROLLBACK TO SAVEPOINT s")
            for variable in ("V05", "V13", "V14_04", "P18", "PAR", "V06a_P"):
                cursor.execute("SELECT count(*) FROM monitor.marginal(%s)", (variable,))
            cursor.execute("SELECT count(*) FROM monitor.indicator('CD-4')")
            cursor.execute("SAVEPOINT s")
            with self.assertRaises(psycopg.errors.InsufficientPrivilege):
                cursor.execute("SELECT monitor.cd_class('CD-3', %s)", (Jsonb({"V04": "other"}),))
            cursor.execute("ROLLBACK TO SAVEPOINT s")
            cursor.execute("RESET ROLE")

    def test_panel_classes_match_the_python_derivation(self) -> None:
        # 056: monitor.cd_class classifies CD-3, CD-4 and CD-5 like rules.derive, on every
        # combination of their inputs (codes of S1 v0.4 and every admitted state), with the
        # indeterminate class split by whether an input was omitted (OM, AB) or only unknown.
        from itertools import product

        from themis.research.domain.catalog import syn_cat_v1
        from themis.research.domain.instrument import S1_V04_ITEMS, S1_VARIABLES
        from themis.research.domain.rules import IND, NAP, derive, presentation_condition

        items = {i.variable: i for i in S1_V04_ITEMS if i.variable not in S1_VARIABLES}
        cat = syn_cat_v1()

        def values(variable: str) -> list[object]:
            item = items[variable]
            if item.multi:
                sets: list[object] = [["ss_contribution"], ["other_explained"], ["none"]]
                sets.append(["ss_contribution", "other_unexplained"])
                return sets + sorted(item.states)
            return [*item.codes, *sorted(item.states)]

        def expected(code: str, record: dict[str, object]) -> str:
            derived = derive(record, cat, items)
            result = {"CD-3": derived.CD3, "CD-4": derived.CD4, "CD-5": derived.CD5}[code]
            if result == NAP:
                return "NAP"
            if result != IND:
                return result
            inputs = {
                "CD-3": ("V04", "V05"),
                "CD-4": ("V06a", "V06b", "V06c"),
                "CD-5": ("V13", "V06a"),
            }[code]
            omitted = any(record[v] in ("OM", "AB") for v in inputs)
            return "I_OMIT" if omitted else "I_UNK"

        base: dict[str, object] = {v: "OM" for v in items}
        base.update(V02="multi_province", V16="SE")
        cases: list[tuple[str, dict[str, object]]] = []
        for v04, v05 in product(values("V04"), values("V05")):
            cases.append(("CD-3", {**base, "V04": v04, "V05": v05}))
        for v06a, v06b, v06c in product(values("V06a"), values("V06b"), values("V06c")):
            record = {**base, "V06a": v06a, "V06b": v06b, "V06c": v06c}
            # Only admissible records: the skips of V06b and V06c as validate_record applies them
            # (RL-04 c); derive() presumes a valid record.
            if all(
                presentation_condition(v, record, cat) == (record[v] != "SE")
                for v in ("V06b", "V06c")
            ):
                cases.append(("CD-4", record))
        for v13, v06a in product(values("V13"), values("V06a")):
            cases.append(("CD-5", {**base, "V13": v13, "V06a": v06a}))
        with connect("admin") as connection, connection.cursor() as cursor:
            for code, record in cases:
                cursor.execute("SELECT monitor.cd_class(%s, %s)", (code, Jsonb(record)))
                row = cursor.fetchone()
                self.assertEqual(row[0] if row else None, expected(code, record), (code, record))
        for code in ("CD-3", "CD-4", "CD-5"):
            self.assertGreater(sum(1 for c, _ in cases if c == code), 20, code)

    def test_microdata_role_reaches_only_its_functions(self) -> None:
        # 057 (r0013, ADR-0036): research_microdata executes the four microdata functions and the
        # profile check; no table, sequence or other function. The rows behind them and the
        # withdrawal watermark are granted to nobody.
        functions = sql(
            "admin",
            """
            SELECT n.nspname || '.' || p.proname FROM pg_proc p
            JOIN pg_namespace n ON n.oid = p.pronamespace
            WHERE n.nspname NOT IN ('pg_catalog', 'information_schema')
              AND has_function_privilege('research_microdata', p.oid, 'EXECUTE')
            ORDER BY 1""",
        )
        self.assertEqual(
            [row[0] for row in functions],
            [
                "instrument.dataset_profile",
                "microdata.exports",
                "microdata.response",
                "microdata.responses",
                "microdata.seal",
            ],
        )
        tables = sql(
            "admin",
            """
            SELECT count(*) FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
            WHERE n.nspname NOT IN ('pg_catalog', 'information_schema')
              AND c.relkind IN ('r', 'v', 'm', 'p', 'S')
              AND (has_table_privilege('research_microdata', c.oid, 'SELECT')
                   OR has_table_privilege('research_microdata', c.oid, 'INSERT')
                   OR has_table_privilege('research_microdata', c.oid, 'UPDATE')
                   OR has_table_privilege('research_microdata', c.oid, 'DELETE'))""",
        )
        self.assertEqual(tables, [(0,)])
        for function in ("microdata.rows()", "microdata.watermark()"):
            self.assertEqual(
                sql(
                    "admin",
                    "SELECT has_function_privilege('research_microdata', %s, 'EXECUTE'), "
                    "has_function_privilege('public', %s, 'EXECUTE')",
                    function,
                    function,
                ),
                [(False, False)],
                function,
            )
        self.assertEqual(
            sql(
                "admin",
                """SELECT rolinherit, rolsuper, rolcreaterole, rolcreatedb, rolbypassrls,
                          pg_has_role('research_microdata', 'pg_read_all_data', 'MEMBER')
                   FROM pg_roles WHERE rolname = 'research_microdata'""",
            ),
            [(False, False, False, False, False, False)],
        )

    def test_microdata_serve_answers_without_keys_and_record_every_read(self) -> None:
        # 057: a pseudonym, the versions and the answers; never the response key, the submission
        # key, the organisation reference, the campaign or the arrival order. Every call leaves
        # one append-only access_log row; an export is sealed with its digest in the same
        # transaction, once.
        name = campaign("microdata")
        for i in range(3):
            self.assertEqual(send(name, f"SYN-K02-microdata-{i}"), "admitted")
        account = "research_admin-001"
        with connect("admin") as connection, connection.cursor() as cursor:
            cursor.execute("SET ROLE research_microdata")
            cursor.execute("SELECT * FROM microdata.responses(%s, 'list')", (account,))
            columns = [c.name for c in cursor.description or ()]
            rows = cursor.fetchall()
            self.assertEqual(columns, ["pseudonym", "instrument", "consent", "answers"])
            pseudonyms = [str(r[0]) for r in rows]
            self.assertEqual(pseudonyms, sorted(pseudonyms))
            self.assertTrue(all(re.fullmatch(r"[0-9a-f]{16}", p) for p in pseudonyms))
            ours = [r for r in rows if r[3] == ANSWER]
            self.assertGreaterEqual(len(ours), 3)
            for row in rows:
                answers = row[3]
                assert isinstance(answers, dict)
                self.assertFalse({"K01", "K02", "M02", "organisation_ref"} & set(answers))
            text = json.dumps(rows, default=str)
            self.assertNotIn("SYN-CAMP-", text)
            self.assertNotIn("SYN-K02-", text)
            cursor.execute(
                "SELECT * FROM microdata.response(%s, %s)", (account, pseudonyms[0])
            )
            self.assertEqual([str(r[0]) for r in cursor.fetchall()], [pseudonyms[0]])
            for call, args, error in (
                ("microdata.response(%s, %s)", (account, "nope"), "InvalidParameterValue"),
                ("microdata.responses(%s, %s)", (account, "view"), "InvalidParameterValue"),
                ("microdata.responses(%s, %s)", ("someone", "list"), "CheckViolation"),
                ("microdata.seal(%s, %s)", (account, "0" * 64), "InvalidParameterValue"),
            ):
                cursor.execute("SAVEPOINT s")
                with self.assertRaises(getattr(psycopg.errors, error), msg=call):
                    cursor.execute(f"SELECT * FROM {call}", args)
                cursor.execute("ROLLBACK TO SAVEPOINT s")
            cursor.execute("SELECT count(*) FROM microdata.responses(%s, 'export')", (account,))
            exported = cursor.fetchone()
            cursor.execute("SELECT microdata.seal(%s, %s)", (account, "a" * 64))
            sealed = cursor.fetchone()
            self.assertIsNotNone(sealed)
            cursor.execute("SAVEPOINT s")
            with self.assertRaises(psycopg.errors.UniqueViolation):
                cursor.execute("SELECT microdata.seal(%s, %s)", (account, "b" * 64))
            cursor.execute("ROLLBACK TO SAVEPOINT s")
            cursor.execute("SELECT rows, digest, obsolete FROM microdata.exports() LIMIT 1")
            self.assertEqual(cursor.fetchone(), (exported[0] if exported else None, "a" * 64, False))
            cursor.execute("RESET ROLE")
            connection.commit()
        log = sql(
            "admin",
            "SELECT purpose, pseudonym IS NOT NULL, rows FROM microdata.access_log "
            "WHERE account = %s ORDER BY id",
            account,
        )
        self.assertEqual([r[0] for r in log[-4:]], ["list", "view", "export", "seal"])
        self.assertEqual(log[-3][1:], (True, 1))
        for statement in (
            "UPDATE microdata.access_log SET rows = 0",
            "DELETE FROM microdata.access_log",
        ):
            with self.subTest(statement), self.assertRaises(psycopg.Error):
                sql("admin", statement)

    def test_table_privileges_of_operational_roles(self) -> None:
        rows = sql(
            "admin",
            """
            SELECT c.oid::regclass::text, r.rolname, priv
            FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
            CROSS JOIN pg_roles r
            CROSS JOIN unnest(ARRAY['SELECT','INSERT','UPDATE','DELETE','TRUNCATE']) AS priv
            WHERE n.nspname IN ('instrument','admission','corpus','audit','ops','withdrawal',
                                'snapshot','aggregate')
              AND c.relkind IN ('r','v','p')
              AND r.rolname IN ('research_app','research_operator','research_approver',
                                'research_analyst','research_importer')
              AND has_table_privilege(r.oid, c.oid, priv)""",
        )
        self.assertEqual(
            sorted(rows),
            sorted(
                [
                    ("instrument.approved_versions", "research_app", "SELECT"),
                    ("instrument.approved_versions", "research_importer", "SELECT"),
                    # MNE-09 (ADR-0024, RNF-17): the analyst reads frozen snapshots only; the
                    # salts have no grant (read only through ownership, pg_read_all_data or
                    # the superuser, 024-E.4 DB-2).
                    ("snapshot.counters", "research_analyst", "SELECT"),
                    # MNE-11: the registry of publications is read by the analyst only.
                    ("snapshot.publications", "research_analyst", "SELECT"),
                    ("snapshot.rows", "research_analyst", "SELECT"),
                    ("snapshot.snapshots", "research_analyst", "SELECT"),
                    ("snapshot.versions", "research_analyst", "SELECT"),
                ]
            ),
        )

    def test_backup_is_read_only(self) -> None:
        self.assertGreaterEqual(
            cast(int, sql("backup", "SELECT count(*) FROM instrument.versions")[0][0]), 6
        )
        for statement in (
            "INSERT INTO admission.submission_keys (campaign, digest) "
            "VALUES ('SYN-CAMP-x', sha256('x'))",
            "DELETE FROM corpus.responses",
            "SELECT admission.admit('SYN-CAMP-x', sha256('x'), true, 'SYN-C', 'SYN-I', '{}',"
            " sha256(uuid_send(gen_random_uuid())))",
            "CREATE TABLE ops.syn_backup_write (x int)",
        ):
            with (
                self.subTest(statement=statement),
                self.assertRaises(psycopg.errors.InsufficientPrivilege),
            ):
                sql("backup", statement)

    def test_operational_roles_cannot_bypass_functions(self) -> None:
        cases = (
            (
                "app",
                "SELECT admission.configure_campaign('SYN-CAMP-x', current_date, "
                "ARRAY['SYN-INSTR-S0-v0.2']::instrument.synthetic_code[])",
            ),
            ("app", "SELECT instrument.approve_version('SYN-INSTR-S0-v0.2')"),
            ("app", "SELECT * FROM admission.counters"),
            ("app", "SELECT * FROM admission.submission_keys"),
            (
                "operator",
                "SELECT admission.admit('SYN-CAMP-x', sha256('x'), true, 'SYN-C', 'SYN-I', '{}',"
                " sha256(uuid_send(gen_random_uuid())))",
            ),
            ("operator", "SELECT * FROM corpus.responses"),
            ("operator", "SELECT instrument.approve_version('SYN-INSTR-S0-v0.2')"),
            (
                "approver",
                "SELECT instrument.register_version('SYN-DICT-x', 'dictionary', "
                "'SYN-FP-2', '\\x7b7d', repeat('0', 64), NULL, NULL, NULL)",
            ),
            ("approver", "SELECT * FROM audit.events"),
            ("analyst", "SELECT * FROM corpus.responses"),
            ("analyst", "SELECT * FROM instrument.approved_versions"),
            # ADR-0021 negative test 5 and ADR-0024: the analyst never admits nor freezes.
            (
                "analyst",
                "SELECT admission.admit('SYN-CAMP-x', sha256('x'), true, 'SYN-C', 'SYN-I', '{}',"
                " sha256(uuid_send(gen_random_uuid())))",
            ),
            ("analyst", "SELECT snapshot.freeze('SYN-CAMP-x', 'SYN-SNAP-x')"),
            ("analyst", "SELECT * FROM snapshot.salts"),
            ("operator", "SELECT * FROM snapshot.rows"),
        )
        for role, statement in cases:
            with (
                self.subTest(role=role, statement=statement),
                self.assertRaises(psycopg.errors.InsufficientPrivilege),
            ):
                sql(role, statement)

    def test_owner_cannot_mutate_versioned_records(self) -> None:
        for statement in (
            "UPDATE instrument.versions SET canonical_payload = canonical_payload "
            "WHERE code = 'SYN-CAT-v1'",
            "DELETE FROM instrument.versions WHERE code = 'SYN-CAT-v1'",
            "UPDATE ops.version_anchors SET fingerprint = fingerprint",
            "DELETE FROM instrument.retired_codes",
            "DELETE FROM instrument.version_consents",
            "UPDATE instrument.fingerprint_algorithms SET code = code",
            "UPDATE instrument.versions SET lifecycle = 'approved', retired_by = NULL, "
            "retired_at = NULL WHERE code = 'SYN-INSTR-S0-v0.1'",
        ):
            with (
                self.subTest(statement=statement),
                self.assertRaises(psycopg.errors.RaiseException),
            ):
                with connect("migrator") as connection:
                    connection.execute("SET ROLE research_owner")
                    connection.execute(statement)

    def test_new_version_requires_a_distinct_approver(self) -> None:
        with connect("operator") as connection:
            connection.execute(
                "SELECT instrument.register_version(%s,'dictionary','SYN-FP-2',%s,%s,"
                "NULL,NULL,NULL)",
                ("SYN-DICT-x-draft", b"{}", hashlib.sha256(b"{}").hexdigest()),
            )
        with self.assertRaises(psycopg.errors.RaiseException):
            with connect("migrator") as connection:
                connection.execute("SET ROLE research_owner")
                connection.execute(
                    "UPDATE instrument.versions SET lifecycle = 'approved', "
                    "approved_by = 'research_approver', approved_at = now() "
                    "WHERE code = 'SYN-DICT-x-draft'"
                )
        sql("approver", "SELECT instrument.retire_version('SYN-DICT-x-draft')")
        self.assertEqual(
            sql(
                "backup",
                "SELECT lifecycle, approved_by FROM instrument.versions "
                "WHERE code = 'SYN-DICT-x-draft'",
            ),
            [("retired", None)],
        )
        self.assertEqual(
            sql(
                "backup",
                "SELECT count(*) FROM ops.version_anchors WHERE version_code = 'SYN-DICT-x-draft'",
            ),
            [(0,)],
        )

    def test_retired_code_cannot_be_reused_by_a_new_instrument(self) -> None:
        payload = (
            b'{"catalog":"SYN-CAT-v1","dictionary":"SYN-DICT-v0.2","items":'
            b'[[1,"V14_01",["receives"]]],"version":"SYN-INSTR-x-reuse"}'
        )
        sql(
            "operator",
            "SELECT instrument.register_version(%s,'instrument','SYN-FP-2',%s,%s,%s,%s,"
            "%s::instrument.synthetic_code[])",
            "SYN-INSTR-x-reuse",
            payload,
            hashlib.sha256(payload).hexdigest(),
            "SYN-DICT-v0.2",
            "SYN-CAT-v1",
            [CONSENT_VERSION],
        )
        with self.assertRaises(psycopg.errors.RaiseException):
            sql("approver", "SELECT instrument.approve_version('SYN-INSTR-x-reuse')")
        sql("approver", "SELECT instrument.retire_version('SYN-INSTR-x-reuse')")

    def test_no_extension_beyond_builtin_plpgsql(self) -> None:
        self.assertEqual(
            sql("backup", "SELECT extname FROM pg_extension ORDER BY 1"), [("plpgsql",)]
        )


UNKNOWN = "SYN-INSTR-zz-unknown"
FOREIGN_CONSENT = "SYN-CONS-Z"
SERIAL = iter(range(1, 10_000))


def call(
    path: str,
    name: str,
    key: str,
    *,
    affirmed: bool = True,
    consent: str = CONSENT_VERSION,
    version: str = INSTRUMENT_VERSION,
    answers: dict[str, object] | None = None,
) -> object:
    if path == "admit":
        return sql(
            "app",
            "SELECT admission.admit(%s,%s,%s,%s,%s,%s, sha256(uuid_send(gen_random_uuid())))",
            name,
            digest(key),
            affirmed,
            consent,
            version,
            Jsonb(answers if answers is not None else ANSWER),
        )[0][0]
    return sql(
        "app",
        "SELECT admission.reject_invalid(%s,%s,%s,%s,%s)",
        name,
        digest(key),
        affirmed,
        consent,
        version,
    )[0][0]


def build(state: str, versions: tuple[str, ...] = (INSTRUMENT_VERSION,)) -> str:
    """A fresh campaign in the requested state (fixtures marked where used)."""
    name = campaign(f"c3-{state}-{next(SERIAL)}", versions, open_it=state != "draft")
    if state in ("paused", "paused_expired"):
        sql("operator", "SELECT admission.pause_campaign(%s,'pause')", name)
    if state == "stopped":
        sql("operator", "SELECT admission.pause_campaign(%s,'immediate_stop')", name)
    if state == "paused_expired":
        expire_in(name, 0.3)
        time.sleep(0.6)
    if state == "early":
        transition(name, "early_termination")
    if state == "admitted_key":
        assert send(name, "SYN-K02-c3-admitted") == "admitted"
    if state == "limit":
        sql(
            "app",
            """SELECT admission.admit(
                %s, sha256(convert_to('SYN-K02-c3-fill-' || n, 'UTF8')), true, %s, %s, %s,
                    sha256(uuid_send(gen_random_uuid()))
            ) FROM generate_series(1, 500) AS series(n)""",
            name,
            CONSENT_VERSION,
            INSTRUMENT_VERSION,
            Jsonb(ANSWER),
        )
    if state == "deadline":
        expire_in(name, 0.3)
        time.sleep(0.6)
        assert send(name, "SYN-K02-c3-closing") == "deadline"
    if state == "cg500_open":
        # Fixture only: reach the defensive row 5 (open with C_g >= 500).
        sql(
            "admin",
            "INSERT INTO admission.counters (campaign, instrument_version, code, value) "
            "VALUES (%s, %s, 'CNT-06', 500)",
            name,
            INSTRUMENT_VERSION,
        )
    return name


def delta(
    before: dict[tuple[object, object], object], after: dict[tuple[object, object], object]
) -> dict[tuple[object, object], int]:
    keys = before.keys() | after.keys()
    out = {k: int(after.get(k, 0)) - int(before.get(k, 0)) for k in keys}  # type: ignore[call-overload]
    return {k: v for k, v in out.items() if v}


class HarmonizedMatrix(unittest.TestCase):
    """ADR-0022 §3/§4 through SYN-C3-01..24, by both paths where the addendum requires."""

    V = INSTRUMENT_VERSION

    def check(
        self,
        case: str,
        state: str,
        paths: tuple[str, ...],
        expected: str,
        counter: tuple[str, str | None] | None,
        *,
        final_state: tuple[object, ...] | None = None,
        versions: tuple[str, ...] = (INSTRUMENT_VERSION,),
        key: str = "SYN-K02-c3-probe",
        **kwargs: object,
    ) -> None:
        results = []
        for path in paths:
            with self.subTest(case=case, path=path):
                name = build(state, versions)
                before, rows_before = counters(name), stored(name)
                result = call(path, name, key, **kwargs)  # type: ignore[arg-type]
                change = delta(before, counters(name))
                results.append((result, change))
                self.assertEqual(result, expected)
                self.assertEqual(change, {counter: 1} if counter else {})
                after = stored(name)
                stored_change = (
                    cast(int, after[0]) - cast(int, rows_before[0]),
                    cast(int, after[1]) - cast(int, rows_before[1]),
                )
                self.assertEqual(stored_change, (1, 1) if expected == "admitted" else (0, 0))
                if final_state is not None:
                    self.assertEqual(state_of(name), final_state)
        if len(results) == 2:  # I-02 / AC22-04
            self.assertEqual(results[0], results[1], case)

    def test_c3_01_admitted(self) -> None:
        self.check("C3-01", "open", ("admit",), "admitted", ("CNT-06", self.V))

    def test_c3_02_no_affirmation(self) -> None:
        self.check(
            "C3-02",
            "open",
            ("admit", "reject"),
            "consent_missing",
            ("CNT-16", self.V),
            affirmed=False,
        )

    def test_c3_03_consent_not_admitted(self) -> None:
        self.check(
            "C3-03",
            "open",
            ("admit", "reject"),
            "consent_missing",
            ("CNT-16", self.V),
            consent=FOREIGN_CONSENT,
        )

    def test_c3_04_no_consent_and_unknown_version(self) -> None:
        self.check(
            "C3-04",
            "open",
            ("admit", "reject"),
            "consent_missing",
            ("CNT-16", None),
            affirmed=False,
            version=UNKNOWN,
        )

    def test_c3_05_unknown_version(self) -> None:
        self.check(
            "C3-05", "open", ("admit", "reject"), "invalid", ("CNT-09", None), version=UNKNOWN
        )

    def test_c3_06_retired_version(self) -> None:
        self.check(
            "C3-06",
            "open",
            ("admit",),
            "invalid",
            ("CNT-09", HISTORICAL),
            versions=(INSTRUMENT_VERSION, HISTORICAL),
            version=HISTORICAL,
        )

    def test_c3_07_empty_malformed_or_long_version(self) -> None:
        for version in ("", "not a code", "SYN-" + "x" * 300):
            self.check(
                f"C3-07 {version[:12]!r}",
                "open",
                ("admit",),
                "invalid",
                ("CNT-09", None),
                version=version,
            )

    def test_c3_08_version_of_another_campaign(self) -> None:
        other = build("open", (INSTRUMENT_VERSION, HISTORICAL))
        other_before = counters(other)
        self.check("C3-08", "open", ("admit",), "invalid", ("CNT-09", None), version=HISTORICAL)
        self.assertEqual(counters(other), other_before)  # AV-08

    def test_c3_09_10_11_resubmitted_admitted_key(self) -> None:
        key = "SYN-K02-c3-admitted"
        self.check("C3-09", "admitted_key", ("admit",), "duplicate", ("CNT-07", self.V), key=key)
        self.check(
            "C3-10",
            "admitted_key",
            ("admit", "reject"),
            "duplicate",
            ("CNT-07", self.V),
            key=key,
            affirmed=False,
        )
        self.check("C3-11", "admitted_key", ("reject",), "duplicate", ("CNT-07", self.V), key=key)

    def test_c3_12_no_consent_and_invalid_value(self) -> None:
        self.check(
            "C3-12", "open", ("reject",), "consent_missing", ("CNT-16", self.V), affirmed=False
        )

    def test_c3_13_to_16_early_termination(self) -> None:
        self.check("C3-13", "early", ("admit",), "closed_early", ("CNT-17", self.V))
        self.check(
            "C3-14",
            "early",
            ("admit", "reject"),
            "closed_early",
            ("CNT-17", self.V),
            affirmed=False,
        )
        self.check(
            "C3-15", "early", ("admit", "reject"), "closed_early", ("CNT-17", None), version=UNKNOWN
        )
        self.check("C3-16", "early", ("reject",), "closed_early", ("CNT-17", self.V))

    def test_c3_17_limit_with_unknown_version(self) -> None:
        self.check(
            "C3-17", "limit", ("admit", "reject"), "closed_limit", ("CNT-11", None), version=UNKNOWN
        )

    def test_c3_18_19_paused_stopped_and_draft(self) -> None:
        for state in ("paused", "stopped"):
            self.check(f"C3-18 {state}", state, ("admit", "reject"), "paused", None)
        self.check("C3-19", "draft", ("admit", "reject"), "not_open", None)

    def test_c3_20_paused_with_expired_deadline(self) -> None:
        self.check(
            "C3-20",
            "paused_expired",
            ("admit", "reject"),
            "deadline",
            ("CNT-12", self.V),
            final_state=("closed", None, "deadline"),
        )

    def test_row_5_defensive_limit(self) -> None:
        self.check(
            "row 5",
            "cg500_open",
            ("admit", "reject"),
            "limit",
            ("CNT-11", self.V),
            final_state=("closed", None, "limit"),
        )

    def test_n22_01_reject_invalid_on_each_closed_campaign(self) -> None:
        self.check("N22-01 limit", "limit", ("reject",), "closed_limit", ("CNT-11", self.V))
        self.check(
            "N22-01 deadline", "deadline", ("reject",), "closed_deadline", ("CNT-12", self.V)
        )
        self.check("N22-01 early", "early", ("reject",), "closed_early", ("CNT-17", self.V))

    def test_n22_02_record_event_outside_open(self) -> None:
        for state in ("draft", "paused", "early"):
            with self.subTest(state=state):
                name = build(state)
                before = counters(name)
                self.assertEqual(
                    sql(
                        "app",
                        "SELECT admission.record_event(%s,%s,'CNT-02',NULL)",
                        name,
                        INSTRUMENT_VERSION,
                    )[0][0],
                    "not_open",
                )
                self.assertEqual(counters(name), before)

    def test_c3_21_internal_error_by_reject_invalid(self) -> None:
        name = build("open")
        before = (counters(name), stored(name), state_of(name))
        sql(
            "admin",
            """
            CREATE FUNCTION ops.syn_fault() RETURNS trigger LANGUAGE plpgsql
                SET search_path = pg_catalog AS $$
            BEGIN RAISE EXCEPTION 'SYN fault injection'; END $$;
            CREATE TRIGGER syn_fault BEFORE INSERT OR UPDATE ON admission.counters
                FOR EACH ROW EXECUTE FUNCTION ops.syn_fault();
        """,
        )
        try:
            with self.assertRaises(psycopg.errors.RaiseException):
                call("reject", name, "SYN-K02-c3-fault")
        finally:
            sql(
                "admin",
                "DROP TRIGGER syn_fault ON admission.counters; DROP FUNCTION ops.syn_fault()",
            )
        self.assertEqual((counters(name), stored(name), state_of(name)), before)

    def test_c3_23_and_25_prime_counter_domain(self) -> None:
        name = build("open")
        for statement in (
            "INSERT INTO admission.counters (campaign, instrument_version, code, value) "
            "VALUES (%s, NULL, 'CNT-06', 1)",
            "INSERT INTO admission.counters (campaign, instrument_version, code, value) "
            "VALUES (%s, 'SYN-INSTR-S0-v0.2', 'CNT-18', 1)",
            "INSERT INTO admission.counters (campaign, instrument_version, code, value) "
            "VALUES (%s, 'SYN-INSTR-S0-v0.2', 'CNT-14', 1)",
        ):
            with (
                self.subTest(statement=statement),
                self.assertRaises(psycopg.errors.CheckViolation),
            ):
                with connect("migrator") as connection:
                    connection.execute("SET ROLE research_owner")
                    connection.execute(statement, (name,))
        with self.assertRaises(psycopg.errors.InsufficientPrivilege):
            sql("app", "UPDATE admission.counters SET value = 0 WHERE campaign = %s", name)
        with self.assertRaises(psycopg.errors.CheckViolation):
            with connect("migrator") as connection:
                connection.execute("SET ROLE research_owner")
                connection.execute(
                    "INSERT INTO admission.counters (campaign, instrument_version,"
                    " code, value) VALUES (%s, %s, 'CNT-06', -1)",
                    (name, INSTRUMENT_VERSION),
                )

    def test_c3_24_n22_04_mixed_concurrency_near_limit(self) -> None:
        name = build("open")
        sql(
            "app",
            """SELECT admission.admit(
                %s, sha256(convert_to('SYN-K02-c3-mix-fill-' || n, 'UTF8')), true, %s, %s, %s,
                    sha256(uuid_send(gen_random_uuid()))
            ) FROM generate_series(1, 495) AS series(n)""",
            name,
            CONSENT_VERSION,
            INSTRUMENT_VERSION,
            Jsonb(ANSWER),
        )
        before = counters(name)
        no_options: dict[str, object] = {}
        no_consent: dict[str, object] = {"affirmed": False}
        jobs: list[tuple[str, str, dict[str, object]]] = (
            [("admit", f"SYN-K02-c3-mix-ok-{n}", no_options) for n in range(12)]
            + [("reject", f"SYN-K02-c3-mix-bad-{n}", no_options) for n in range(6)]
            + [("admit", f"SYN-K02-c3-mix-nc-{n}", no_consent) for n in range(6)]
            + [("admit", "SYN-K02-c3-mix-fill-1", no_options)] * 4
        )
        results: list[object] = []
        lock = threading.Lock()

        def worker(job: tuple[str, str, dict[str, object]]) -> None:
            outcome = call(job[0], name, job[1], **job[2])  # type: ignore[arg-type]
            with lock:
                results.append(outcome)

        threads = [threading.Thread(target=worker, args=(job,)) for job in jobs]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join(60)
        self.assertEqual(len(results), len(jobs))
        change = delta(before, counters(name))
        self.assertEqual(sum(change.values()), len(jobs))  # I-01: one counter per call
        self.assertEqual(results.count("admitted"), 5)
        self.assertEqual(counters(name)[("CNT-06", INSTRUMENT_VERSION)], 500)
        self.assertEqual(stored(name), (500, 500))  # I-03, I-05 (no CNT-10 here)
        self.assertEqual(state_of(name), ("closed", None, "limit"))

    def test_ac22_06_rejections_do_not_alter_the_admitted_batch(self) -> None:
        plain, mixed = build("open"), build("open")
        for n in range(10):
            self.assertEqual(send(plain, f"SYN-K02-c3-batch-{n}"), "admitted")
            call("reject", mixed, f"SYN-K02-c3-batch-x{n}")
            call("admit", mixed, f"SYN-K02-c3-batch-y{n}", affirmed=False)
            self.assertEqual(send(mixed, f"SYN-K02-c3-batch-{n}"), "admitted")
            call("admit", mixed, f"SYN-K02-c3-batch-{n}")
            call("admit", mixed, f"SYN-K02-c3-batch-z{n}", version=UNKNOWN)
        answers = (
            "SELECT answers, quality_flags, instrument_version, consent_text_version "
            "FROM corpus.responses WHERE campaign = %s ORDER BY answers::text"
        )
        self.assertEqual(sql("backup", answers, plain), sql("backup", answers, mixed))
        for name in (plain, mixed):
            self.assertEqual(counters(name)[("CNT-06", INSTRUMENT_VERSION)], 10)
            self.assertEqual(stored(name), (10, 10))

    def test_n22_03_declared_values_never_persisted(self) -> None:
        name = build("open")
        rejected = "SYN-K02-c3-n22-03"
        for path in ("admit", "reject"):
            call(path, name, rejected, consent=FOREIGN_CONSENT, version=UNKNOWN)
            call(path, name, rejected, consent=FOREIGN_CONSENT)
        tables = sql(
            "admin",
            """SELECT format('%%I.%%I', table_schema, table_name)
            FROM information_schema.tables WHERE table_schema IN
            ('instrument','admission','corpus','audit','ops','withdrawal','snapshot','aggregate')
            AND table_type = 'BASE TABLE'""",
        )
        hex_digest = digest(rejected).hex()
        for (table,) in tables:
            found = sql(
                "admin",
                f"SELECT count(*) FROM {table} AS t WHERE t::text LIKE %s "  # noqa: S608
                "OR t::text LIKE %s OR t::text LIKE %s",
                f"%{FOREIGN_CONSENT}%",
                f"%{UNKNOWN}%",
                f"%{hex_digest}%",
            )
            self.assertEqual(found, [(0,)], table)


def state_of(name: str) -> tuple[object, ...]:
    return state(name)


class SchemaAndIsolation(unittest.TestCase):
    """ADR-0021 negative tests 1, 2, 7, 13, 14, 16, 27 and AC-09/AC-16."""

    def test_domain_a_roles_cannot_authenticate(self) -> None:
        for user in ("themis_app", "themis_migrator", "postgres"):
            with self.subTest(user=user), self.assertRaises(psycopg.OperationalError):
                psycopg.connect(
                    host="research-db",
                    dbname="themis_research_test",
                    user=user,
                    password="SYN-not-a-secret",
                    connect_timeout=5,
                )
        roles = sql("admin", "SELECT rolname FROM pg_roles WHERE rolname !~ '^(pg_|research_)'")
        self.assertEqual(roles, [])

    def test_no_remote_servers_publications_or_subscriptions(self) -> None:
        self.assertEqual(
            sql(
                "admin",
                """SELECT (SELECT count(*) FROM pg_foreign_server)
            + (SELECT count(*) FROM pg_foreign_data_wrapper)
            + (SELECT count(*) FROM pg_publication)
            + (SELECT count(*) FROM pg_subscription)""",
            ),
            [(0,)],
        )

    def test_link_extensions_are_refused_to_every_login_role(self) -> None:
        for role in ROLES:
            for extension in ("dblink", "postgres_fdw"):
                with self.subTest(role=role, extension=extension):
                    with connect(role) as connection:
                        if role == "migrator":
                            connection.execute("SET ROLE research_owner")
                        with self.assertRaises(psycopg.errors.InsufficientPrivilege):
                            connection.execute(f"CREATE EXTENSION {extension} SCHEMA instrument")
                        connection.rollback()
        self.assertEqual(sql("backup", "SELECT extname FROM pg_extension"), [("plpgsql",)])

    def test_security_definer_functions_pin_search_path(self) -> None:
        rows = sql(
            "admin",
            """SELECT p.oid::regprocedure::text, p.proconfig FROM pg_proc p
            JOIN pg_namespace n ON n.oid = p.pronamespace
            WHERE n.nspname IN ('instrument','admission','ops','snapshot')""",
        )
        self.assertTrue(rows)
        for signature, config in rows:
            self.assertEqual(config, ["search_path=pg_catalog"], signature)

    def test_login_roles_cannot_create_shadowing_objects(self) -> None:
        for role in ("app", "operator", "approver", "analyst", "backup"):
            for schema in ("public", "admission", "instrument", "pg_temp"):
                with self.subTest(role=role, schema=schema):
                    with connect(role) as connection:
                        try:
                            connection.execute(
                                f"CREATE FUNCTION {schema}.clock_timestamp() RETURNS timestamptz "
                                "LANGUAGE sql AS 'SELECT ''2000-01-01''::timestamptz'"
                            )
                        except psycopg.errors.InsufficientPrivilege:
                            continue
                        # pg_temp is always writable; it must not affect definer functions.
                        self.assertEqual(schema, "pg_temp")
                        if role == "app":
                            probe = "SELECT admission.record_event('SYN-C','SYN-I','CNT-02')"
                            self.assertEqual(connection.execute(probe).fetchone(), ("not_open",))

    def test_fingerprint_algorithm_and_references(self) -> None:
        payload = b'{"version":"SYN-DICT-x-bad"}'
        good = hashlib.sha256(payload).hexdigest()
        register = (
            "SELECT instrument.register_version(%s,%s,%s,%s,%s,%s,%s,"
            "%s::instrument.synthetic_code[])"
        )
        for args, error in (
            (
                ("SYN-DICT-x-bad", "dictionary", "SYN-FP-2", payload, "0" * 64, None, None, None),
                psycopg.errors.CheckViolation,
            ),
            (
                ("SYN-DICT-x-bad", "dictionary", "SYN-FP-9", payload, good, None, None, None),
                psycopg.errors.ForeignKeyViolation,
            ),
            (
                ("X-DICT-no-prefix", "dictionary", "SYN-FP-2", payload, good, None, None, None),
                psycopg.errors.CheckViolation,
            ),
        ):
            with self.subTest(args=args[:3]), self.assertRaises(error):
                sql("operator", register, *args)
        for statement in (
            "INSERT INTO instrument.versions (code, kind, algorithm, canonical_payload, "
            "fingerprint, approval_scope) VALUES ('SYN-DICT-x-r1', 'dictionary', 'SYN-FP-2', "
            "'\\x7b7d', encode(sha256('\\x7b7d'::bytea), 'hex'), 'r1')",
            "INSERT INTO instrument.versions (code, kind, algorithm, canonical_payload, "
            "fingerprint, dataset_kind) VALUES ('SYN-DICT-x-real', 'dictionary', 'SYN-FP-2', "
            "'\\x7b7d', encode(sha256('\\x7b7d'::bytea), 'hex'), 'real')",
        ):
            with (
                self.subTest(statement=statement[-40:]),
                self.assertRaises(psycopg.errors.CheckViolation),
            ):
                with connect("migrator") as connection:
                    connection.execute("SET ROLE research_owner")
                    connection.execute(statement)

    def test_instrument_with_draft_reference_is_not_approved(self) -> None:
        dictionary = b'{"version":"SYN-DICT-x-d2","variables":{}}'
        sql(
            "operator",
            "SELECT instrument.register_version(%s,'dictionary','SYN-FP-2',%s,%s,NULL,NULL,NULL)",
            "SYN-DICT-x-d2",
            dictionary,
            hashlib.sha256(dictionary).hexdigest(),
        )
        payload = (
            b'{"catalog":"SYN-CAT-v1","dictionary":"SYN-DICT-x-d2","items":'
            b'[[1,"V01",["a"]]],"version":"SYN-INSTR-x-d2"}'
        )
        sql(
            "operator",
            "SELECT instrument.register_version(%s,'instrument','SYN-FP-2',%s,%s,%s,%s,"
            "%s::instrument.synthetic_code[])",
            "SYN-INSTR-x-d2",
            payload,
            hashlib.sha256(payload).hexdigest(),
            "SYN-DICT-x-d2",
            "SYN-CAT-v1",
            [CONSENT_VERSION],
        )
        with self.assertRaises(psycopg.errors.RaiseException):
            sql("approver", "SELECT instrument.approve_version('SYN-INSTR-x-d2')")
        for code in ("SYN-INSTR-x-d2", "SYN-DICT-x-d2"):
            sql("approver", "SELECT instrument.retire_version(%s)", code)

    def test_draft_instrument_in_campaign_and_foreign_answer_keys(self) -> None:
        payload = (
            b'{"catalog":"SYN-CAT-v1","dictionary":"SYN-DICT-v0.2","items":'
            b'[[1,"V01",["a"]]],"version":"SYN-INSTR-x-draft-c"}'
        )
        sql(
            "operator",
            "SELECT instrument.register_version(%s,'instrument','SYN-FP-2',%s,%s,%s,%s,"
            "%s::instrument.synthetic_code[])",
            "SYN-INSTR-x-draft-c",
            payload,
            hashlib.sha256(payload).hexdigest(),
            "SYN-DICT-v0.2",
            "SYN-CAT-v1",
            [CONSENT_VERSION],
        )
        name = build("open", (INSTRUMENT_VERSION, "SYN-INSTR-x-draft-c"))
        self.assertEqual(
            call("admit", name, "SYN-K02-draft-c", version="SYN-INSTR-x-draft-c"), "invalid"
        )
        self.assertEqual(
            call("admit", name, "SYN-K02-foreign", answers={**ANSWER, "V99_foreign": "AB"}),
            "invalid",
        )
        self.assertEqual(
            counters(name),
            {
                ("CNT-09", "SYN-INSTR-x-draft-c"): 1,
                ("CNT-09", INSTRUMENT_VERSION): 1,
            },
        )
        self.assertEqual(stored(name), (0, 0))
        sql("approver", "SELECT instrument.retire_version('SYN-INSTR-x-draft-c')")

    def test_ac09_closed_column_list(self) -> None:
        columns = {
            f"{schema}.{table}.{column}"
            for schema, table, column in sql(
                "admin",
                """
                SELECT table_schema, table_name, column_name FROM information_schema.columns
                WHERE table_schema IN ('instrument','admission','corpus','audit','ops',
                                       'withdrawal','snapshot','aggregate')
                  AND table_name <> 'restore_verification'""",
            )
        }
        allowed = {
            *(
                f"corpus.responses.{c}"
                for c in (
                    "response_id",
                    "campaign",
                    "instrument_version",
                    "consent_text_version",
                    "answers",
                    "quality_flags",
                    "dataset_kind",
                    # 029 (ADR-0031): the keyed organisation reference, outside the answers.
                    "organisation_ref",
                )
            ),
            *(f"admission.submission_keys.{c}" for c in ("campaign", "digest", "dataset_kind")),
            *(
                f"admission.counters.{c}"
                for c in (
                    "campaign",
                    "instrument_version",
                    "code",
                    "channel",
                    "value",
                    "dataset_kind",
                )
            ),
            *(
                f"admission.campaigns.{c}"
                for c in (
                    "code",
                    "opens_at",
                    "deadline",
                    "status",
                    "pause_reason",
                    "close_reason",
                    "correction_recorded",
                    "dataset_kind",
                )
            ),
            *(
                f"admission.campaign_versions.{c}"
                for c in ("campaign", "instrument_version", "eligible", "dataset_kind")
            ),
            # HER-05 (ADR-0023 §4): admitted batches only; no time, position or response link.
            *(
                f"admission.batches.{c}"
                for c in (
                    "campaign",
                    "batch_code",
                    "file_digest",
                    "instrument_version",
                    "declared_rows",
                    "admitted_rows",
                    "duplicate_rows",
                    "actor",
                    "dataset_kind",
                )
            ),
            *(
                f"admission.campaign_transitions.{c}"
                for c in (
                    "campaign",
                    "from_status",
                    "to_status",
                    "reason",
                    "actor",
                    "approved_by",
                    "recorded_reason",
                    "occurred_at",
                    "dataset_kind",
                )
            ),
            *(
                f"admission.transition_requests.{c}"
                for c in (
                    "campaign",
                    "action",
                    "reason_code",
                    "requested_by",
                    "approved_by",
                    "dataset_kind",
                )
            ),
            *(
                f"admission.campaign_corrections.{c}"
                for c in (
                    "campaign",
                    "previous_version",
                    "new_version",
                    "deviation_code",
                    "approved_by",
                    "dataset_kind",
                )
            ),
            *(
                f"audit.events.{c}"
                for c in (
                    "action",
                    "object_code",
                    "artifact_fingerprint",
                    "actor",
                    "occurred_at",
                    "dataset_kind",
                )
            ),
            *(
                f"instrument.fingerprint_algorithms.{c}"
                for c in ("code", "canonical_payload", "fingerprint", "dataset_kind")
            ),
            *(
                f"instrument.versions.{c}"
                for c in (
                    "code",
                    "kind",
                    "algorithm",
                    "canonical_payload",
                    "fingerprint",
                    "dictionary_code",
                    "catalog_code",
                    "lifecycle",
                    "approval_scope",
                    "proposed_by",
                    "approved_by",
                    "approved_at",
                    "retired_by",
                    "retired_at",
                    "dataset_kind",
                )
            ),
            *(
                f"instrument.approved_versions.{c}"
                for c in (
                    "code",
                    "kind",
                    "algorithm",
                    "canonical_payload",
                    "fingerprint",
                    "dictionary_code",
                    "catalog_code",
                )
            ),
            *(
                f"instrument.version_consents.{c}"
                for c in ("version_code", "consent_code", "dataset_kind")
            ),
            *(
                f"instrument.retired_codes.{c}"
                for c in ("variable", "code", "retired_in_version", "dataset_kind")
            ),
            *(
                f"ops.version_anchors.{c}"
                for c in ("version_code", "algorithm", "fingerprint", "dataset_kind")
            ),
            "ops.alembic_version.version_num",
            # MNE-09 (ADR-0024, AC-25): no K01/K02, no time of day, no physical row identity.
            *(
                f"snapshot.snapshots.{c}"
                for c in (
                    "code",
                    "campaign",
                    "campaign_status",
                    "campaign_opens_on",
                    "campaign_deadline_on",
                    "frozen_on",
                    "row_count",
                    "schema_revision",
                    "dataset_kind",
                )
            ),
            *(f"snapshot.salts.{c}" for c in ("snapshot", "salt", "dataset_kind")),
            *(
                f"snapshot.versions.{c}"
                for c in (
                    "snapshot",
                    "code",
                    "kind",
                    "algorithm",
                    "canonical_payload",
                    "fingerprint",
                    "dataset_kind",
                )
            ),
            *(
                f"snapshot.rows.{c}"
                for c in (
                    "snapshot",
                    "sort_key",
                    "instrument_version",
                    "consent_text_version",
                    "answers",
                    "dataset_kind",
                )
            ),
            *(
                f"snapshot.counters.{c}"
                for c in (
                    "snapshot",
                    "instrument_version",
                    "code",
                    "channel",
                    "value",
                    "dataset_kind",
                )
            ),
            # MNE-11 (ADR-0026): the code digest is the only link to a response and goes
            # with it; applied journal sequences and failure counts carry no participant data.
            *(
                f"withdrawal.codes.{c}"
                for c in ("code_digest", "response_id", "requested", "dataset_kind")
            ),
            *(f"withdrawal.applied_entries.{c}" for c in ("sequence", "campaign", "dataset_kind")),
            *(
                f"withdrawal.failed_attempts.{c}"
                for c in ("window_start", "failures", "dataset_kind")
            ),
            *(
                f"snapshot.publications.{c}"
                for c in (
                    "snapshot",
                    "campaign",
                    "position",
                    "document_fingerprint",
                    "markdown_fingerprint",
                    "previous_fingerprints",
                    "recorded_on",
                    "actor",
                    "dataset_kind",
                )
            ),
            # HER-10b (r0006): code, format and fingerprint of the snapshot, never its content.
            *(
                f"admission.campaign_selectors.{c}"
                for c in ("campaign", "code", "format", "fingerprint", "dataset_kind")
            ),
            # 041 (r0010, ADR-0033): the dataset profile of the cluster; no participant data.
            *(
                f"ops.dataset_profile.{c}"
                for c in ("singleton", "kind", "purpose", "database", "code_prefix", "recorded_at")
            ),
        }
        self.assertEqual(columns, allowed)
        time_columns = sql(
            "admin",
            """SELECT column_name FROM information_schema.columns
            WHERE table_schema IN ('corpus', 'snapshot') AND data_type LIKE 'time%%'""",
        )
        self.assertEqual(time_columns, [])
        self.assertEqual(
            sql(
                "admin",
                "SELECT current_setting('track_commit_timestamp'), current_setting('archive_mode')",
            ),
            [("off", "off")],
        )


if __name__ == "__main__":
    unittest.main()
