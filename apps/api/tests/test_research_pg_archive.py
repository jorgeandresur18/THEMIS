from __future__ import annotations

import json
import subprocess
import unittest
from unittest.mock import patch

from themis.research.domain.schema import SCHEMA_REVISION
from themis.research.lifecycle.journal import GENESIS, JournalEntry
from themis.research.lifecycle.pg_archive import (
    DEFAULT_EVIDENCE,
    EvidenceVolumes,
    PostgresRestoreTarget,
    VolumeEvidence,
    initialize_evidence,
    read_backup_manifest,
    write_logical_backup,
)
from themis.research.lifecycle.restore import InvalidBackup

_COMPOSE = ("docker", "compose")


class ArchiveClientTest(unittest.TestCase):
    @patch("themis.research.lifecycle.pg_archive.subprocess.run")
    def test_target_refuses_unknown_presence_result(self, run: unittest.mock.Mock) -> None:
        run.return_value.stdout = b""
        with self.assertRaises(InvalidBackup):
            PostgresRestoreTarget(_COMPOSE).contains_response("a" * 64)
        command = run.call_args.args[0]
        self.assertIn("research-restore-db", command)
        self.assertIn("--dbname=themis_research_restore", command)

    @patch("themis.research.lifecycle.pg_archive.subprocess.run")
    def test_malformed_digest_does_not_reach_postgres(self, run: unittest.mock.Mock) -> None:
        with self.assertRaises(InvalidBackup):
            PostgresRestoreTarget(_COMPOSE).replay_withdrawal("not-a-digest")
        run.assert_not_called()

    @patch("themis.research.lifecycle.pg_archive.subprocess.run")
    def test_failed_replay_does_not_expose_client_diagnostics(
        self, run: unittest.mock.Mock
    ) -> None:
        run.side_effect = subprocess.CalledProcessError(1, ["psql"], stderr=b"SYN-marker")
        with self.assertRaisesRegex(InvalidBackup, "^Falló una operación del cliente"):
            PostgresRestoreTarget(_COMPOSE).replay_withdrawal("b" * 64)

    @staticmethod
    def _outputs(*values: bytes) -> list[unittest.mock.Mock]:
        return [unittest.mock.Mock(stdout=value) for value in values]

    @patch("themis.research.lifecycle.pg_archive.subprocess.run")
    def test_restore_skips_only_default_acl_entries(self, run: unittest.mock.Mock) -> None:
        from io import BytesIO

        revision = SCHEMA_REVISION.encode() + b"\n"
        run.side_effect = self._outputs(b"t\n", b"", b"t\n", revision, b"t\n")
        PostgresRestoreTarget(_COMPOSE).restore_dump(BytesIO(b"SYN"))
        restore = run.call_args_list[1].args[0]
        self.assertIn("research-restore-db", restore)
        # In-memory dumps cannot be passed as stdin (no file descriptor); bytes are sent.
        self.assertEqual(run.call_args_list[1].kwargs["input"], b"SYN")
        self.assertNotIn("stdin", run.call_args_list[1].kwargs)
        script = restore[restore.index("-ec") + 1]
        self.assertIn('--use-list="$work/list"', script)
        self.assertIn("--single-transaction", script)
        self.assertIn("--role=research_owner", script)
        self.assertIn(" DEFAULT ACL ", script)
        self.assertNotIn("--no-acl", script)
        self.assertNotIn("--no-privileges", script)
        self.assertIn("pg_default_acl", run.call_args_list[4].args[0][-1])

    @patch("themis.research.lifecycle.pg_archive.subprocess.run")
    def test_restore_refuses_target_without_provisioned_default_acl(
        self, run: unittest.mock.Mock
    ) -> None:
        from io import BytesIO

        revision = SCHEMA_REVISION.encode() + b"\n"
        run.side_effect = self._outputs(b"t\n", b"", b"t\n", revision, b"f\n")
        with self.assertRaises(InvalidBackup):
            PostgresRestoreTarget(_COMPOSE).restore_dump(BytesIO(b"SYN"))

    @patch("themis.research.lifecycle.pg_archive.subprocess.run")
    def test_missing_evidence_fails_closed(self, run: unittest.mock.Mock) -> None:
        run.side_effect = subprocess.CalledProcessError(1, ["docker"])
        evidence = VolumeEvidence(_COMPOSE, "SYN-BACKUP-" + "0" * 32)
        for read in (evidence.read_journal, evidence.read_dump):
            with self.assertRaises(OSError):
                read()
        with self.assertRaises(InvalidBackup):
            write_logical_backup(_COMPOSE, environment="SYN-ENV")
        with self.assertRaises(InvalidBackup):
            read_backup_manifest(_COMPOSE, "SYN-BACKUP-" + "0" * 32)

    @patch("themis.research.lifecycle.pg_archive.subprocess.run")
    def test_each_evidence_lives_only_in_its_volume_helper(self, run: unittest.mock.Mock) -> None:
        evidence = VolumeEvidence(_COMPOSE, "SYN-BACKUP-" + "a" * 32)
        run.return_value.stdout = b"PGDMP"
        evidence.read_dump()
        evidence.read_journal()
        services = [call.args[0][call.args[0].index("-T") + 1] for call in run.call_args_list]
        self.assertEqual(services, ["research-backup-store", "research-lifecycle"])
        self.assertIn("archive", run.call_args_list[0].args[0])

    @patch("themis.research.lifecycle.pg_archive.subprocess.run")
    def test_invalid_names_and_manifests_are_refused(self, run: unittest.mock.Mock) -> None:
        for name in ("../x", "SYN-BACKUP-xyz", "SYN-BACKUP-" + "A" * 32):
            with self.assertRaises(InvalidBackup):
                read_backup_manifest(_COMPOSE, name)
        run.assert_not_called()
        good = {
            "environment": "SYN-ENV",
            "dump_digest": "a" * 64,
            "journal_sequence": 0,
            "journal_digest": "0" * 64,
            "schema_revision": SCHEMA_REVISION,
        }
        r0001 = {k: v for k, v in good.items() if k != "schema_revision"}
        for manifest in (
            {**good, "extra": 1},
            {**good, "journal_sequence": "0"},
            {**good, "dump_digest": "x"},
            {**good, "schema_revision": "r0001_scientific_storage"},
            r0001,  # N23-08: a stage E1 manifest is refused before any restore
            [good],
        ):
            run.return_value.stdout = json.dumps(manifest).encode()
            with self.assertRaises(InvalidBackup):
                read_backup_manifest(_COMPOSE, "SYN-BACKUP-" + "a" * 32)
        run.return_value.stdout = json.dumps(good).encode()
        self.assertEqual(
            read_backup_manifest(_COMPOSE, "SYN-BACKUP-" + "a" * 32).journal_digest, "0" * 64
        )

    @patch("themis.research.lifecycle.pg_archive.subprocess.run")
    def test_journal_change_during_backup_removes_the_dump(self, run: unittest.mock.Mock) -> None:
        entry = JournalEntry(1, GENESIS, "SYN-ENV", "withdrawal", "b" * 64, "intent")
        outputs = iter([b"", b"", b"PGDMP", entry.encode() + b"\n", b""])
        run.side_effect = lambda *a, **k: unittest.mock.Mock(stdout=next(outputs))
        with self.assertRaises(InvalidBackup):
            write_logical_backup(_COMPOSE, environment="SYN-ENV")
        last = run.call_args_list[-1].args[0]
        self.assertIn("research-backup-store", last)
        self.assertTrue(any("rm -f" in part for part in last))
        self.assertFalse(
            any("manifest" in part for call in run.call_args_list for part in call.args[0])
        )

    @patch("themis.research.lifecycle.pg_archive.subprocess.run")
    def test_existing_evidence_is_never_reinitialized(self, run: unittest.mock.Mock) -> None:
        run.return_value.returncode = 0
        with self.assertRaises(InvalidBackup):
            initialize_evidence(_COMPOSE)
        self.assertEqual(run.call_count, 1)

    def test_evidence_names_are_validated(self) -> None:
        for lifecycle, backup in (
            ("themis-research-x", "themis-research-x"),
            ("../escape", "themis-research-b"),
            ("themis-research-a", "THEMIS-RESEARCH-B"),
            ("themis-dev_db-data", "themis-research-b"),
        ):
            with self.assertRaises(InvalidBackup):
                EvidenceVolumes(lifecycle, backup)
        self.assertEqual(
            (DEFAULT_EVIDENCE.lifecycle, DEFAULT_EVIDENCE.backup),
            ("themis-research-lifecycle-data", "themis-research-backup"),
        )

    @patch("themis.research.lifecycle.pg_archive.subprocess.run")
    def test_helpers_receive_the_selected_evidence_names(self, run: unittest.mock.Mock) -> None:
        volumes = EvidenceVolumes("themis-research-h05-journal", "themis-research-h05-backup")
        run.return_value.stdout = b"PGDMP"
        VolumeEvidence(_COMPOSE, "SYN-BACKUP-" + "a" * 32, volumes).read_dump()
        env = run.call_args.kwargs["env"]
        self.assertEqual(env["RESEARCH_LIFECYCLE_VOLUME"], "themis-research-h05-journal")
        self.assertEqual(env["RESEARCH_BACKUP_VOLUME"], "themis-research-h05-backup")
        VolumeEvidence(_COMPOSE, "SYN-BACKUP-" + "a" * 32).read_journal()
        self.assertEqual(
            run.call_args.kwargs["env"]["RESEARCH_LIFECYCLE_VOLUME"],
            "themis-research-lifecycle-data",
        )

    @patch("themis.research.lifecycle.pg_archive.subprocess.run")
    def test_initialization_uses_own_names_and_run_label(self, run: unittest.mock.Mock) -> None:
        volumes = EvidenceVolumes("themis-research-h05-journal", "themis-research-h05-backup")
        run.side_effect = [
            unittest.mock.Mock(returncode=1),
            unittest.mock.Mock(returncode=1),
            unittest.mock.Mock(returncode=0),
            unittest.mock.Mock(returncode=0),
            unittest.mock.Mock(stdout=b""),
        ]
        initialize_evidence(_COMPOSE, volumes=volumes, run_label="run-abc123")
        inspected = [call.args[0][-1] for call in run.call_args_list[:2]]
        self.assertEqual(inspected, ["themis-research-h05-journal", "themis-research-h05-backup"])
        created = run.call_args_list[2].args[0]
        self.assertIn("themis.evidence.run=run-abc123", created)
        self.assertEqual(created[-1], "themis-research-h05-journal")
        with self.assertRaises(InvalidBackup):
            initialize_evidence(_COMPOSE, volumes=volumes, run_label="Bad Label")

    @patch("themis.research.lifecycle.pg_archive.subprocess.run")
    def test_open_target_is_refused_before_consuming_dump(self, run: unittest.mock.Mock) -> None:
        from io import BytesIO

        run.return_value.stdout = b"f\n"
        with self.assertRaises(InvalidBackup):
            PostgresRestoreTarget(_COMPOSE).restore_dump(BytesIO(b"SYN"))
        run.assert_called_once()
