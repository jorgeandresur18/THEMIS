"""MNE-09 integration checks of frozen snapshots and their analysis on PostgreSQL 17 (CASA).

Run in a fresh disposable project migrated to the head (r0006_campaign_selector since 024-F.28) and
provisioned, through the
``integration-snapshots`` profile. Evaluated operations use the operational roles (operator
freezes, analyst reads, importer loads the MNE-08 reference batch); ``research_admin`` is only
a fixture to try mutations as the owner. A requested withdrawal blocks the freeze (ADR-0026).
ADR-0024,
ADR-0021 §6.1 (AC-25) and negative test 5. Synthetic data only.
"""

from __future__ import annotations

import hashlib
import json
import os
import unittest
from dataclasses import replace
from datetime import date
from pathlib import Path
from typing import Any

import psycopg

from themis.research.analysis.reidentification import assess
from themis.research.analysis.report import AnalysisError, Previous, analyse
from themis.research.analysis.snapshot import CounterValue, Snapshot, SnapshotRow, validate
from themis.research.domain.instrument import CONSENT_VERSION, INSTRUMENT_VERSION
from themis.research.domain.withdrawal_codes import code_digest, new_code
from themis.research.intake.manifest import build_manifest
from themis.research.intake.service import import_batch
from themis.research.lifecycle.inventory_manifest import load_inventory_manifest
from themis.research.storage.batches import PostgresBatchStorage
from themis.research.storage.postgres import ResearchStorageError
from themis.research.storage.snapshots import SnapshotFreezer, SnapshotReader

PINNED = load_inventory_manifest(Path("/research/anchors.json"))[0]
REASON = "SYN-REASON-snapshots"
CAMPAIGN = "SYN-CAMP-REF-M09"
SNAP = "SYN-SNAP-REF-M09"
FP: dict[str, Any] = {"protocol_fingerprint": "c" * 64, "preregistration_fingerprint": "d" * 64}
TECHNICAL = ("K01", "K02", "M01a", "M01b")


def connect(role: str) -> psycopg.Connection[tuple[Any, ...]]:
    return psycopg.connect(
        host="research-db",
        dbname="themis_research_test",
        user=f"research_{role}",
        password=os.environ[f"RESEARCH_DB_{role.upper()}_PASSWORD"],
    )


def sql(role: str, statement: str, *args: object) -> list[tuple[Any, ...]]:
    with connect(role) as connection, connection.cursor() as cursor:
        cursor.execute(statement, args)
        return cursor.fetchall() if cursor.description else []


def transition(campaign: str, action: str) -> None:
    sql("operator", "SELECT admission.request_transition(%s,%s,%s)", campaign, action, REASON)
    sql("approver", "SELECT admission.approve_transition(%s,%s,%s)", campaign, action, REASON)
    sql("operator", "SELECT admission.apply_transition(%s,%s,%s)", campaign, action, REASON)


def today() -> date:
    day = sql("backup", "SELECT (clock_timestamp() AT TIME ZONE 'America/Guayaquil')::date")[0][0]
    assert isinstance(day, date)
    return day


def configure(name: str, *, open_it: bool = True) -> str:
    sql(
        "operator",
        "SELECT admission.configure_campaign(%s,%s,%s::instrument.synthetic_code[])",
        name,
        today(),
        [INSTRUMENT_VERSION],
    )
    if open_it:
        transition(name, "opening")
    return name


def freeze(campaign: str, code: str) -> int:
    freezer = SnapshotFreezer.disposable(os.environ["RESEARCH_DB_OPERATOR_PASSWORD"])
    try:
        return freezer.freeze(campaign, code)
    finally:
        freezer.close()


def load(code: str) -> Snapshot:
    reader = SnapshotReader.disposable(os.environ["RESEARCH_DB_ANALYST_PASSWORD"])
    try:
        return reader.load(code)
    finally:
        reader.close()


def snapshot_count() -> int:
    return int(sql("admin", "SELECT count(*) FROM snapshot.snapshots")[0][0])


def comparable(document: bytes) -> dict[str, object]:
    """Everything but the manifest, whose snapshot fingerprint depends on the salt."""
    data = json.loads(document)
    data.pop("manifiesto")
    return data


def flatten(node: object, path: str = "") -> dict[str, object]:
    if isinstance(node, dict):
        return {
            k: v for key, value in node.items() for k, v in flatten(value, f"{path}/{key}").items()
        }
    if isinstance(node, list):
        return {
            k: v for i, value in enumerate(node) for k, v in flatten(value, f"{path}[{i}]").items()
        }
    return {path: node}


def diff(left: object, right: object) -> list[tuple[str, object, object]]:
    a, b = flatten(left), flatten(right)
    return [(k, a.get(k), b.get(k)) for k in sorted(set(a) | set(b)) if a.get(k) != b.get(k)]


def spearman(order: list[bytes], reference: list[bytes]) -> float:
    """Rank correlation between two orders of the same keys (no ties)."""
    rank = {key: i for i, key in enumerate(reference)}
    n = len(order)
    squares = sum((i - rank[key]) ** 2 for i, key in enumerate(order))
    return 1 - 6 * squares / (n * (n * n - 1))


class Snapshots(unittest.TestCase):
    reference: list[dict[str, object]]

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
        if identity != ("themis_research_test", "research_admin", 17, "r0012_panel_distributions"):
            raise RuntimeError("Identidad o revisión de PostgreSQL no autorizada")
        if snapshot_count():
            raise RuntimeError("Se requiere un perfil sin instantáneas anteriores")
        import build_reference_batch as ref

        records = ref.reference_records()
        configure(CAMPAIGN)
        data = ref.transform(records)
        manifest = build_manifest(
            data,
            campaign=CAMPAIGN,
            batch_code=ref.BATCH,
            instrument_version=INSTRUMENT_VERSION,
            columns=ref.COLUMNS,
        )
        storage = PostgresBatchStorage.disposable(os.environ["RESEARCH_DB_IMPORTER_PASSWORD"])
        try:
            report = import_batch(
                storage,
                storage.anchored_versions(PINNED),
                campaign=CAMPAIGN,
                manifest_bytes=manifest,
                data=data,
                dry_run=False,
            )
        finally:
            storage.close()
        if (report.result, report.admitted_rows) != ("admitted", 404):
            raise RuntimeError(f"Lote de referencia no admitido: {report.result}")
        first: dict[object, dict[str, object]] = {}
        for record in records:
            first.setdefault(record["K02"], record)
        cls.reference = list(first.values())

    # --- Freeze preconditions (all or nothing) -----------------------------------------
    def test_01_open_or_draft_campaigns_are_not_frozen(self) -> None:
        draft = configure("SYN-CAMP-m09-draft", open_it=False)
        for campaign in (CAMPAIGN, draft, "SYN-CAMP-m09-missing"):
            with self.subTest(campaign), self.assertRaises(ResearchStorageError):
                freeze(campaign, "SYN-SNAP-m09-refused")
        self.assertEqual(snapshot_count(), 0)

    def test_02_freeze_reference_campaign(self) -> None:
        sql("operator", "SELECT admission.pause_campaign(%s, 'pause')", CAMPAIGN)
        for code in ("SNAP-no-prefix", "SYN-SNAP-", "SYN-SNAP-a b"):
            with self.subTest(code), self.assertRaises(ResearchStorageError):
                freeze(CAMPAIGN, code)
        self.assertEqual(freeze(CAMPAIGN, SNAP), 404)
        with self.assertRaises(ResearchStorageError):
            freeze(CAMPAIGN, SNAP)
        self.assertEqual(snapshot_count(), 1)
        self.assertEqual(
            sql("backup", "SELECT action, actor FROM audit.events WHERE object_code = %s", SNAP),
            [("freeze_snapshot", "research_operator")],
        )

    # --- Content: AC-25, counters, analysis --------------------------------------------
    def test_03_rows_have_no_k01_and_a_salted_order(self) -> None:
        ids = [
            r
            for (r,) in sql(
                "backup",
                "SELECT response_id FROM corpus.responses WHERE campaign = %s",
                CAMPAIGN,
            )
        ]
        self.assertEqual(len(ids), 404)
        dump = sql("backup", "SELECT string_agg(t::text, '|') FROM snapshot.rows AS t")[0][0]
        self.assertFalse(any(i in dump for i in ids))
        keys = {bytes(k) for (k,) in sql("backup", "SELECT sort_key FROM snapshot.rows")}
        self.assertFalse(keys & {hashlib.sha256(i.encode()).digest() for i in ids})
        salt = bytes(
            sql("backup", "SELECT salt FROM snapshot.salts WHERE snapshot = %s", SNAP)[0][0]
        )
        self.assertEqual(keys, {hashlib.sha256(salt + i.encode()).digest() for i in ids})
        columns = {
            c
            for (c,) in sql(
                "admin",
                "SELECT column_name FROM information_schema.columns"
                " WHERE table_schema = 'snapshot'",
            )
        }
        self.assertFalse(columns & {"response_id", "k01", "k02", "occurred_at", "quality_flags"})
        # 024-E.4 DB-1: ctid and xmin are system columns, so the check above cannot see them.
        # The analyst can read ctid: the physical order must follow the salted key and be
        # unrelated to the order of corpus (arrival). xmin is one value for the whole snapshot.
        physical = [
            bytes(k)
            for (k,) in sql(
                "analyst",
                "SELECT sort_key FROM snapshot.rows WHERE snapshot = %s ORDER BY ctid",
                SNAP,
            )
        ]
        arrival = [
            hashlib.sha256(salt + i.encode()).digest()
            for (i,) in sql(
                "backup",
                "SELECT response_id FROM corpus.responses WHERE campaign = %s ORDER BY ctid",
                CAMPAIGN,
            )
        ]
        # Rows are inserted in sort_key order; the free space map may still place a smaller
        # row in an earlier page, which depends on row sizes, never on arrival.
        by_key, by_arrival = spearman(physical, sorted(physical)), spearman(physical, arrival)
        same_place = sum(1 for a, b in zip(physical, arrival, strict=True) if a == b)
        print(f"\nDB-1: rho(clave)={by_key:.4f} rho(llegada)={by_arrival:.4f} misma={same_place}")
        self.assertGreater(by_key, 0.9)
        self.assertLess(abs(by_arrival), 0.2, "physical order follows arrival")
        self.assertLess(same_place, len(arrival) // 10, "physical order close to arrival")
        xmins = sql(
            "analyst",
            "SELECT count(DISTINCT xmin::text) FROM snapshot.rows WHERE snapshot = %s",
            SNAP,
        )
        self.assertEqual(xmins[0][0], 1)
        # 024-E.4 DB-2: who reads the salt. No grant; only ownership (research_owner and its
        # member research_migrator) and pg_read_all_data (research_backup) reach it.
        readers = {
            role
            for role in ("app", "operator", "approver", "analyst", "backup", "migrator", "importer")
            if sql(
                "admin",
                "SELECT has_table_privilege(%s, 'snapshot.salts', 'SELECT')",
                f"research_{role}",
            )[0][0]
        }
        self.assertEqual(readers, {"backup", "migrator"})

    def test_04_counters_and_header_are_the_frozen_state(self) -> None:
        live = sql(
            "backup",
            "SELECT code, instrument_version, channel, value FROM admission.counters"
            " WHERE campaign = %s ORDER BY 1, 2, 3",
            CAMPAIGN,
        )
        frozen = sql(
            "backup",
            "SELECT code, instrument_version, channel, value FROM snapshot.counters"
            " WHERE snapshot = %s ORDER BY 1, 2, 3",
            SNAP,
        )
        self.assertEqual(frozen, live)
        header = sql(
            "backup",
            "SELECT campaign_status, row_count, schema_revision, frozen_on FROM snapshot.snapshots",
        )
        # r0005 does not replace snapshot.freeze: the snapshot format stays r0004_withdrawal.
        self.assertEqual(header, [("paused", 404, "r0004_withdrawal", today())])

    def test_05_analysis_of_the_database_snapshot_equals_the_reference(self) -> None:
        snap = load(SNAP)
        validate(snap)
        self.assertEqual([r.sort_key for r in snap.rows], sorted(r.sort_key for r in snap.rows))
        report = analyse(snap, **FP)
        self.assertEqual(report.document, analyse(snap, **FP).document)
        rows = tuple(
            SnapshotRow(
                hashlib.sha256(f"other-salt-{i}".encode()).hexdigest(),
                INSTRUMENT_VERSION,
                str(r["M01b"]),
                {
                    k: list(v) if isinstance(v, tuple) else v
                    for k, v in r.items()
                    if k not in TECHNICAL
                },
            )
            for i, r in enumerate(self.reference)
        )
        expected = replace(snap, rows=rows)
        ours, theirs = comparable(report.document), comparable(analyse(expected, **FP).document)
        differences = [(path, value, other) for path, value, other in diff(ours, theirs)]
        self.assertEqual(differences[:10], [], f"{len(differences)} diferencias")
        # A visible change (the published CNT-07 total grows) must change the output.
        counters = (*snap.counters, CounterValue("CNT-07", INSTRUMENT_VERSION, None, 100))
        self.assertNotEqual(
            comparable(report.document),
            comparable(analyse(replace(snap, counters=counters), **FP).document),
        )

    # --- Immutability and privileges ---------------------------------------------------
    def test_06_frozen_content_is_immutable_even_for_the_owner(self) -> None:
        for statement in (
            "UPDATE snapshot.rows SET answers = '{}'::jsonb",
            "DELETE FROM snapshot.rows",
            "UPDATE snapshot.counters SET value = value + 1",
            "DELETE FROM snapshot.versions",
            "UPDATE snapshot.snapshots SET row_count = 0",
            "DELETE FROM snapshot.salts",
        ):
            with self.subTest(statement), self.assertRaises(psycopg.errors.RaiseException):
                sql("admin", statement)

    def test_07_analyst_reads_snapshots_only(self) -> None:
        self.assertEqual(
            sql("analyst", "SELECT count(*) FROM snapshot.rows WHERE snapshot = %s", SNAP),
            [(404,)],
        )
        self.assertEqual(sql("analyst", "SHOW default_transaction_read_only"), [("on",)])
        for statement in (
            "SELECT * FROM corpus.responses",
            "SELECT * FROM admission.counters",
            "SELECT * FROM admission.campaigns",
            "SELECT * FROM snapshot.salts",
            "SELECT * FROM ops.alembic_version",
            "SELECT * FROM audit.events",
            "SELECT admission.admit('SYN-CAMP-x', sha256('x'), true, 'SYN-C', 'SYN-I', '{}',"
            " sha256(uuid_send(gen_random_uuid())))",
            "SELECT snapshot.freeze('SYN-CAMP-x', 'SYN-SNAP-x')",
        ):
            with self.subTest(statement), self.assertRaises(psycopg.errors.InsufficientPrivilege):
                sql("analyst", statement)
        with connect("analyst") as connection:
            connection.execute("SET default_transaction_read_only = off")
            connection.commit()
            with self.assertRaises(psycopg.errors.InsufficientPrivilege):
                connection.execute(
                    "INSERT INTO snapshot.snapshots (code, campaign, campaign_status,"
                    " campaign_opens_on, campaign_deadline_on, frozen_on, row_count,"
                    " schema_revision) VALUES ('SYN-SNAP-x', %s, 'closed', current_date,"
                    " current_date, current_date, 0, 'r0003_snapshots')",
                    (CAMPAIGN,),
                )

    def test_08_other_roles_cannot_freeze_or_read_snapshots(self) -> None:
        for role in ("app", "approver", "importer"):
            with self.subTest(role), self.assertRaises(psycopg.errors.InsufficientPrivilege):
                sql(role, "SELECT snapshot.freeze(%s, 'SYN-SNAP-m09-other')", CAMPAIGN)
        for role in ("app", "operator", "approver", "importer"):
            with self.subTest(role), self.assertRaises(psycopg.errors.InsufficientPrivilege):
                sql(role, "SELECT count(*) FROM snapshot.rows")
        public = sql(
            "admin",
            """SELECT count(*) FROM pg_proc p JOIN pg_namespace n ON n.oid = p.pronamespace
               WHERE n.nspname = 'snapshot'
                 AND has_function_privilege('public', p.oid, 'EXECUTE')""",
        )
        self.assertEqual(public, [(0,)])

    def test_09_a_requested_withdrawal_blocks_the_freeze_until_applied(self) -> None:
        # MNE-11 (ADR-0026): replaces the r0003 rule on objects in the reserved schema.
        other = configure("SYN-CAMP-m09-withdrawal")
        code = new_code()
        admitted = sql(
            "app",
            "SELECT admission.admit(%s, sha256('SYN-K02-m11'), true, %s, %s, '{}', %s)",
            other,
            CONSENT_VERSION,
            INSTRUMENT_VERSION,
            code_digest(code),
        )
        self.assertEqual(admitted, [("admitted",)])
        self.assertEqual(
            sql("app", "SELECT withdrawal.request(%s)", code_digest(code)), [("received",)]
        )
        sql("operator", "SELECT admission.pause_campaign(%s, 'pause')", other)
        with self.assertRaises(ResearchStorageError):
            freeze(other, "SYN-SNAP-m09-withdrawal")
        ((pending,),) = sql("operator", "SELECT response_digest FROM withdrawal.pending()")
        self.assertEqual(sql("operator", "SELECT withdrawal.apply(%s, 1)", pending), [("applied",)])
        self.assertEqual(freeze(other, "SYN-SNAP-m09-withdrawal"), 0)
        empty = load("SYN-SNAP-m09-withdrawal")
        validate(empty)
        # MNE-10 (RB-17): N_val = 0 cannot be declared safely, so nothing is published.
        with self.assertRaises(AnalysisError):
            analyse(empty, **FP)

    def test_10_successive_publications_are_audited_together(self) -> None:
        # A second freeze of the paused campaign (MNE-10): the reader lists the other
        # snapshots of the campaign, and the joint audit reproduces the first publication.
        second = "SYN-SNAP-REF-M10b"
        self.assertEqual(freeze(CAMPAIGN, second), 404)
        reader = SnapshotReader.disposable(os.environ["RESEARCH_DB_ANALYST_PASSWORD"])
        try:
            current, publications = reader.load_with_campaign(second)
            (earlier,) = reader.load_many((SNAP,))
        finally:
            reader.close()
        self.assertEqual(publications, ())  # MNE-11: nothing registered as published here
        first = analyse(earlier, **FP)
        joint = analyse(current, previous=[Previous(earlier, first.document)], **FP)
        manifest = json.loads(joint.document)["manifiesto"]
        self.assertEqual(
            manifest["publicaciones_previas"],
            [{"instantanea": SNAP, "huella_sha256": first.document_fingerprint}],
        )
        # The same responses: the joint audit may only hide more (its interval search is
        # conservative on the duplicated system), never show what the first one hid.
        ours, theirs = comparable(joint.document), comparable(first.document)
        ours.pop("divulgacion")
        theirs.pop("divulgacion")
        changes = diff(ours, theirs)
        self.assertTrue(all(mine == "suprimido" for _, mine, _ in changes), changes[:5])
        print(f"auditoría conjunta con las mismas respuestas: {len(changes)} supresiones más")
        with self.assertRaises(AnalysisError):  # a document that was not published from it
            analyse(current, previous=[Previous(earlier, first.document + b" ")], **FP)

    def test_11_pa23_assessment_runs_on_the_frozen_snapshot(self) -> None:
        assessment = assess(load(SNAP))
        combos = assessment["combinaciones"]
        assert isinstance(combos, list)
        self.assertTrue(all(c["respuestas"] <= 404 for c in combos))


if __name__ == "__main__":
    unittest.main(verbosity=2)
