"""HER-05 integration checks of the atomic batch intake on PostgreSQL 17 (CASA).

Run in a fresh disposable project migrated to the head revision and provisioned, through the
``integration-batches`` profile. Evaluated operations use the operational roles; the bootstrap
role ``research_admin`` is only a fixture to move deadlines, hold a lock, preset a counter or
inject a fault. Cases follow S0 v0.4 §10 (SYN-C4), ADR-0023 (AC23, N23). Synthetic data only.
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import os
import threading
import time
import unittest
from collections.abc import Callable, Mapping, Sequence
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path
from typing import Any, cast

import psycopg
from psycopg.types.json import Jsonb

from themis.research.domain.instrument import CONSENT_VERSION, INSTRUMENT_VERSION, VARIABLES
from themis.research.intake.manifest import build_manifest
from themis.research.intake.parser import expected_columns, parse_structure
from themis.research.intake.report import ImportReport
from themis.research.intake.service import import_batch
from themis.research.lifecycle.inventory_manifest import load_inventory_manifest
from themis.research.storage.batches import PostgresBatchStorage
from themis.research.storage.postgres import ResearchStorageError

PINNED = load_inventory_manifest(Path("/research/anchors.json"))[0]
HISTORICAL = "SYN-INSTR-S0-v0.1"
UNKNOWN = "SYN-INSTR-S0-v9.9"
REASON = "SYN-REASON-batches"
COLUMNS = list(expected_columns(VARIABLES))
V = INSTRUMENT_VERSION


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


CREATED: list[str] = []
FIXTURE_COUNTERS: set[str] = set()


def campaign(suffix: str, versions: Sequence[str] = (V,), *, open_it: bool = True) -> str:
    name = suffix if suffix.startswith("SYN-") else f"SYN-CAMP-b-{suffix}"
    sql(
        "operator",
        "SELECT admission.configure_campaign(%s,%s,%s::instrument.synthetic_code[])",
        name,
        today(),
        list(versions),
    )
    if open_it:
        transition(name, "opening")
    CREATED.append(name)
    return name


def answers() -> dict[str, object]:
    row: dict[str, object] = dict.fromkeys(VARIABLES, "AB")
    row.update(V16="SE", V06b="SE", V06c="SE")
    return row


def admit(name: str, key: str, *, affirmed: bool = True) -> object:
    digest = hashlib.sha256(key.encode("ascii")).digest()
    return sql(
        "app",
        "SELECT admission.admit(%s,%s,%s,%s,%s,%s, sha256(uuid_send(gen_random_uuid())))",
        name,
        digest,
        affirmed,
        CONSENT_VERSION,
        V,
        Jsonb(answers()),
    )[0][0]


def prefill(name: str, count: int) -> None:
    rows = sql(
        "app",
        """SELECT admission.admit(
            %s, sha256(convert_to('SYN-K02-prefill-' || n, 'UTF8')), true, %s, %s, %s,
                sha256(uuid_send(gen_random_uuid()))
        ) FROM generate_series(1, %s) AS series(n)""",
        name,
        CONSENT_VERSION,
        V,
        Jsonb(answers()),
        count,
    )
    assert all(r == ("admitted",) for r in rows), rows[-1:]


def counters(name: str) -> dict[tuple[str, str | None], int]:
    rows = sql(
        "backup",
        "SELECT code, instrument_version, value FROM admission.counters WHERE campaign = %s",
        name,
    )
    return {(code, version): value for code, version, value in rows}


def delta(before: Mapping[Any, int], after: Mapping[Any, int]) -> dict[Any, int]:
    keys = set(before) | set(after)
    return {
        k: after.get(k, 0) - before.get(k, 0) for k in keys if after.get(k, 0) != before.get(k, 0)
    }


def stored(name: str) -> tuple[int, int]:
    responses = sql("backup", "SELECT count(*) FROM corpus.responses WHERE campaign = %s", name)
    keys = sql("backup", "SELECT count(*) FROM admission.submission_keys WHERE campaign = %s", name)
    return responses[0][0], keys[0][0]


def state(name: str) -> tuple[Any, ...]:
    return sql(
        "backup", "SELECT status, close_reason FROM admission.campaigns WHERE code = %s", name
    )[0]


def audit(name: str) -> dict[str, int]:
    rows = sql(
        "backup",
        """SELECT action, count(*) FROM audit.events
           WHERE object_code = %s OR object_code IN (
               SELECT batch_code FROM admission.batches WHERE campaign = %s)
           GROUP BY action""",
        name,
        name,
    )
    return {action: n for action, n in rows if "batch" in action}


def expire_in(name: str, seconds: float) -> None:
    sql(
        "admin",
        "UPDATE admission.campaigns SET deadline = clock_timestamp() + make_interval(secs => %s)"
        " WHERE code = %s",
        seconds,
        name,
    )


def row(key: str, **values: str) -> dict[str, str]:
    data: dict[str, str] = {k: str(v) for k, v in answers().items()}
    data.update(K02=key, M01a=V, M01b=CONSENT_VERSION, consent_affirmed="yes")
    data.update(values)
    return data


def rows(prefix: str, count: int, **values: str) -> list[dict[str, str]]:
    return [row(f"SYN-K02-{prefix}-{n}", **values) for n in range(count)]


def lot(
    name: str,
    lot_rows: Sequence[Mapping[str, str]],
    *,
    columns: Sequence[str] = COLUMNS,
    batch: str | None = None,
    version: str = V,
    newline: str = "\n",
) -> tuple[bytes, bytes]:
    # A batch code unique to the campaign by default, so audit events never mix campaigns.
    batch = batch or f"SYN-BATCH-{name.removeprefix('SYN-CAMP-')}"
    buffer = io.StringIO(newline="")
    writer = csv.writer(buffer, lineterminator=newline)
    writer.writerow(columns)
    for r in lot_rows:
        writer.writerow([r.get(c, "") for c in columns])
    data = buffer.getvalue().encode("utf-8")
    manifest = build_manifest(
        data, campaign=name, batch_code=batch, instrument_version=version, columns=list(columns)
    )
    return manifest, data


def run(
    name: str,
    manifest: bytes,
    data: bytes,
    *,
    dry_run: bool = False,
    parse: Callable[..., Any] = parse_structure,
) -> ImportReport:
    storage = PostgresBatchStorage.disposable(os.environ["RESEARCH_DB_IMPORTER_PASSWORD"])
    try:
        return import_batch(
            storage,
            storage.anchored_versions(PINNED),
            campaign=name,
            manifest_bytes=manifest,
            data=data,
            dry_run=dry_run,
            parse=parse,
        )
    finally:
        storage.close()


def send(name: str, lot_rows: Sequence[Mapping[str, str]], **options: Any) -> ImportReport:
    run_options = {k: options.pop(k) for k in ("dry_run", "parse") if k in options}
    manifest, data = lot(name, lot_rows, **options)
    return run(name, manifest, data, **run_options)


class BatchIntake(unittest.TestCase):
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
        # r0006_campaign_selector since the reconciliation (024-F.28); every admitted row carries a
        # code digest.
        if identity != ("themis_research_test", "research_admin", 17, "r0012_panel_distributions"):
            raise RuntimeError("Identidad o revisión de PostgreSQL no autorizada")
        if sql("backup", "SELECT EXISTS (SELECT FROM admission.batches)")[0][0]:
            raise RuntimeError("Se requiere un perfil sin lotes de pruebas anteriores")

    def assertOutcome(self, report: ImportReport, result: str) -> None:
        self.assertEqual(report.result, result, report)

    # --- Positive cases ------------------------------------------------------------------
    def test_c4_01_admission_counters_batch_and_audit(self) -> None:
        name = campaign("c01")
        report = send(name, rows("c01", 10))
        self.assertOutcome(report, "admitted")
        self.assertEqual((report.admitted_rows, report.duplicate_rows), (10, 0))
        self.assertEqual(counters(name), {("CNT-06", V): 10})
        self.assertEqual(stored(name), (10, 10))
        self.assertEqual(
            sql(
                "backup",
                "SELECT declared_rows, admitted_rows, duplicate_rows, actor"
                " FROM admission.batches WHERE campaign = %s",
                name,
            ),
            [(10, 10, 0, "research_importer")],
        )
        self.assertEqual(audit(name), {"admit_batch": 1})

    def test_c4_02_exact_capacity_closes_by_limit(self) -> None:
        name = campaign("c02")
        prefill(name, 480)
        self.assertOutcome(send(name, rows("c02", 20)), "admitted")
        self.assertEqual(state(name), ("closed", "limit"))
        self.assertEqual(counters(name)[("CNT-06", V)], 500)

    def test_c4_03_04_45_46_duplicates_across_channels(self) -> None:
        name = campaign("c03")
        self.assertEqual(admit(name, "SYN-K02-c03-ind"), "admitted")
        self.assertEqual(admit(name, "SYN-K02-c03-rej", affirmed=False), "consent_missing")
        lot_rows = [
            *rows("c03", 10),
            row("SYN-K02-c03-0"),
            row("SYN-K02-c03-ind"),
            row("SYN-K02-c03-rej"),
        ]
        before = counters(name)
        report = send(name, lot_rows)
        self.assertOutcome(report, "admitted")
        self.assertEqual((report.admitted_rows, report.duplicate_rows), (11, 2))  # C4-03, C4-46
        self.assertEqual(delta(before, counters(name)), {("CNT-06", V): 11, ("CNT-07", V): 2})
        self.assertEqual(admit(name, "SYN-K02-c03-5"), "duplicate")  # C4-45
        report = send(name, rows("c03", 5), batch="SYN-BATCH-02")  # C4-04
        self.assertOutcome(report, "admitted")
        self.assertEqual((report.admitted_rows, report.duplicate_rows), (0, 5))

    # --- Closure and state ---------------------------------------------------------------
    def test_c4_05_06_07_26_27_closure_counts_cnt19(self) -> None:
        limit = campaign("c05")
        prefill(limit, 500)
        self.assertEqual(state(limit), ("closed", "limit"))
        deadline = campaign("c06")
        expire_in(deadline, 0)
        self.assertEqual(admit(deadline, "SYN-K02-c06-ind"), "deadline")
        early = campaign("c07")
        transition(early, "early_termination")
        defense = campaign("c26")
        FIXTURE_COUNTERS.add(defense)  # C_g preset without rows: excluded from §7.7 below
        sql(
            "admin",
            "INSERT INTO admission.counters (campaign, instrument_version, code, value)"
            " VALUES (%s, %s, 'CNT-06', 500)",
            defense,
            V,
        )
        paused = campaign("c27")
        sql("operator", "SELECT admission.pause_campaign(%s, 'pause')", paused)
        expire_in(paused, 0)
        cases: list[tuple[str, dict[str, Any], str, tuple[str, str | None]]] = [
            (limit, {}, "closed_limit", ("CNT-19", V)),
            (deadline, {"columns": [*COLUMNS, "ruc"]}, "closed_deadline", ("CNT-19", V)),
            (early, {"version": UNKNOWN}, "closed_early", ("CNT-19", None)),
            (defense, {}, "limit", ("CNT-19", V)),
            (paused, {}, "deadline", ("CNT-19", V)),
        ]
        for name, options, expected, counter in cases:
            with self.subTest(expected):
                before, kept = counters(name), stored(name)
                self.assertOutcome(send(name, rows(name[-3:], 3), **options), expected)
                self.assertEqual(delta(before, counters(name)), {counter: 1})
                self.assertEqual(stored(name), kept)
                self.assertEqual(audit(name).get("reject_batch_closed"), 1)
        self.assertEqual(state(defense), ("closed", "limit"))
        self.assertEqual(state(paused), ("closed", "deadline"))

    def test_c4_08_09_paused_and_draft_are_not_counted(self) -> None:
        paused = campaign("c08")
        sql("operator", "SELECT admission.pause_campaign(%s, 'pause')", paused)
        draft = campaign("c09", open_it=False)
        for name, expected in ((paused, "paused"), (draft, "not_open")):
            with self.subTest(expected):
                self.assertOutcome(send(name, rows(name[-3:], 2)), expected)
                self.assertEqual(counters(name), {})
                self.assertEqual(audit(name), {})

    # --- Invalid lots: CNT-20 -----------------------------------------------------------
    def test_invalid_lots_count_cnt20_once(self) -> None:
        cases: list[tuple[str, dict[str, Any], list[dict[str, str]], str | None]] = [
            ("c10", {"columns": [*COLUMNS, "ruc"]}, rows("c10", 2), V),
            ("c11", {"columns": ["K01", *COLUMNS]}, rows("c11", 2), V),
            ("c12", {"columns": [*COLUMNS, "M02"]}, rows("c12", 2), V),
            ("c13", {}, [row("SYN-K02-c13-0"), row("SYN-K02-c13-1", consent_affirmed="")], V),
            ("c14", {}, [row("SYN-K02-c14-0", M01b="SYN-CONS-Z")], V),
            ("c16", {}, [row("SYN-K02-c16-0", M01a=HISTORICAL)], V),
            ("c17", {}, [row("SYN-K02-c17-0", V03="act_g99")], V),
            ("c18", {}, [row("SYN-K02-c18-0"), row("SYN-K02-c18-0", V03="act_g01")], V),
            ("c51", {}, [row("SYN-K02-c51-0", consent_affirmed="YES")], V),
            ("c55", {"version": UNKNOWN, "columns": [*COLUMNS, "ruc"]}, rows("c55", 2), None),
            ("c57", {}, [row("SYN-K02-c57-0"), row("SYN-K02-c57-1", M01a=HISTORICAL)], V),
        ]
        for suffix, options, lot_rows, version in cases:
            with self.subTest(suffix):
                name = campaign(suffix, (V, HISTORICAL))
                self.assertOutcome(send(name, lot_rows, **options), "invalid")
                self.assertEqual(counters(name), {("CNT-20", version): 1})
                self.assertEqual(stored(name), (0, 0))
                self.assertEqual(audit(name), {"reject_batch_invalid": 1})
        name = campaign("c15", (V, HISTORICAL))  # retired version declared (E-01 at N0)
        self.assertOutcome(send(name, rows("c15", 2), version=HISTORICAL), "invalid")
        self.assertEqual(counters(name), {("CNT-20", HISTORICAL): 1})

    def test_c4_21_36_56_batch_code_and_manifest_columns(self) -> None:
        name = campaign("c21")
        self.assertOutcome(send(name, rows("c21", 3)), "admitted")
        before = counters(name)
        self.assertOutcome(send(name, rows("c21b", 3)), "invalid")  # same code, other file
        self.assertOutcome(send(name, rows("c21", 3), newline="\r\n"), "invalid")  # C4-36
        self.assertEqual(delta(before, counters(name)), {("CNT-20", V): 2})
        manifest, data = lot(name, rows("c56", 2), batch="SYN-BATCH-56")
        altered = manifest.replace(b'"columns":["K02"', b'"columns":["K02","extra"', 1)
        self.assertNotEqual(altered, manifest)
        self.assertOutcome(run(name, altered, data), "invalid")  # C4-56: L7, not L0

    def test_c4_19_20_manifest_refusals_are_not_counted(self) -> None:
        name = campaign("c19")
        manifest, data = lot(name, rows("c19", 2))
        body = json.loads(manifest)
        tampered = json.dumps({**body, "file_sha256": "0" * 64}).encode()
        dated = json.dumps({**body, "created": "2026-12-18"}).encode()
        for bad in (tampered, dated, manifest.replace(b"synthetic", b"real")):
            self.assertOutcome(run(name, bad, data), "manifest_rejected")
        self.assertOutcome(run(name, manifest, data + b"\n"), "manifest_rejected")
        self.assertEqual(counters(name), {})

    def test_t06_structural_variants_campaign_and_same_file(self) -> None:
        # Nonexistent campaign: not_open, nothing counted or written.
        ghost = "SYN-CAMP-b-ghost"
        manifest, data = lot(ghost, rows("ghost", 2))
        self.assertOutcome(run(ghost, manifest, data), "not_open")
        self.assertEqual(
            sql("backup", "SELECT count(*) FROM audit.events WHERE object_code = %s", ghost), [(0,)]
        )
        # Structural variants with a well-formed manifest: one CNT-20 each, nothing stored.
        name = campaign("t06")
        base = lot(name, rows("t06", 2))[1]
        repeated = [*COLUMNS[:-1], COLUMNS[1]]
        swapped = [COLUMNS[1], COLUMNS[0], *COLUMNS[2:]]
        variants = {
            "repeated": lot(name, rows("t06", 2), columns=repeated)[1],
            "swapped": lot(name, rows("t06", 2), columns=swapped)[1],
            "bom": b"\xef\xbb\xbf" + base,
            "utf8": base.replace(b"AB", b"\xff", 1),
            "rfc4180": base.replace(b"SYN-K02-t06-0", b'"SYN-K02-t06-0"x', 1),
            "non-ascii key": base.replace(b"SYN-K02-t06-0", "SYN-K02-ñ".encode(), 1),
        }
        for index, (label, data) in enumerate(variants.items()):
            with self.subTest(label):
                body = {
                    "format": "SYN-BATCH-MANIFEST-v1",
                    "campaign": name,
                    "batch_code": f"SYN-BATCH-t06-{index}",
                    "instrument_version": V,
                    "file_sha256": hashlib.sha256(data).hexdigest(),
                    "file_bytes": len(data),
                    "rows": 2,
                    "columns": COLUMNS,
                    "dataset_kind": "synthetic",
                }
                self.assertOutcome(run(name, json.dumps(body).encode(), data), "invalid")
        self.assertEqual(counters(name), {("CNT-20", V): len(variants)})
        self.assertEqual(stored(name), (0, 0))
        # The same file under another batch code is the same lot (L1 precedes E-04).
        same = campaign("t06-same")
        lot_rows = rows("t06s", 2)
        manifest, data = lot(same, lot_rows)
        self.assertOutcome(run(same, manifest, data), "admitted")
        other = lot(same, lot_rows, batch="SYN-BATCH-t06-other")[0]
        self.assertOutcome(run(same, other, data), "already_admitted")
        self.assertEqual(counters(same), {("CNT-06", V): 2})

    def test_t07_increment_by_refuses_non_positive_amounts(self) -> None:
        name = campaign("t07")
        call = "SELECT admission.increment_by(%s, %s, 'CNT-20', %s)"
        for amount in (-1, None):
            with self.subTest(amount=amount), self.assertRaises(psycopg.errors.RaiseException):
                sql("admin", call, name, V, amount)
        sql("admin", call, name, V, 0)
        self.assertEqual(counters(name), {})  # zero writes nothing

    # --- Capacity ------------------------------------------------------------------------
    def test_capacity_cases(self) -> None:
        name = campaign("c22")
        prefill(name, 480)
        self.assertOutcome(send(name, rows("c22", 30)), "capacity")  # C4-22
        self.assertOutcome(
            send(name, rows("c24", 30, V03="act_g99"), batch="SYN-BATCH-24"), "capacity"
        )
        self.assertOutcome(
            send(name, rows("c25", 30), columns=[*COLUMNS, "ruc"], batch="SYN-BATCH-25"), "invalid"
        )
        self.assertEqual(counters(name), {("CNT-06", V): 480, ("CNT-13", V): 2, ("CNT-20", V): 1})
        self.assertEqual(audit(name), {"reject_batch_capacity": 2, "reject_batch_invalid": 1})
        lot_rows = [*rows("c23", 20), row("SYN-K02-prefill-1")]  # C4-23
        report = send(name, lot_rows, batch="SYN-BATCH-23")
        self.assertOutcome(report, "admitted")
        self.assertEqual((report.admitted_rows, report.duplicate_rows), (20, 1))
        self.assertEqual(state(name), ("closed", "limit"))
        fresh = campaign("c28")
        self.assertOutcome(send(fresh, rows("c28", 501)), "capacity")  # C4-28
        self.assertEqual(counters(fresh), {("CNT-13", V): 1})

    # --- Idempotency ---------------------------------------------------------------------
    def test_reimport_is_idempotent(self) -> None:
        name = campaign("c32")
        manifest, data = lot(name, rows("c32", 4))
        self.assertOutcome(run(name, manifest, data), "admitted")
        before, kept, events = counters(name), stored(name), audit(name)
        self.assertOutcome(run(name, manifest, data), "already_admitted")  # C4-32
        transition(name, "early_termination")
        self.assertOutcome(run(name, manifest, data), "already_admitted")  # C4-33
        self.assertEqual((counters(name), stored(name), audit(name)), (before, kept, events))
        other = campaign("c37")
        self.assertOutcome(send(other, rows("c37", 4)), "admitted")
        report = send(other, rows("c37", 4), batch="SYN-BATCH-02", newline="\r\n")  # C4-37
        self.assertEqual(
            (report.result, report.admitted_rows, report.duplicate_rows), ("admitted", 0, 4)
        )

    def test_c4_34_concurrent_identical_imports(self) -> None:
        name = campaign("c34")
        manifest, data = lot(name, rows("c34", 6))
        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(lambda _: run(name, manifest, data).result, range(2)))
        self.assertCountEqual(results, ["admitted", "already_admitted"])
        self.assertEqual(stored(name), (6, 6))

    def test_c4_35_rejected_lot_counts_again(self) -> None:
        name = campaign("c35")
        prefill(name, 480)
        manifest, data = lot(name, rows("c35", 30))
        for _ in range(2):
            self.assertOutcome(run(name, manifest, data), "capacity")
        self.assertEqual(counters(name)[("CNT-13", V)], 2)
        digest = hashlib.sha256(data).digest()
        self.assertEqual(
            sql("backup", "SELECT count(*) FROM admission.batches WHERE file_digest = %s", digest),
            [(0,)],
        )  # DC4-05, AC23-07

    # --- Concurrency ---------------------------------------------------------------------
    def test_c4_29_30_lots_and_individuals_near_the_limit(self) -> None:
        name = campaign("c29")
        prefill(name, 490)

        def job(n: int) -> str:
            if n == 0:
                return send(name, rows("c29", 15)).result
            return cast(str, admit(name, f"SYN-K02-c29-ind-{n}"))

        with ThreadPoolExecutor(max_workers=7) as pool:
            results = list(pool.map(job, range(7)))
        c_g = counters(name)[("CNT-06", V)]
        self.assertLessEqual(c_g, 500)
        self.assertEqual(stored(name)[0], c_g)
        self.assertIn(results[0], ("admitted", "capacity", "closed_limit"))
        pair = campaign("c30")
        prefill(pair, 490)
        with ThreadPoolExecutor(max_workers=2) as pool:
            outcomes = list(
                pool.map(
                    lambda n: send(pair, rows(f"c30-{n}", 8), batch=f"SYN-BATCH-{n}").result, (1, 2)
                )
            )
        self.assertCountEqual(outcomes, ["admitted", "capacity"])
        self.assertEqual(counters(pair)[("CNT-06", V)], 498)

    def test_c4_31_deadline_between_check_and_decision(self) -> None:
        name = campaign("c31")
        expire_in(name, 1.0)

        def slow_parse(*args: Any) -> Any:
            time.sleep(1.5)
            return parse_structure(*args)

        self.assertOutcome(send(name, rows("c31", 3), parse=slow_parse), "deadline")
        self.assertEqual(counters(name), {("CNT-19", V): 1})
        self.assertEqual(state(name), ("closed", "deadline"))
        self.assertEqual(stored(name), (0, 0))

    def test_c4_52_lock_timeout_counts_nothing(self) -> None:
        name = campaign("c52")
        held = threading.Event()

        def hold() -> None:
            with connect("admin") as connection, connection.cursor() as cursor:
                cursor.execute(
                    "SELECT 1 FROM admission.campaigns WHERE code = %s FOR UPDATE", (name,)
                )
                held.set()
                time.sleep(7)

        holder = threading.Thread(target=hold)
        holder.start()
        held.wait(5)
        with self.assertRaises(ResearchStorageError):
            send(name, rows("c52", 2))
        holder.join()
        self.assertEqual(counters(name), {})

    # --- One decision, simulation, internal error ---------------------------------------
    def test_c4_44_second_decision_rolls_back_the_transaction(self) -> None:
        name = campaign("c44")
        transition(name, "early_termination")
        call = "SELECT admission.admit_batch(%s, 'SYN-BATCH-44', %s, %s, 1, NULL, NULL, NULL)"
        with connect("importer") as connection, connection.cursor() as cursor:
            cursor.execute(call, (name, b"\x01" * 32, V))
            with self.assertRaises(psycopg.errors.RaiseException):
                cursor.execute(call, (name, b"\x01" * 32, V))
        self.assertEqual(counters(name), {})

    def test_c4_42_43_simulations_have_no_effect(self) -> None:
        name = campaign("c42")
        report = send(name, rows("c42", 3), dry_run=True)
        self.assertEqual((report.result, report.dry_run), ("admitted", True))
        expire_in(name, 0)
        report = send(name, rows("c42", 3), dry_run=True)
        self.assertEqual(report.result, "deadline")
        self.assertEqual((counters(name), stored(name), audit(name)), ({}, (0, 0), {}))
        self.assertEqual(state(name), ("open", None))

    def test_c4_38_internal_error_rolls_back_everything(self) -> None:
        name = campaign("c38")
        sql(
            "admin",
            """CREATE FUNCTION ops.syn_fault() RETURNS trigger LANGUAGE plpgsql AS
            $$ BEGIN RAISE EXCEPTION 'SYN fault'; END $$;
            CREATE TRIGGER syn_fault BEFORE INSERT ON admission.batches
            FOR EACH ROW EXECUTE FUNCTION ops.syn_fault();""",
        )
        try:
            with self.assertRaises(ResearchStorageError):
                send(name, rows("c38", 3))
        finally:
            sql(
                "admin",
                "DROP TRIGGER syn_fault ON admission.batches; DROP FUNCTION ops.syn_fault();",
            )
        self.assertEqual((counters(name), stored(name), audit(name)), ({}, (0, 0), {}))

    # --- Privileges, codes and minimization ---------------------------------------------
    def test_n23_privileges(self) -> None:
        call = "SELECT admission.batch_status('SYN-CAMP-x', %s, 'SYN-BATCH-x', 'SYN-x')"
        for role in ("app", "operator", "approver", "analyst", "backup"):
            with self.subTest(role), self.assertRaises(psycopg.errors.InsufficientPrivilege):
                sql(role, call, b"\x00" * 32)
        for statement in (
            "SELECT * FROM corpus.responses",
            "SELECT * FROM admission.batches",
            "SELECT * FROM audit.events",
            "SELECT admission.admit('SYN-CAMP-x', sha256('x'), true, 'SYN-C', 'SYN-I', '{}',"
            " sha256(uuid_send(gen_random_uuid())))",
            "SELECT admission.increment_by('SYN-CAMP-x', NULL, 'CNT-19', 1)",
        ):
            with self.subTest(statement), self.assertRaises(psycopg.errors.InsufficientPrivilege):
                sql("importer", statement)
        name = campaign("n23")
        self.assertOutcome(send(name, rows("n23", 1)), "admitted")
        with self.assertRaises(psycopg.errors.RaiseException):
            sql("admin", "UPDATE admission.batches SET admitted_rows = 0 WHERE campaign = %s", name)

    def test_ac23_02_code_domain_and_residual_slot(self) -> None:
        name = campaign("ac02")
        insert = (
            "INSERT INTO admission.counters (campaign, instrument_version, code, value)"
            " VALUES (%s, %s, %s, 1)"
        )
        for version, code in ((V, "CNT-18"), (None, "CNT-06"), (V, "CNT-14")):
            with self.subTest(code=code), self.assertRaises(psycopg.errors.CheckViolation):
                sql("admin", insert, name, version, code)
        for code in ("CNT-13", "CNT-19", "CNT-20"):
            sql("admin", insert, name, None, code)  # residual slot admitted
        self.assertEqual(len(counters(name)), 3)

    def test_c4_ref_reference_batch(self) -> None:
        import build_reference_batch as ref

        name = campaign(ref.CAMPAIGN)
        manifest, data = ref.reference_lot(ref.reference_records())
        self.assertEqual(hashlib.sha256(data).hexdigest(), ref.HER05_GOLDEN)
        report = run(name, manifest, data)
        self.assertEqual(
            (report.result, report.admitted_rows, report.duplicate_rows), ("admitted", 404, 29)
        )
        self.assertOutcome(run(name, manifest, data), "already_admitted")

    # --- Global invariants, last -------------------------------------------------------
    def test_zz_invariants_and_channel_split(self) -> None:
        for name in CREATED:
            if name in FIXTURE_COUNTERS:
                continue
            with self.subTest(name):
                values = counters(name)
                saved = sum(v for (code, _), v in values.items() if code == "CNT-06")
                self.assertEqual(stored(name)[0], saved)  # §7.7 without withdrawals
                self.assertLessEqual(saved, 500)
                self.assertNotIn(("CNT-06", None), values)
                admitted, duplicates = sql(
                    "backup",
                    "SELECT coalesce(sum(admitted_rows), 0), coalesce(sum(duplicate_rows), 0)"
                    " FROM admission.batches WHERE campaign = %s",
                    name,
                )[0]
                self.assertLessEqual(admitted, saved)  # IB-07: channel C part of CNT-06
                cnt07 = sum(v for (code, _), v in values.items() if code == "CNT-07")
                self.assertLessEqual(duplicates, cnt07)  # IB-07: channel C part of CNT-07
        forbidden = sql(
            "backup",
            """SELECT count(*) FROM audit.events
               WHERE object_code LIKE '%%v9.9%%' OR object_code LIKE 'SYN-CONS-Z%%'
                  OR artifact_fingerprint IS NOT NULL AND action LIKE '%%batch%%'""",
        )
        self.assertEqual(forbidden, [(0,)])  # N23-06


if __name__ == "__main__":
    unittest.main()
