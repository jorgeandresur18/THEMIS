from __future__ import annotations

import hashlib
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path

from themis.research.lifecycle.journal import GENESIS, JournalEntry
from themis.research.lifecycle.restore import BackupManifest, InvalidBackup, verify_restore_inputs

ENVIRONMENT = "SYN-her04-test"
RESPONSE_DIGEST = hashlib.sha256(b"SYN-R0-response").hexdigest()


class RestoreInputsTest(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory(dir=Path(__file__).parent)
        self.addCleanup(temporary.cleanup)
        self.dump = Path(temporary.name, "SYN-dump")
        self.journal = Path(temporary.name, "SYN-journal")
        contents = b"SYN logical dump fixture"
        self.dump.write_bytes(contents)
        self.intent = JournalEntry(1, GENESIS, ENVIRONMENT, "withdrawal", RESPONSE_DIGEST, "intent")
        self.applied = replace(self.intent, sequence=2, previous=self.intent.digest, state="applied")
        self.journal.write_bytes(self.intent.encode() + b"\n" + self.applied.encode() + b"\n")
        self.manifest = BackupManifest(
            ENVIRONMENT, hashlib.sha256(contents).hexdigest(), 1, self.intent.digest
        )

    def verify(self, manifest: BackupManifest) -> tuple[JournalEntry, ...]:
        return verify_restore_inputs(self.dump, self.journal, manifest, environment=ENVIRONMENT)

    def test_returns_entire_journal_including_entries_after_backup(self) -> None:
        self.assertEqual((self.intent, self.applied), self.verify(self.manifest))

    def test_present_empty_journal_and_genesis_are_valid(self) -> None:
        self.journal.write_bytes(b"")
        manifest = replace(self.manifest, journal_sequence=0, journal_digest=GENESIS)
        self.assertEqual((), self.verify(manifest))

    def test_missing_journal_fails_even_with_genesis(self) -> None:
        self.journal.unlink()
        manifest = replace(self.manifest, journal_sequence=0, journal_digest=GENESIS)
        with self.assertRaises(InvalidBackup):
            self.verify(manifest)

    def test_tampered_dump_fails(self) -> None:
        self.dump.write_bytes(b"SYN changed fixture")
        with self.assertRaises(InvalidBackup):
            self.verify(self.manifest)

    def test_invalid_manifest_fails(self) -> None:
        for manifest in (
            replace(self.manifest, environment="SYN-different"),
            replace(self.manifest, journal_sequence=3),
            replace(self.manifest, journal_digest=GENESIS),
        ):
            with self.subTest(manifest=manifest), self.assertRaises(InvalidBackup):
                self.verify(manifest)

    def test_invalid_entries_fail(self) -> None:
        for entry in (
            replace(self.applied, previous=GENESIS),
            replace(self.applied, environment="SYN-different"),
            replace(self.applied, state="intent"),
        ):
            with self.subTest(entry=entry), self.assertRaises(InvalidBackup):
                self.journal.write_bytes(self.intent.encode() + b"\n" + entry.encode() + b"\n")
                self.verify(self.manifest)

    def test_torn_final_entry_fails(self) -> None:
        self.journal.write_bytes(self.intent.encode() + b"\n" + self.applied.encode())
        with self.assertRaises(InvalidBackup):
            self.verify(self.manifest)
