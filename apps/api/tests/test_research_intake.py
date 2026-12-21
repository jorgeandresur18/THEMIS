"""HER-05 intake without a database: L0, N1/N2, N3, the mandatory sequence and the report."""

from __future__ import annotations

import csv
import hashlib
import io
import json
import unittest
from collections.abc import Iterator, Mapping, Sequence
from contextlib import contextmanager
from dataclasses import replace
from typing import Any

from test_research_versions import full_inventory, resolver

from themis.research.domain.instrument import CONSENT_VERSION, INSTRUMENT_VERSION, VARIABLES
from themis.research.intake.manifest import (
    MAX_FILE_BYTES,
    BatchManifest,
    ManifestRejected,
    build_manifest,
    read_manifest,
    verify_file,
)
from themis.research.intake.parser import (
    RowError,
    StructureRejected,
    expected_columns,
    k02_digest,
    parse_structure,
)
from themis.research.intake.report import ImportReport, render
from themis.research.intake.service import Decision, import_batch
from themis.research.intake.validation import validate_content

CAMPAIGN = "SYN-CAMP-intake"
COLUMNS = list(expected_columns(VARIABLES))
ADMITTED = Decision("admitted", 1, 0)


def answer_row(key: str, **values: str) -> dict[str, str]:
    row = dict.fromkeys(VARIABLES, "AB")
    row.update(V16="SE", V06b="SE", V06c="SE")
    row.update(K02=key, M01a=INSTRUMENT_VERSION, M01b=CONSENT_VERSION, consent_affirmed="yes")
    row.update(values)
    return row


def csv_bytes(rows: Sequence[Mapping[str, str]], columns: Sequence[str] = COLUMNS) -> bytes:
    buffer = io.StringIO(newline="")
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(columns)
    for row in rows:
        writer.writerow([row.get(c, "") for c in columns])
    return buffer.getvalue().encode("utf-8")


def lot(
    rows: Sequence[Mapping[str, str]],
    *,
    columns: Sequence[str] = COLUMNS,
    batch: str = "SYN-BATCH-01",
    version: str = INSTRUMENT_VERSION,
) -> tuple[bytes, bytes]:
    data = csv_bytes(rows, columns)
    manifest = build_manifest(
        data, campaign=CAMPAIGN, batch_code=batch, instrument_version=version, columns=list(columns)
    )
    return manifest, data


def versions() -> Any:
    pinned, artifacts = full_inventory()
    rows = {a.code: a for a in artifacts if a.kind == "instrument" and not a.retired}
    return resolver(rows, pinned)


def anchored() -> Any:
    version = versions().resolve(INSTRUMENT_VERSION)
    assert version is not None
    return version


class ManifestTest(unittest.TestCase):
    def test_valid_manifest_and_file(self) -> None:
        raw, data = lot([answer_row("SYN-K02-1")])
        manifest = read_manifest(raw, campaign=CAMPAIGN)
        verify_file(manifest, data)
        self.assertEqual((manifest.rows, manifest.columns), (1, tuple(COLUMNS)))
        self.assertEqual(manifest.file_digest, hashlib.sha256(data).digest())

    def test_l0_refusals(self) -> None:
        raw, data = lot([answer_row("SYN-K02-1")])
        good = json.loads(raw)
        variants: list[bytes] = [
            raw.replace(b'"rows":1', b'"rows":1,"rows":1'),
            json.dumps({**good, "created": "2026-12-18"}).encode(),
            b"\xef\xbb\xbf" + raw,
            json.dumps({**good, "rows": True}).encode(),
            json.dumps({**good, "rows": 0}).encode(),
            json.dumps({**good, "rows": 1001}).encode(),
            json.dumps({**good, "file_sha256": good["file_sha256"].upper()}).encode(),
            json.dumps({**good, "campaign": "SYN-CAMP-other"}).encode(),
            json.dumps({**good, "batch_code": "BATCH-01"}).encode(),
            json.dumps({**good, "dataset_kind": "real"}).encode(),
            json.dumps({**good, "columns": ["K02", "K02"]}).encode(),
            json.dumps({**good, "columns": []}).encode(),
            json.dumps({**good, "file_bytes": MAX_FILE_BYTES + 1}).encode(),
            raw.replace(b'"rows":1', b'"rows":NaN'),
            json.dumps({**good, "padding": "x" * 17000}).encode(),
            b"[]",
            b"\xff",
        ]
        for variant in variants:
            with self.subTest(variant=variant[:40]), self.assertRaises(ManifestRejected):
                read_manifest(variant, campaign=CAMPAIGN)
        manifest = read_manifest(raw, campaign=CAMPAIGN)
        for altered in (data + b"\n", data[:-1] + b"X"):
            with self.assertRaises(ManifestRejected):
                verify_file(manifest, altered)

    def test_columns_are_only_shape_checked_at_l0(self) -> None:
        # R-01: a manifest whose columns differ from the header passes L0 and fails at L7.
        raw, data = lot([answer_row("SYN-K02-1")])
        good = json.loads(raw)
        other = json.dumps({**good, "columns": ["K02", "other"]}).encode()
        manifest = read_manifest(other, campaign=CAMPAIGN)
        with self.assertRaises(StructureRejected) as raised:
            parse_structure(data, manifest, VARIABLES)
        self.assertEqual(raised.exception.error.rule, "E-02")


class StructureTest(unittest.TestCase):
    def parse(self, raw: bytes, data: bytes) -> Any:
        return parse_structure(data, read_manifest(raw, campaign=CAMPAIGN), VARIABLES)

    def test_identifying_k01_and_temporal_columns_are_refused_by_ordinal(self) -> None:
        for extra in ("ruc", "K01", "M02", "fecha"):
            columns = [*COLUMNS, extra]
            raw, data = lot(
                [answer_row("SYN-K02-1", **{extra: "SYN-marker-value"})], columns=columns
            )
            with self.subTest(extra), self.assertRaises(StructureRejected) as raised:
                self.parse(raw, data)
            self.assertEqual(raised.exception.error, RowError("E-02", column=len(COLUMNS) + 1))

    def test_shape_errors(self) -> None:
        raw, data = lot([answer_row("SYN-K02-1"), answer_row("SYN-K02-2")])
        manifest = read_manifest(raw, campaign=CAMPAIGN)
        short = data.rstrip(b"\n").rsplit(b",", 1)[0] + b"\n"
        for body in (b"\xef\xbb\xbf" + data, data.replace(b"AB", b"\xff", 1), short):
            fixed = BatchManifest(
                CAMPAIGN,
                manifest.batch_code,
                INSTRUMENT_VERSION,
                hashlib.sha256(body).hexdigest(),
                len(body),
                2,
                tuple(COLUMNS),
            )
            with self.assertRaises(StructureRejected) as raised:
                parse_structure(body, fixed, VARIABLES)
            self.assertEqual(raised.exception.error.rule, "E-03")
        with self.assertRaises(StructureRejected) as raised:
            parse_structure(data, replace(manifest, rows=1), VARIABLES)
        self.assertEqual(raised.exception.error.rule, "E-03")

    def test_repeated_reordered_and_non_rfc4180_inputs(self) -> None:
        # T-06: a repeated or swapped column is E-02 at its first differing ordinal.
        repeated = [*COLUMNS[:-1], COLUMNS[1]]
        swapped = [COLUMNS[1], COLUMNS[0], *COLUMNS[2:]]
        with self.assertRaises(ManifestRejected):  # repeated in the manifest: L0
            read_manifest(lot([answer_row("SYN-K02-1")], columns=repeated)[0], campaign=CAMPAIGN)
        for columns, ordinal in ((repeated, len(COLUMNS)), (swapped, 1)):
            # Repeated or swapped in the file header only, with a well-formed manifest: E-02.
            data = csv_bytes([answer_row("SYN-K02-1")], columns)
            raw = build_manifest(
                data,
                campaign=CAMPAIGN,
                batch_code="SYN-BATCH-01",
                instrument_version=INSTRUMENT_VERSION,
                columns=COLUMNS,
            )
            with self.assertRaises(StructureRejected) as raised:
                self.parse(raw, data)
            self.assertEqual(raised.exception.error, RowError("E-02", column=ordinal))
        raw, data = lot([answer_row("SYN-K02-1")])
        bad = data.replace(b"SYN-K02-1", b'"SYN-K02-1"x', 1)  # text after a closing quote
        manifest = replace(
            read_manifest(raw, campaign=CAMPAIGN),
            file_sha256=hashlib.sha256(bad).hexdigest(),
            file_bytes=len(bad),
        )
        with self.assertRaises(StructureRejected) as raised:
            parse_structure(bad, manifest, VARIABLES)
        self.assertEqual(raised.exception.error.rule, "E-03")

    def test_k02_digest_is_the_individual_channel_function(self) -> None:
        # T-04: SHA-256 of the ASCII bytes, as storage/submissions.py, for both channels.
        from test_research_submissions import RecordingStorage

        from themis.research.storage.submissions import submit

        storage = RecordingStorage()
        submit(
            storage,
            versions=versions(),
            campaign=CAMPAIGN,
            k02="SYN-K02-shared",
            consent_affirmed=True,
            consent_version=CONSENT_VERSION,
            instrument_version=INSTRUMENT_VERSION,
            answers={},
        )
        self.assertEqual(storage.calls[0][1].digest, k02_digest("SYN-K02-shared"))
        raw, data = lot([answer_row("SYN-K02-shared")])
        parsed = self.parse(raw, data)
        self.assertEqual(parsed.k02_digests(), (k02_digest("SYN-K02-shared"),))

    def test_non_ascii_key_is_e08_at_n2(self) -> None:
        raw, data = lot([answer_row("SYN-K02-1"), answer_row("SYN-K02-ñ")])
        with self.assertRaises(StructureRejected) as raised:
            self.parse(raw, data).k02_digests()
        self.assertEqual(raised.exception.error, RowError("E-08", 2, 1))

    def test_n2_reads_only_the_key_column(self) -> None:
        raw, data = lot([answer_row("SYN-K02-1"), answer_row("SYN-K02-1")])
        parsed = self.parse(raw, data)
        self.assertEqual(parsed.k02_values(), ("SYN-K02-1", "SYN-K02-1"))
        self.assertEqual(parsed.k02_digests()[0], hashlib.sha256(b"SYN-K02-1").digest())


class ContentTest(unittest.TestCase):
    def verdict(self, rows: Sequence[Mapping[str, str]]) -> Any:
        raw, data = lot(rows)
        manifest = read_manifest(raw, campaign=CAMPAIGN)
        return validate_content(parse_structure(data, manifest, VARIABLES), manifest, anchored())

    def test_valid_rows_produce_the_database_payload(self) -> None:
        verdict = self.verdict([answer_row("SYN-K02-1"), answer_row("SYN-K02-1")])
        self.assertTrue(verdict.ok)
        self.assertEqual(len(verdict.rows), 2)  # identical repeats are deduplicated in SQL
        row = verdict.rows[0]
        self.assertEqual(
            set(row),
            {
                "k02_digest",
                "consent_affirmed",
                "consent_version",
                "instrument_version",
                "answers",
                "withdrawal_digest",
            },
        )
        self.assertEqual(row["k02_digest"], hashlib.sha256(b"SYN-K02-1").hexdigest())
        self.assertIs(row["consent_affirmed"], True)
        self.assertEqual(set(row["answers"]), set(VARIABLES))
        # MNE-11: one withdrawal code per K02, shared by its copies; only its digest is sent.
        (first, code), (second, again) = verdict.codes
        self.assertEqual((first, second, code), (1, 2, again))
        self.assertEqual(row["withdrawal_digest"], hashlib.sha256(code.encode()).hexdigest())
        self.assertEqual(verdict.rows[1]["withdrawal_digest"], row["withdrawal_digest"])
        other = self.verdict([answer_row("SYN-K02-1"), answer_row("SYN-K02-2")])
        self.assertNotEqual(other.codes[0][1], other.codes[1][1])

    def test_v13_sets_are_sent_as_lists(self) -> None:
        verdict = self.verdict([answer_row("SYN-K02-1", V13="ss_contribution+other_explained")])
        self.assertTrue(verdict.ok)
        answers = verdict.rows[0]["answers"]
        self.assertEqual(answers["V13"], ["ss_contribution", "other_explained"])

    def test_row_errors(self) -> None:
        cases = {
            "E-05": answer_row("SYN-K02-1", M01a="SYN-INSTR-S0-v0.1"),
            "E-06": answer_row("SYN-K02-1", consent_affirmed=""),
            "E-07 RL-04 (a)": answer_row("SYN-K02-1", V03="act_g99"),
            "E-08": answer_row("K02-not-synthetic"),
        }
        for rule, row in cases.items():
            with self.subTest(rule):
                verdict = self.verdict([answer_row("SYN-K02-0"), row])
                self.assertFalse(verdict.ok)
                self.assertEqual(verdict.rows, ())
                self.assertEqual((verdict.errors[0].rule, verdict.errors[0].position), (rule, 2))

    def test_consent_affirmation_is_never_normalized(self) -> None:
        for value in ("YES", "true", "1", " yes", "yes "):
            with self.subTest(value=value):
                self.assertFalse(self.verdict([answer_row("SYN-K02-1", consent_affirmed=value)]).ok)

    def test_repeated_key_with_different_content_is_a_conflict(self) -> None:
        verdict = self.verdict([answer_row("SYN-K02-1"), answer_row("SYN-K02-1", V03="act_g01")])
        self.assertEqual([e.rule for e in verdict.errors], ["E-08"])


class RecordingTransaction:
    def __init__(self, status: str, capacity: str, decision: Decision) -> None:
        self.status_result, self.capacity_result, self.decision = status, capacity, decision
        self.calls: list[tuple[str, Any]] = []

    def status(self, manifest: BatchManifest) -> str:
        self.calls.append(("status", manifest.batch_code))
        return self.status_result

    def capacity(self, manifest: BatchManifest, k02_digests: Sequence[bytes]) -> str:
        self.calls.append(("capacity", len(k02_digests)))
        return self.capacity_result

    def decide(
        self,
        manifest: BatchManifest,
        rows: Sequence[Mapping[str, object]] | None,
        *,
        structure_ok: bool | None,
        content_ok: bool | None,
    ) -> Decision:
        self.calls.append(("decide", (rows, structure_ok, content_ok)))
        return self.decision


class RecordingStorage:
    def __init__(self, tx: RecordingTransaction) -> None:
        self.tx = tx
        self.opened: list[bool] = []

    @contextmanager
    def transaction(self, *, dry_run: bool) -> Iterator[RecordingTransaction]:
        self.opened.append(dry_run)
        yield self.tx


class SequenceTest(unittest.TestCase):
    def run_import(
        self,
        status: str = "proceed",
        capacity: str = "fits",
        decision: Decision = ADMITTED,
        *,
        rows: Sequence[Mapping[str, str]] | None = None,
        dry_run: bool = False,
        manifest: bytes | None = None,
    ) -> tuple[ImportReport, RecordingTransaction, RecordingStorage, list[str]]:
        raw, data = lot(rows if rows is not None else [answer_row("SYN-K02-1")])
        tx = RecordingTransaction(status, capacity, decision)
        storage = RecordingStorage(tx)
        spies: list[str] = []

        def parse(*args: Any) -> Any:
            spies.append("N1")
            return parse_structure(*args)

        def validate(*args: Any) -> Any:
            spies.append("N3")
            return validate_content(*args)

        report = import_batch(
            storage,
            versions(),
            campaign=CAMPAIGN,
            manifest_bytes=manifest if manifest is not None else raw,
            data=data,
            dry_run=dry_run,
            parse=parse,
            validate=validate,
        )
        return report, tx, storage, spies

    def test_manifest_refusal_never_opens_a_transaction(self) -> None:
        report, _, storage, _ = self.run_import(manifest=b"{}")
        self.assertEqual((report.result, storage.opened), ("manifest_rejected", []))

    def test_rejecting_status_never_splits_the_csv(self) -> None:
        for status in ("closed_limit", "deadline", "not_open", "paused", "limit", "invalid"):
            with self.subTest(status):
                report, tx, _, spies = self.run_import(status, decision=Decision(status))
                self.assertEqual(spies, [])  # AC23-11, DC4-06
                self.assertEqual(tx.calls[-1], ("decide", (None, None, None)))
                self.assertEqual(report.result, status)

    def test_already_admitted_is_not_decided(self) -> None:
        report, tx, _, spies = self.run_import("already_admitted")
        self.assertEqual(
            (report.result, [c[0] for c in tx.calls], spies), ("already_admitted", ["status"], [])
        )

    def test_structure_failure_is_decided_without_rows(self) -> None:
        # A structural failure: a manifest whose columns differ from the header.
        raw, data = lot([answer_row("SYN-K02-1")])
        other = json.dumps({**json.loads(raw), "columns": ["K02"]}).encode()
        tx = RecordingTransaction("proceed", "fits", Decision("invalid"))
        report = import_batch(
            RecordingStorage(tx), versions(), campaign=CAMPAIGN, manifest_bytes=other, data=data
        )
        self.assertEqual(tx.calls[-1], ("decide", (None, False, None)))
        self.assertEqual(report.errors[0].rule, "E-02")

    def test_capacity_never_interprets_values(self) -> None:
        rows = [answer_row("SYN-K02-1", V03="act_g99")]
        report, tx, _, spies = self.run_import(
            capacity="capacity", decision=Decision("capacity"), rows=rows
        )
        self.assertEqual(spies, ["N1"])  # AC23-11, DC4-09
        sent, structure_ok, content_ok = tx.calls[-1][1]
        self.assertEqual((structure_ok, content_ok), (True, None))
        self.assertEqual(sent, [{"k02_digest": hashlib.sha256(b"SYN-K02-1").hexdigest()}])
        self.assertEqual(report.result, "capacity")

    def test_valid_and_invalid_content(self) -> None:
        report, tx, _, spies = self.run_import()
        self.assertEqual(spies, ["N1", "N3"])
        sent, structure_ok, content_ok = tx.calls[-1][1]
        self.assertEqual((structure_ok, content_ok, len(sent)), (True, True, 1))
        self.assertEqual((report.result, report.admitted_rows), ("admitted", 1))
        report, tx, _, _ = self.run_import(
            decision=Decision("invalid"), rows=[answer_row("SYN-K02-1", consent_affirmed="no")]
        )
        sent, structure_ok, content_ok = tx.calls[-1][1]
        self.assertEqual((structure_ok, content_ok), (True, False))
        self.assertEqual(set(sent[0]), {"k02_digest"})  # invalid content never reaches SQL
        self.assertEqual(report.errors[0].rule, "E-06")

    def test_dry_run_never_decides(self) -> None:
        for status, capacity in (
            ("proceed", "fits"),
            ("deadline", "fits"),
            ("proceed", "capacity"),
        ):
            with self.subTest(status=status, capacity=capacity):
                report, tx, storage, _ = self.run_import(status, capacity, dry_run=True)
                self.assertNotIn("decide", [c[0] for c in tx.calls])  # AC23-15
                self.assertEqual(storage.opened, [True])
                self.assertTrue(report.dry_run)

    def test_retry_required_is_reported_and_not_accepted(self) -> None:
        report, _, _, _ = self.run_import(decision=Decision("retry_required"))
        self.assertEqual(report.result, "retry_required")
        self.assertFalse(report.accepted)

    def test_non_ascii_key_is_decided_as_structure(self) -> None:
        report, tx, _, spies = self.run_import(
            decision=Decision("invalid"), rows=[answer_row("SYN-K02-ñ")]
        )
        self.assertEqual(spies, ["N1"])
        self.assertEqual(tx.calls[-1], ("decide", (None, False, None)))
        self.assertNotIn("capacity", [c[0] for c in tx.calls])
        self.assertEqual(report.errors[0].rule, "E-08")

    def test_unanchored_version_is_a_structural_rejection(self) -> None:
        raw, data = lot([answer_row("SYN-K02-1")], version="SYN-INSTR-unanchored")
        tx = RecordingTransaction("proceed", "fits", Decision("invalid"))
        report = import_batch(
            RecordingStorage(tx), versions(), campaign=CAMPAIGN, manifest_bytes=raw, data=data
        )
        self.assertEqual(tx.calls[-1], ("decide", (None, False, None)))
        self.assertEqual(report.errors[0].rule, "E-01")


class ReportTest(unittest.TestCase):
    def test_report_never_contains_values_or_column_names(self) -> None:
        columns = [*COLUMNS, "ruc"]
        raw, data = lot([answer_row("SYN-K02-secret", ruc="SYN-RUC-0000")], columns=columns)
        manifest = read_manifest(raw, campaign=CAMPAIGN)
        with self.assertRaises(StructureRejected) as raised:
            parse_structure(data, manifest, VARIABLES)
        text = "\n".join(render(ImportReport("invalid", (raised.exception.error,))))
        for forbidden in ("ruc", "SYN-RUC", "SYN-K02-secret", INSTRUMENT_VERSION, CAMPAIGN):
            self.assertNotIn(forbidden, text)
        self.assertIn("regla=E-02", text)


if __name__ == "__main__":
    unittest.main()
