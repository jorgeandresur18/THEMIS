"""MNE-11 integration checks of the synthetic withdrawal with a code on PostgreSQL 17 (CASA).

Run in a disposable project migrated to the head (r0013_microdata since 057) and
provisioned, through the ``integration-withdrawal`` profile. Evaluated operations use the operational roles (app
requests, operator applies and freezes, analyst registers publications, importer loads the
MNE-08 reference batch); ``research_admin`` is only a fixture for owner-level reads and
mutation attempts. The journal of this battery is a temporary file: the real one-shot
``research-withdraw`` service is exercised on its own project by the runner. Campaigns are
named ``SYN-CAMP-m11-*`` so that an earlier synthetic history (PRH-4) does not interfere.
``RESEARCH_WITHDRAWAL_HEAVY=1`` adds the joint audit of a second publication after
withdrawals (minutes). ADR-0026, ADR-0021 §8. Synthetic data only.

024-F.1 E2 (r0005_robust_submission, ADR-0027 Proposed): the channel A code is derived from the
K02 and returned again with a duplicate while registered (AC27-07), the status query counts
nothing (AC27-11), no K02 or code is stored in clear (AC27-08), unknown codes never lock out a
valid one (AC27-04, replaces the hourly lockout test) and TRUNCATE is refused (RR-M11-8).
024-F.25 (RV-02): a status query during an admission in flight never yields another code or a
second response when the web reuses the K02 (test_12).
027 (r0007_operator_purge): the operator purges the hourly counts older than one day and closes
the withdrawal term of a closed campaign with no pending request (test_13).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import secrets
import tempfile
import threading
import time
import unittest
from concurrent.futures import Future, ThreadPoolExecutor
from pathlib import Path
from typing import Any

import psycopg
from psycopg.types.json import Jsonb
from themis.research.admission.service import FormService, GlobalLimiter
from themis.research.analysis.report import AnalysisError, analyse
from themis.research.domain.instrument import (
    CONSENT_VERSION,
    INSTRUMENT_VERSION,
    ITEM_BY_VAR,
)
from themis.research.domain.withdrawal_codes import (
    canonical_code,
    code_digest,
    new_code,
)
from themis.research.intake.manifest import build_manifest
from themis.research.intake.service import import_batch
from themis.research.lifecycle.inventory_manifest import load_inventory_manifest
from themis.research.lifecycle.journal import InvalidJournal
from themis.research.storage.batches import PostgresBatchStorage
from themis.research.storage.postgres import (
    PostgresSubmissionStorage,
    ResearchStorageError,
)
from themis.research.storage.snapshots import SnapshotFreezer, SnapshotReader
from themis.research.withdrawal.journal_file import FileJournal
from themis.research.withdrawal.postgres import PostgresWithdrawals
from themis.research.withdrawal.service import process

PINNED = load_inventory_manifest(Path("/research/anchors.json"))[0]
REASON = "SYN-REASON-withdrawal"
REF = "SYN-CAMP-m11-ref"
FORM = "SYN-CAMP-m11-form"
FP: dict[str, Any] = {
    "protocol_fingerprint": "c" * 64,
    "preregistration_fingerprint": "d" * 64,
}
ANSWER: dict[str, object] = dict.fromkeys(ITEM_BY_VAR, "AB")
ANSWER.update(V16="SE", V06b="SE", V06c="SE")
ENV = "SYN-ENV-m11"
WORK = Path(tempfile.mkdtemp(prefix="syn-m11-"))
# ADR-0027 D27-03: a derivation secret of this battery only (never written anywhere).
CODE_KEY = secrets.token_bytes(32)
IMMUTABLE = (
    "instrument.versions",
    "instrument.fingerprint_algorithms",
    "instrument.retired_codes",
    "instrument.version_consents",
    "ops.version_anchors",
    "admission.batches",
    "snapshot.snapshots",
    "snapshot.salts",
    "snapshot.versions",
    "snapshot.rows",
    "snapshot.counters",
    "snapshot.publications",
    "withdrawal.applied_entries",
    "admission.campaign_selectors",  # r0006 (R10B-06, 024-F.28)
    "ops.dataset_profile",  # r0010 (ADR-0033, 041)
    "microdata.access_log",  # r0013 (ADR-0036, 057)
)


def connect(role: str, options: str = "") -> psycopg.Connection[tuple[Any, ...]]:
    return psycopg.connect(
        host="research-db",
        dbname="themis_research_test",
        user=f"research_{role}",
        password=os.environ[f"RESEARCH_DB_{role.upper()}_PASSWORD"],
        options=options,
    )


def sql(role: str, statement: str, *args: object) -> list[tuple[Any, ...]]:
    with connect(role) as connection, connection.cursor() as cursor:
        cursor.execute(statement, args)
        return cursor.fetchall() if cursor.description else []


def publish_raw(*values: object) -> int:
    """``snapshot.record_publication`` as research_analyst in a read-write session, as the
    storage does (``_PUBLICATION_LIMITS``): a refusal then comes from the registry itself,
    not from the role's read-only default."""
    with (
        connect("analyst", "-c default_transaction_read_only=off") as connection,
        connection.cursor() as cursor,
    ):
        cursor.execute("SELECT snapshot.record_publication(%s, %s, %s, %s)", values)
        row = cursor.fetchone()
        assert row is not None
        return int(row[0])


def transition(campaign: str, action: str) -> None:
    sql(
        "operator",
        "SELECT admission.request_transition(%s,%s,%s)",
        campaign,
        action,
        REASON,
    )
    sql(
        "approver",
        "SELECT admission.approve_transition(%s,%s,%s)",
        campaign,
        action,
        REASON,
    )
    sql(
        "operator",
        "SELECT admission.apply_transition(%s,%s,%s)",
        campaign,
        action,
        REASON,
    )


def configure(name: str) -> str:
    sql(
        "operator",
        "SELECT admission.configure_campaign(%s,"
        " (clock_timestamp() AT TIME ZONE 'America/Guayaquil')::date,"
        " %s::instrument.synthetic_code[])",
        name,
        [INSTRUMENT_VERSION],
    )
    transition(name, "opening")
    return name


def pause(campaign: str) -> None:
    sql("operator", "SELECT admission.pause_campaign(%s, 'pause')", campaign)


def freeze(campaign: str, code: str) -> int:
    freezer = SnapshotFreezer.disposable(os.environ["RESEARCH_DB_OPERATOR_PASSWORD"])
    try:
        return freezer.freeze(campaign, code)
    finally:
        freezer.close()


def counters(campaign: str) -> dict[str, int]:
    rows = sql(
        "backup",
        "SELECT code, sum(value)::integer FROM admission.counters"
        " WHERE campaign = %s AND channel IS NULL GROUP BY code",
        campaign,
    )
    return {code: value for code, value in rows}


def stored(campaign: str) -> int:
    return int(
        sql(
            "backup",
            "SELECT count(*) FROM corpus.responses WHERE campaign = %s",
            campaign,
        )[0][0]
    )


def coded(campaign: str) -> int:
    return int(
        sql(
            "admin",
            "SELECT count(*) FROM withdrawal.codes w JOIN corpus.responses r USING (response_id)"
            " WHERE r.campaign = %s",
            campaign,
        )[0][0]
    )


def admit_raw(campaign: str, key: str, withdrawal: bytes | None) -> str:
    return str(
        sql(
            "app",
            "SELECT admission.admit(%s, %s, true, %s, %s, %s, %s)",
            campaign,
            hashlib.sha256(key.encode()).digest(),
            CONSENT_VERSION,
            INSTRUMENT_VERSION,
            Jsonb(ANSWER),
            withdrawal,
        )[0][0]
    )


def request(code: str) -> str:
    return str(sql("app", "SELECT withdrawal.request(%s)", code_digest(code))[0][0])


def new_journal(name: str) -> FileJournal:
    path = WORK / f"{name}.jsonl"
    path.write_bytes(b"")
    return FileJournal(path, environment=ENV)


def run_withdrawals(journal: FileJournal) -> tuple[int, int, int]:
    database = PostgresWithdrawals.disposable(
        os.environ["RESEARCH_DB_OPERATOR_PASSWORD"]
    )
    try:
        report = process(database, journal)
    finally:
        database.close()
    return report.reconciled, report.applied, report.absent


def form_service(campaign: str) -> tuple[FormService, PostgresSubmissionStorage]:
    storage = PostgresSubmissionStorage.disposable(
        os.environ["RESEARCH_DB_APP_PASSWORD"]
    )
    service = FormService(
        storage,
        storage.anchored_versions(PINNED),
        campaign,
        GlobalLimiter(concurrency=8, rate=1000.0, burst=1000),
        code_key=CODE_KEY,
    )
    return service, storage


class Withdrawal(unittest.TestCase):
    codes: list[str]
    journal: FileJournal

    @classmethod
    def setUpClass(cls) -> None:
        if os.environ.get("RESEARCH_INTEGRATION_MODE") != "synthetic_test":
            raise RuntimeError("Se requiere un perfil científico desechable explícito")
        identity = sql(
            "admin",
            """SELECT current_database(), session_user,
                current_setting('server_version_num')::integer / 10000,
                (SELECT version_num FROM ops.alembic_version)""",
        )[0]
        if identity != (
            "themis_research_test",
            "research_admin",
            17,
            "r0013_microdata",
        ):
            raise RuntimeError("Identidad o revisión de PostgreSQL no autorizada")
        if sql(
            "admin",
            "SELECT count(*) FROM admission.campaigns WHERE code LIKE 'SYN-CAMP-m11-%%'",
        )[0][0]:
            raise RuntimeError("Se requiere un perfil sin campañas MNE-11 anteriores")
        sql(
            "admin", "DELETE FROM withdrawal.failed_attempts"
        )  # fixture: no earlier failures
        import build_reference_batch as ref

        configure(REF)
        data = ref.transform(ref.reference_records())
        manifest = build_manifest(
            data,
            campaign=REF,
            batch_code=ref.BATCH,
            instrument_version=INSTRUMENT_VERSION,
            columns=ref.COLUMNS,
        )
        delivered: list[tuple[int, str]] = []
        storage = PostgresBatchStorage.disposable(
            os.environ["RESEARCH_DB_IMPORTER_PASSWORD"]
        )
        try:
            report = import_batch(
                storage,
                storage.anchored_versions(PINNED),
                campaign=REF,
                manifest_bytes=manifest,
                data=data,
                deliver=delivered.extend,
            )
        finally:
            storage.close()
        if (report.result, report.admitted_rows) != ("admitted", 404):
            raise RuntimeError(f"Lote de referencia no admitido: {report.result}")
        cls.codes = sorted({code for _, code in delivered})
        cls.journal = new_journal("battery")

    # --- Channel C ---------------------------------------------------------------------
    def test_01_batch_codes_one_per_response_only_digests_stored(self) -> None:
        self.assertEqual(len(self.codes), 404)
        self.assertTrue(all(canonical_code(c) == c for c in self.codes))
        self.assertEqual(coded(REF), 404)
        digests = {
            bytes(d)
            for (d,) in sql(
                "admin",
                "SELECT w.code_digest FROM withdrawal.codes w"
                " JOIN corpus.responses r USING (response_id) WHERE r.campaign = %s",
                REF,
            )
        }
        self.assertEqual(digests, {code_digest(c) for c in self.codes})
        tables = sql(
            "admin",
            """SELECT format('%%I.%%I', table_schema, table_name)
            FROM information_schema.tables WHERE table_schema IN
            ('instrument','admission','corpus','audit','ops','withdrawal','snapshot','aggregate')
            AND table_type = 'BASE TABLE'""",
        )
        sample = self.codes[0]
        for (table,) in tables:
            found = sql(
                "admin",
                f"SELECT count(*) FROM {table} AS t WHERE t::text LIKE %s OR t::text LIKE %s",
                f"%{sample}%",
                f"%{sample.removeprefix('SYN-RET-')[:19]}%",
            )
            self.assertEqual(
                found, [(0,)], table
            )  # never the code itself (ADR-0021 §8.1)

    # --- Channel A ---------------------------------------------------------------------
    def test_02_form_code_once_and_uniform_requests(self) -> None:
        configure(FORM)
        service, storage = form_service(FORM)
        try:
            key = "SYN-K02-m11-form-1"
            outcome, code = service.submit(
                key=key,
                consent_affirmed=True,
                consent_version=CONSENT_VERSION,
                instrument_version=INSTRUMENT_VERSION,
                answers=ANSWER,
            )
            self.assertEqual(outcome, "admitted")
            assert code is not None
            again = service.submit(
                key=key,
                consent_affirmed=True,
                consent_version=CONSENT_VERSION,
                instrument_version=INSTRUMENT_VERSION,
                answers=ANSWER,
            )
            # AC27-07: a retry after a lost confirmation gets the same code back.
            self.assertEqual(again, ("duplicate", code))
            self.assertEqual(coded(FORM), 1)
            # AC27-11: the status query finds it with the same code and counts nothing.
            before = counters(FORM)
            self.assertEqual(service.status(key), ("stored", code))
            self.assertEqual(
                service.status("SYN-K02-" + "0" * 32), ("not_stored", None)
            )
            self.assertEqual(counters(FORM), before)
            # AC27-08: neither the K02 nor the code is stored in clear anywhere.
            for table in self._tables():
                found = sql(
                    "admin",
                    f"SELECT count(*) FROM {table} AS t WHERE t::text LIKE %s"
                    " OR t::text LIKE %s",
                    f"%{key}%",
                    f"%{code.removeprefix('SYN-RET-')[:19]}%",
                )
                self.assertEqual(found, [(0,)], table)
            # One answer whatever the code: requested, repeated, unknown (not an oracle).
            unknown = new_code()
            for value in (code, code.lower().replace("-", " "), unknown, code):
                self.assertEqual(service.withdraw(value), "received")
            self.assertEqual(service.withdraw("SYN-RET-0000"), "malformed")
            requested = sql(
                "admin",
                "SELECT w.requested FROM withdrawal.codes w"
                " JOIN corpus.responses r USING (response_id) WHERE r.campaign = %s",
                FORM,
            )
            self.assertEqual(requested, [(True,)])
            self.assertEqual(
                sql(
                    "admin",
                    "SELECT coalesce(sum(failures), 0)::integer FROM withdrawal.failed_attempts",
                ),
                [(1,)],  # only the unknown code counts as a failure
            )
        finally:
            storage.close()

    @staticmethod
    def _tables() -> list[str]:
        return [
            table
            for (table,) in sql(
                "admin",
                """SELECT format('%%I.%%I', table_schema, table_name)
                FROM information_schema.tables WHERE table_schema IN
                ('instrument','admission','corpus','audit','ops','withdrawal','snapshot',
                 'aggregate') AND table_type = 'BASE TABLE'""",
            )
        ]

    def test_03_no_response_without_a_fresh_code(self) -> None:
        before = counters(FORM).get("CNT-09", 0)
        taken = code_digest(self.codes[0])
        self.assertEqual(admit_raw(FORM, "SYN-K02-m11-nocode", None), "invalid")
        self.assertEqual(admit_raw(FORM, "SYN-K02-m11-short", b"\x00" * 31), "invalid")
        self.assertEqual(admit_raw(FORM, "SYN-K02-m11-reused", taken), "invalid")
        self.assertEqual(counters(FORM).get("CNT-09", 0), before + 3)
        self.assertEqual(stored(FORM), 1)

    # --- Application, freeze, journal ----------------------------------------------------
    def test_04_pending_withdrawal_blocks_the_freeze_until_applied(self) -> None:
        pause(FORM)
        with self.assertRaises(ResearchStorageError):
            freeze(FORM, "SYN-SNAP-m11-form")
        before = counters(FORM)
        self.assertEqual(run_withdrawals(self.journal), (0, 1, 0))
        after = counters(FORM)
        self.assertEqual(after.get("CNT-10", 0), before.get("CNT-10", 0) + 1)
        self.assertEqual(after.get("CNT-06"), before.get("CNT-06"))  # C_g unchanged
        self.assertEqual((stored(FORM), coded(FORM)), (0, 0))
        self.assertEqual(
            [e.state for e in self.journal.entries()], ["intent", "applied"]
        )
        self.assertEqual(
            sql(
                "backup",
                "SELECT count(*) FROM audit.events WHERE action = 'apply_withdrawal'"
                " AND object_code = %s",
                FORM,
            ),
            [(1,)],
        )
        self.assertEqual(freeze(FORM, "SYN-SNAP-m11-form"), 0)
        self.assertEqual(run_withdrawals(self.journal), (0, 0, 0))  # idempotent
        # AC27-07: once withdrawn and applied there is no code to return any more.
        service, storage = form_service(FORM)
        try:
            self.assertEqual(service.status("SYN-K02-m11-form-1"), ("stored", None))
        finally:
            storage.close()

    def test_05_applied_code_cannot_be_reused_or_replayed(self) -> None:
        ((sequence, campaign),) = sql(
            "admin",
            "SELECT sequence, campaign FROM withdrawal.applied_entries WHERE campaign = %s",
            FORM,
        )
        self.assertEqual(campaign, FORM)
        operator = PostgresWithdrawals.disposable(
            os.environ["RESEARCH_DB_OPERATOR_PASSWORD"]
        )
        try:
            applied = self.journal.entries()[-1].response_digest
            self.assertEqual(operator.apply(applied, sequence), "already_applied")
            self.assertEqual(operator.apply("ab" * 32, 999), "absent")
            # A second journal reusing a sequence of this database is refused (fail closed).
            victim = self._request_ref(self.codes[-1])
            with self.assertRaises(ResearchStorageError):
                operator.apply(victim, sequence)
            with self.assertRaises(
                InvalidJournal
            ):  # the same digest twice in one journal
                journal = new_journal("dup")
                journal.append(victim, "intent")
                journal.append(victim, "intent")
        finally:
            operator.close()
        self.assertEqual(run_withdrawals(self.journal), (0, 1, 0))
        self.assertEqual(stored(REF), 403)

    def _request_ref(self, code: str) -> str:
        self.assertEqual(request(code), "received")
        pending = {
            d
            for (d,) in sql(
                "operator", "SELECT response_digest FROM withdrawal.pending()"
            )
        }
        self.assertEqual(len(pending), 1)
        return str(pending.pop())

    def test_06_withdrawal_after_a_freeze_only_affects_future_snapshots(self) -> None:
        pause(REF)
        self.assertEqual(freeze(REF, "SYN-SNAP-m11-s1"), 403)
        first = self._snapshot_state("SYN-SNAP-m11-s1")
        for code in self.codes[:3]:
            self.assertEqual(request(code), "received")
        with self.assertRaises(ResearchStorageError):
            freeze(REF, "SYN-SNAP-m11-s2")
        self.assertEqual(run_withdrawals(self.journal), (0, 3, 0))
        for code in self.codes[
            :3
        ]:  # requesting an applied code again: same answer, no effect
            self.assertEqual(request(code), "received")
        self.assertEqual(
            sql("operator", "SELECT count(*) FROM withdrawal.pending()"), [(0,)]
        )
        self.assertEqual(
            self._snapshot_state("SYN-SNAP-m11-s1"), first
        )  # rows, salt intact
        self.assertEqual(freeze(REF, "SYN-SNAP-m11-s2"), 400)
        reader = SnapshotReader.disposable(os.environ["RESEARCH_DB_ANALYST_PASSWORD"])
        try:
            s2 = reader.load("SYN-SNAP-m11-s2")
        finally:
            reader.close()
        values = {
            c.code: c.value
            for c in s2.counters
            if c.channel is None and c.instrument_version
        }
        self.assertEqual((values["CNT-06"], values["CNT-10"]), (404, 4))
        self.assertEqual(len(s2.rows), values["CNT-06"] - values["CNT-10"])

    def _snapshot_state(self, code: str) -> tuple[object, ...]:
        return tuple(
            sql(
                "admin",
                """SELECT (SELECT md5(string_agg(encode(sort_key, 'hex') || answers::text, '|'
                                  ORDER BY sort_key)) FROM snapshot.rows WHERE snapshot = %s),
                          (SELECT md5(salt) FROM snapshot.salts WHERE snapshot = %s),
                          (SELECT row_count FROM snapshot.snapshots WHERE code = %s)""",
                code,
                code,
                code,
            )[0]
        )

    # --- Registry of publications ----------------------------------------------------------
    def test_07_publication_registry(self) -> None:
        import analyse_snapshot as command

        reader = SnapshotReader.disposable(os.environ["RESEARCH_DB_ANALYST_PASSWORD"])
        try:
            s1 = reader.load("SYN-SNAP-m11-s1")
        finally:
            reader.close()
        report = analyse(s1, **FP)
        document, markdown = WORK / "s1.json", WORK / "s1.md"
        document.write_bytes(report.document)
        markdown.write_bytes(report.markdown)
        tampered = WORK / "s1-tampered.md"
        tampered.write_bytes(report.markdown + b" ")
        args = argparse.Namespace(
            code="SYN-SNAP-m11-s1", document=document, previous=[]
        )
        with self.assertRaises(ValueError):  # the Markdown must be the derived one
            command.run_publication(argparse.Namespace(**vars(args), markdown=tampered))
        self.assertEqual(
            sql("analyst", "SELECT count(*) FROM snapshot.publications"), [(0,)]
        )
        command.run_publication(argparse.Namespace(**vars(args), markdown=markdown))
        published = sql(
            "analyst",
            "SELECT snapshot, position, document_fingerprint, previous_fingerprints"
            " FROM snapshot.publications WHERE campaign = %s",
            REF,
        )
        self.assertEqual(
            published, [("SYN-SNAP-m11-s1", 1, report.document_fingerprint, [])]
        )
        with self.assertRaises(ValueError):  # already published
            command.run_publication(argparse.Namespace(**vars(args), markdown=markdown))
        # The next analysis must supply exactly the registered publications.
        for supplied in ([], [markdown]):
            with self.subTest(len(supplied)), self.assertRaises(ValueError):
                command.run_analysis(
                    argparse.Namespace(
                        code="SYN-SNAP-m11-s2",
                        previous=supplied,
                        protocol=document,
                        preregistration=document,
                        out=WORK / "never",
                    )
                )
        self.assertFalse((WORK / "never").exists())
        # The database refuses a publication not audited with every registered one.
        refused: tuple[tuple[str, tuple[object, ...]], ...] = (
            ("analyst", ("SYN-SNAP-m11-s2", "e" * 64, "f" * 64, [])),
            ("analyst", ("SYN-SNAP-m11-s2", "e" * 64, "f" * 64, ["0" * 64])),
            (
                "analyst",
                (
                    "SYN-SNAP-m11-s2",
                    report.document_fingerprint,
                    "f" * 64,
                    [report.document_fingerprint],
                ),
            ),  # same document twice
            ("analyst", ("SYN-SNAP-m11-missing", "e" * 64, "f" * 64, [])),
            (
                "analyst",
                ("SYN-SNAP-m11-s2", "E" * 64, "f" * 64, [report.document_fingerprint]),
            ),
        )
        for _role, values in refused:  # read-write sessions: the registry itself refuses
            with (
                self.subTest(str(values[1])[:4]),
                self.assertRaises(
                    (psycopg.errors.RaiseException, psycopg.errors.UniqueViolation)
                ),
            ):
                publish_raw(*values)
        for role in ("app", "operator", "approver", "importer", "backup"):
            with (
                self.subTest(role),
                self.assertRaises(psycopg.errors.InsufficientPrivilege),
            ):
                sql(
                    role,
                    "SELECT snapshot.record_publication(%s, %s, %s, %s)",
                    "SYN-SNAP-m11-s2",
                    "e" * 64,
                    "f" * 64,
                    [report.document_fingerprint],
                )
        for statement in (
            "UPDATE snapshot.publications SET position = 9",
            "DELETE FROM snapshot.publications",
        ):
            with self.subTest(statement), self.assertRaises(psycopg.Error):
                sql("admin", statement)  # immutable even for the owner fixture
        self.assertEqual(len(sql("analyst", "SELECT 1 FROM snapshot.publications")), 1)

    def test_07b_a_third_publication_is_refused(self) -> None:
        """024-E.10.6 (ADR-0026 D11-10): at most two publications per campaign in R0/S0,
        enforced by the function under the campaign lock and by the CHECK on ``position``;
        concurrent attempts included. A refusal writes nothing and leaves the registered
        publications as they were. The fingerprints are of synthetic files: the registry
        checks their order, ``publish`` their content (test_07)."""
        import analyse_snapshot as command

        name = configure("SYN-CAMP-m11-cap")
        for i in range(3):
            self.assertEqual(
                admit_raw(name, f"SYN-K02-m11-cap-{i}", code_digest(new_code())), "admitted"
            )
        pause(name)
        snaps = [f"SYN-SNAP-m11-cap{i}" for i in range(1, 6)]
        for snap in snaps:
            self.assertEqual(freeze(name, snap), 3)
        files: list[Path] = []
        for i in range(1, 6):
            path = WORK / f"cap{i}.json"
            path.write_bytes(
                json.dumps(
                    {
                        "syn": f"cap-{i}",
                        "manifiesto": {
                            "protocolo_huella_sha256": "c" * 64,
                            "preregistro_huella_sha256": "d" * 64,
                            "umbral_k": 10,
                        },
                    }
                ).encode()
            )
            files.append(path)
        digests = [hashlib.sha256(p.read_bytes()).hexdigest() for p in files]

        def record(i: int, previous: list[str]) -> int:
            return publish_raw(snaps[i], digests[i], "f" * 64, previous)

        def registry() -> list[tuple[Any, ...]]:
            return sql(
                "admin",
                "SELECT snapshot, position, document_fingerprint, markdown_fingerprint,"
                " previous_fingerprints, recorded_on, actor FROM snapshot.publications"
                " WHERE campaign = %s ORDER BY position",
                name,
            )

        self.assertEqual(record(0, []), 1)
        # Two concurrent second publications: exactly one is registered.
        with ThreadPoolExecutor(2) as pool:
            racing = [pool.submit(record, i, [digests[0]]) for i in (1, 2)]
            outcomes = []
            for future in racing:
                try:
                    outcomes.append(future.result())
                except psycopg.Error:
                    outcomes.append(None)
        self.assertEqual(sorted(outcomes, key=str), [2, None])
        second = 1 if outcomes[0] == 2 else 2
        state = registry()
        self.assertEqual([r[1] for r in state], [1, 2])
        events = sql(
            "admin",
            "SELECT count(*) FROM audit.events WHERE action = 'record_publication'",
        )
        # A third one is refused, alone or concurrently, with any declared previous list.
        third = [i for i in (1, 2, 3, 4) if i != second]
        for i in third:
            for previous in ([digests[0], digests[second]], [digests[0]], []):
                with (
                    self.subTest(snapshot=i, previous=len(previous)),
                    self.assertRaisesRegex(psycopg.errors.RaiseException, "dos publicaciones"),
                ):
                    record(i, previous)
        with ThreadPoolExecutor(3) as pool:
            racing = [
                pool.submit(record, i, [digests[0], digests[second]]) for i in third
            ]
            for future in racing:
                with self.assertRaisesRegex(psycopg.errors.RaiseException, "dos publicaciones"):
                    future.result()
        # Even a writer that bypasses the function cannot add a third row (owner fixture).
        with self.assertRaises(psycopg.errors.CheckViolation):
            sql(
                "admin",
                "INSERT INTO snapshot.publications (snapshot, campaign, position,"
                " document_fingerprint, markdown_fingerprint, previous_fingerprints,"
                " recorded_on) VALUES (%s, %s, 3, %s, %s, %s, current_date)",
                snaps[3],
                name,
                digests[3],
                "f" * 64,
                [digests[0], digests[second]],
            )
        # The commands stop before any analysis or output.
        supplied = [files[0], files[second]]
        out = WORK / "cap-never"
        with self.assertRaisesRegex(ValueError, "dos publicaciones"):
            command.run_analysis(
                argparse.Namespace(
                    code=snaps[3],
                    previous=supplied,
                    protocol=files[0],
                    preregistration=files[0],
                    out=out,
                )
            )
        self.assertFalse(out.exists())
        with self.assertRaisesRegex(ValueError, "dos publicaciones"):
            command.run_publication(
                argparse.Namespace(
                    code=snaps[3],
                    document=files[3],
                    markdown=files[3],
                    previous=supplied,
                )
            )
        self.assertEqual(registry(), state)
        self.assertEqual(
            sql(
                "admin",
                "SELECT count(*) FROM audit.events WHERE action = 'record_publication'",
            ),
            events,
        )

    @unittest.skipUnless(
        os.environ.get("RESEARCH_WITHDRAWAL_HEAVY") == "1", "auditoría pesada"
    )
    def test_08_second_publication_after_withdrawals_is_audited_jointly(self) -> None:
        import analyse_snapshot as command

        reader = SnapshotReader.disposable(os.environ["RESEARCH_DB_ANALYST_PASSWORD"])
        try:
            s2, publications = reader.load_with_campaign("SYN-SNAP-m11-s2")
            (s1,) = reader.load_many(("SYN-SNAP-m11-s1",))
        finally:
            reader.close()
        self.assertEqual([p.snapshot for p in publications], ["SYN-SNAP-m11-s1"])
        from themis.research.analysis.report import Previous

        first = (WORK / "s1.json").read_bytes()
        try:
            report = analyse(s2, previous=[Previous(s1, first)], **FP)
        except AnalysisError as error:  # fail closed is an accepted outcome; reported
            print(f"segunda publicación no publicable (cierre seguro): {error}")
            return
        document, markdown = WORK / "s2.json", WORK / "s2.md"
        document.write_bytes(report.document)
        markdown.write_bytes(report.markdown)
        command.run_publication(
            argparse.Namespace(
                code="SYN-SNAP-m11-s2",
                document=document,
                markdown=markdown,
                previous=[WORK / "s1.json"],
            )
        )
        self.assertEqual(
            sql(
                "analyst",
                "SELECT position, previous_fingerprints FROM snapshot.publications"
                " WHERE snapshot = 'SYN-SNAP-m11-s2'",
            ),
            [(2, [hashlib.sha256(first).hexdigest()])],
        )
        print("segunda publicación registrada tras retiros")

    # --- Concurrency -----------------------------------------------------------------------
    def test_09_requests_admissions_and_application_concurrently(self) -> None:
        name = configure("SYN-CAMP-m11-race")
        service, storage = form_service(name)
        codes: list[str] = []
        lock = threading.Lock()

        def admit(i: int) -> None:
            outcome, code = service.submit(
                key=f"SYN-K02-m11-race-{i}",
                consent_affirmed=True,
                consent_version=CONSENT_VERSION,
                instrument_version=INSTRUMENT_VERSION,
                answers=ANSWER,
            )
            assert outcome == "admitted" and code is not None
            with lock:
                codes.append(code)

        try:
            with ThreadPoolExecutor(8) as pool:
                list(pool.map(admit, range(40)))
            with ThreadPoolExecutor(8) as pool:
                futures: list[Future[object]] = [
                    pool.submit(admit, i) for i in range(40, 70)
                ]
                futures += [pool.submit(service.withdraw, c) for c in codes[:20]]
                for future in futures:
                    future.result()
        finally:
            storage.close()
        self.assertEqual(run_withdrawals(self.journal), (0, 20, 0))
        values = counters(name)
        self.assertEqual((values["CNT-06"], values.get("CNT-10")), (70, 20))
        self.assertEqual((stored(name), coded(name)), (50, 50))
        # A request racing a freeze: either the freeze is refused or it sees the response.
        pause(name)
        with ThreadPoolExecutor(2) as pool:
            requested = pool.submit(request, codes[20])
            frozen = pool.submit(lambda: _try_freeze(name, "SYN-SNAP-m11-race"))
            self.assertEqual(requested.result(), "received")
            rows = frozen.result()
        self.assertIn(rows, (None, 50))
        self.assertEqual(run_withdrawals(self.journal), (0, 1, 0))
        self.assertEqual(stored(name), 49)

    # --- Privileges --------------------------------------------------------------------------
    def test_10_only_the_intended_roles_reach_withdrawals(self) -> None:
        denied = (
            ("app", "SELECT * FROM withdrawal.pending()"),
            ("app", "SELECT withdrawal.apply('" + "ab" * 32 + "', 1)"),
            ("operator", "SELECT withdrawal.request(sha256('x'))"),
            ("analyst", "SELECT withdrawal.request(sha256('x'))"),
            ("importer", "SELECT * FROM withdrawal.pending()"),
            ("backup", "SELECT withdrawal.apply('" + "ab" * 32 + "', 1)"),
            ("analyst", "SELECT * FROM withdrawal.codes"),
            # r0005: the status query is the app's; the failure signal is the operator's.
            ("operator", "SELECT admission.submission_status('x', sha256('x'), sha256('y'))"),
            ("analyst", "SELECT admission.submission_status('x', sha256('x'), sha256('y'))"),
            ("importer", "SELECT admission.submission_status('x', sha256('x'), sha256('y'))"),
            ("app", "SELECT * FROM withdrawal.failure_windows()"),
            ("analyst", "SELECT * FROM withdrawal.failure_windows()"),
        )
        for role, statement in denied:
            with (
                self.subTest(role=role, statement=statement[:30]),
                self.assertRaises(psycopg.errors.InsufficientPrivilege),
            ):
                sql(role, statement)
        for statement in (
            "UPDATE withdrawal.applied_entries SET campaign = campaign",
            "DELETE FROM withdrawal.applied_entries",
        ):
            with self.subTest(statement), self.assertRaises(psycopg.Error):
                sql("admin", statement)

    # --- TRUNCATE guards (RR-M11-8) ---------------------------------------------------------
    def test_11_immutable_registers_refuse_truncate_even_for_the_owner(self) -> None:
        guarded = sql(
            "admin",
            "SELECT count(*) FROM pg_trigger WHERE tgname = 'no_truncate'"
            " AND NOT tgisinternal AND (tgtype & 32) <> 0",
        )
        self.assertEqual(guarded, [(len(IMMUTABLE),)])
        for table in IMMUTABLE:
            with self.subTest(table), connect("admin") as connection:
                # CASCADE so that a foreign key never answers first; always rolled back.
                with (
                    self.assertRaisesRegex(psycopg.errors.RaiseException, "registro inmutable"),
                    connection.cursor() as cursor,
                ):
                    cursor.execute(f"TRUNCATE {table} CASCADE")
                connection.rollback()
        self.assertGreater(stored(REF), 0)  # nothing was truncated

    # --- Status during an admission in flight (024-F.24 RV-02, 024-F.25) -------------------
    def test_12_status_during_an_admission_in_flight(self) -> None:
        """``not_stored`` is not proof that an admission in flight will not be stored. An
        admission already waiting for the campaign lock is seen by the status query (it waits
        behind it). One that arrives after the answer is stored later, and the new attempt of
        the web, which reuses the same K02, gets ``duplicate`` with the same code: never a
        second response."""
        name = configure("SYN-CAMP-m11-inflight")
        service, storage = form_service(name)

        def submit(key: str) -> tuple[str, str | None]:
            return service.submit(
                key=key,
                consent_affirmed=True,
                consent_version=CONSENT_VERSION,
                instrument_version=INSTRUMENT_VERSION,
                answers=ANSWER,
            )

        def waiting(at_least: int) -> None:
            query = "SELECT count(DISTINCT pid) FROM pg_locks WHERE NOT granted"
            for _ in range(200):
                if sql("admin", query)[0][0] >= at_least:
                    return
                time.sleep(0.05)
            raise AssertionError("no session is waiting for the campaign lock")

        try:
            # A. The admission waits for the campaign lock; the status query waits behind it.
            held = connect("admin")
            try:
                with held.cursor() as cursor:
                    cursor.execute(
                        "SELECT 1 FROM admission.campaigns WHERE code = %s FOR UPDATE", (name,)
                    )
                with ThreadPoolExecutor(2) as pool:
                    try:
                        admitted = pool.submit(submit, "SYN-K02-m11-inflight-a")
                        waiting(1)
                        status = pool.submit(service.status, "SYN-K02-m11-inflight-a")
                        waiting(2)
                    finally:
                        held.rollback()  # never leave the pool waiting for the lock
                    outcome, code = admitted.result()
                    self.assertEqual(outcome, "admitted")
                    self.assertEqual(status.result(), ("stored", code))
            finally:
                held.close()
            # B. The answer comes first and the admission in flight is stored afterwards.
            key = "SYN-K02-m11-inflight-b"
            self.assertEqual(service.status(key), ("not_stored", None))
            outcome, code = submit(key)
            self.assertEqual(outcome, "admitted")
            self.assertEqual(submit(key), ("duplicate", code))  # the web reuses the K02
            # C. Concurrent status queries and admissions: never another code, never two rows.
            keys = [f"SYN-K02-m11-inflight-c{i}" for i in range(30)]
            with ThreadPoolExecutor(8) as pool:
                submissions = {k: pool.submit(submit, k) for k in keys}
                statuses = {k: pool.submit(service.status, k) for k in keys}
                results = {k: submissions[k].result() for k in keys}
                answers = {k: statuses[k].result() for k in keys}
            for k in keys:
                outcome, code = results[k]
                self.assertEqual(outcome, "admitted")
                self.assertIn(answers[k], (("not_stored", None), ("stored", code)))
                self.assertEqual(submit(k), ("duplicate", code))
        finally:
            storage.close()
        self.assertEqual((stored(name), coded(name)), (32, 32))
        values = counters(name)  # status queries count nothing
        self.assertEqual((values["CNT-06"], values["CNT-07"]), (32, 31))

    # --- Operator purges (027, r0007: R-E2-2 and the D-24 withdrawal term) -----------------
    def test_13_operator_purges(self) -> None:
        operator = PostgresWithdrawals.disposable(os.environ["RESEARCH_DB_OPERATOR_PASSWORD"])
        try:
            # A. Hourly counts older than one day go without a new failure (R-E2-2).
            sql("admin", "DELETE FROM withdrawal.failed_attempts")  # fixture
            sql(
                "admin",
                "INSERT INTO withdrawal.failed_attempts (window_start, failures)"
                " SELECT date_trunc('hour', clock_timestamp()) - h * interval '1 hour', 1"
                " FROM unnest(ARRAY[0, 24, 25, 72]) AS h",
            )
            self.assertEqual(operator.purge_failed_attempts(), 2)
            self.assertEqual(len(operator.failure_windows()), 2)
            self.assertEqual(operator.purge_failed_attempts(), 0)
            sql("admin", "DELETE FROM withdrawal.failed_attempts")  # fixture cleanup

            # B. End of the withdrawal term: closed campaign, no pending request.
            name = configure("SYN-CAMP-m11-term")
            service, storage = form_service(name)
            try:
                codes = []
                for i in range(2):
                    outcome, code = service.submit(
                        key=f"SYN-K02-m11-term-{i}",
                        consent_affirmed=True,
                        consent_version=CONSENT_VERSION,
                        instrument_version=INSTRUMENT_VERSION,
                        answers=ANSWER,
                    )
                    assert outcome == "admitted" and code is not None
                    codes.append(code)
                self.assertEqual(service.withdraw(codes[0]), "received")
                with self.assertRaises(ResearchStorageError):
                    operator.close_campaign(name)  # still open
                transition(name, "early_termination")
                with self.assertRaises(ResearchStorageError):
                    operator.close_campaign(name)  # a requested withdrawal is pending
                self.assertEqual(run_withdrawals(self.journal), (0, 1, 0))
                self.assertEqual(operator.close_campaign(name), 1)
                self.assertEqual(operator.close_campaign(name), 0)  # idempotent
                self.assertEqual((stored(name), coded(name)), (1, 0))
                # The same answer for a code after the term; nothing is requested.
                self.assertEqual(service.withdraw(codes[1]), "received")
                self.assertEqual(
                    sql("operator", "SELECT count(*) FROM withdrawal.pending()"), [(0,)]
                )
                self.assertEqual(service.status("SYN-K02-m11-term-1"), ("stored", None))
            finally:
                storage.close()
            self.assertEqual(
                sql(
                    "admin",
                    "SELECT count(*) FROM audit.events"
                    " WHERE action = 'close_withdrawals' AND object_code = %s",
                    name,
                ),
                [(2,)],
            )
            with self.assertRaises(ResearchStorageError):
                operator.close_campaign("SYN-CAMP-m11-unknown")
        finally:
            operator.close()
            sql("admin", "DELETE FROM withdrawal.failed_attempts")  # fixture cleanup
        for role, statement in (
            ("app", "SELECT withdrawal.purge_failed_attempts()"),
            ("analyst", "SELECT withdrawal.purge_failed_attempts()"),
            ("app", f"SELECT withdrawal.close_campaign('{REF}')"),
            ("importer", f"SELECT withdrawal.close_campaign('{REF}')"),
        ):
            with (
                self.subTest(role=role, statement=statement[:30]),
                self.assertRaises(psycopg.errors.InsufficientPrivilege),
            ):
                sql(role, statement)

    # --- Anti-abuse (last: it fills the hourly bucket) ---------------------------------------
    def test_99_unknown_codes_never_lock_out_a_valid_one(self) -> None:
        """AC27-04 (replaces the r0004 hourly lockout): 1 000 unknown codes in an hour are
        counted as an aggregate signal for the operator, and a valid code is still received
        and requested. Nothing per participant is kept."""

        def failures() -> int:
            return int(
                sql(
                    "operator",
                    "SELECT coalesce(sum(failures), 0)::integer"
                    " FROM withdrawal.failure_windows()",
                )[0][0]
            )

        sql("admin", "DELETE FROM withdrawal.failed_attempts")  # fixture: a clean signal
        with connect("app") as connection, connection.cursor() as cursor:
            answers = set()
            for _ in range(1000):
                cursor.execute("SELECT withdrawal.request(%s)", (code_digest(new_code()),))
                row = cursor.fetchone()
                assert row is not None
                answers.add(row[0])
                connection.commit()
        self.assertEqual(answers, {"received"})
        self.assertEqual(failures(), 1000)
        service, storage = form_service(REF)
        try:
            self.assertEqual(service.withdraw(self.codes[10]), "received")
        finally:
            storage.close()
        self.assertEqual(
            sql("operator", "SELECT count(*) FROM withdrawal.pending()"), [(1,)]
        )
        self.assertEqual(failures(), 1000)  # a known code is not a failure
        self.assertEqual(run_withdrawals(self.journal), (0, 1, 0))
        sql("admin", "DELETE FROM withdrawal.failed_attempts")  # fixture cleanup


def _try_freeze(campaign: str, code: str) -> int | None:
    try:
        return freeze(campaign, code)
    except ResearchStorageError:
        return None


SERVICE = "SYN-CAMP-m11-service"


def prepare_service() -> None:
    """Fresh project for the real ``research-withdraw`` service: one admitted response with a
    requested withdrawal and one that stays. Prints counts only."""
    configure(SERVICE)
    service, storage = form_service(SERVICE)
    try:
        codes = []
        for i in range(2):
            outcome, code = service.submit(
                key=f"SYN-K02-m11-service-{i}",
                consent_affirmed=True,
                consent_version=CONSENT_VERSION,
                instrument_version=INSTRUMENT_VERSION,
                answers=ANSWER,
            )
            assert outcome == "admitted" and code is not None
            codes.append(code)
        assert service.withdraw(codes[0]) == "received"
    finally:
        storage.close()
    pending = sql("operator", "SELECT count(*) FROM withdrawal.pending()")[0][0]
    print(f"preparado: respuestas={stored(SERVICE)} pendientes={pending}")


def verify_service() -> None:
    values = counters(SERVICE)
    state = (
        stored(SERVICE),
        coded(SERVICE),
        values.get("CNT-06"),
        values.get("CNT-10"),
        sql("operator", "SELECT count(*) FROM withdrawal.pending()")[0][0],
        sql("admin", "SELECT count(*) FROM withdrawal.applied_entries")[0][0],
    )
    if state != (1, 1, 2, 1, 0, 1):
        raise SystemExit(f"estado inesperado tras el servicio: {state}")
    print("servicio verificado: respuestas=1 CNT-06=2 CNT-10=1 pendientes=0")


if __name__ == "__main__":
    import sys

    if sys.argv[1:] == ["prepare-service"]:
        prepare_service()
    elif sys.argv[1:] == ["verify-service"]:
        verify_service()
    else:
        unittest.main(verbosity=2)
