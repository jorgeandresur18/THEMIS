from __future__ import annotations

import hashlib
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from typing import BinaryIO

from themis.research.lifecycle.journal import GENESIS, JournalEntry
from themis.research.lifecycle.restore import (
    BackupManifest,
    InvalidBackup,
    restore_isolated,
    verify_restore_inputs,
)

ENVIRONMENT = "SYN-her04-test"
RESPONSE_DIGEST = hashlib.sha256(b"SYN-R0-response").hexdigest()


class IsolatedFixture:
    def __init__(self, *, replay_works: bool = True) -> None:
        self.replay_works = replay_works
        self.present = {RESPONSE_DIGEST}
        self.replayed: list[str] = []
        self.restored: bytes | None = None
        self.verified: tuple[BackupManifest, str] | None = None

    def restore_dump(self, source: BinaryIO) -> None:
        self.restored = source.read()

    def replay_withdrawal(self, response_digest: str) -> None:
        self.replayed.append(response_digest)
        if self.replay_works:
            self.present.discard(response_digest)

    def contains_response(self, response_digest: str) -> bool:
        return response_digest in self.present

    def record_verified(self, manifest: BackupManifest, journal_head: str) -> None:
        self.verified = (manifest, journal_head)


class RestoreInputsTest(unittest.TestCase):
    def setUp(self) -> None:
        # O-D: system temporary directory, so the suite also runs on a read-only tree.
        temporary = tempfile.TemporaryDirectory(prefix="themis-research-")
        self.addCleanup(temporary.cleanup)
        self.dump = Path(temporary.name, "SYN-dump")
        self.journal = Path(temporary.name, "SYN-journal")
        contents = b"SYN logical dump fixture"
        self.dump.write_bytes(contents)
        self.intent = JournalEntry(1, GENESIS, ENVIRONMENT, "withdrawal", RESPONSE_DIGEST, "intent")
        self.applied = replace(
            self.intent, sequence=2, previous=self.intent.digest, state="applied"
        )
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

    def test_other_schema_revision_is_refused_before_touching_the_target(self) -> None:
        # N23-08: a backup of another revision never reaches the isolated target.
        target = IsolatedFixture()
        manifest = replace(self.manifest, schema_revision="r0001_scientific_storage")
        with self.assertRaises(InvalidBackup):
            restore_isolated(target, self.dump, self.journal, manifest, environment=ENVIRONMENT)
        self.assertIsNone(target.restored)

    def test_invalid_manifest_fails(self) -> None:
        for manifest in (
            replace(self.manifest, schema_revision="r0001_scientific_storage"),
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

    def test_restore_replays_intents_before_and_after_backup(self) -> None:
        pending = replace(
            self.intent,
            sequence=3,
            previous=self.applied.digest,
            response_digest=hashlib.sha256(b"SYN-R0-pending").hexdigest(),
        )
        with self.journal.open("ab") as output:
            output.write(pending.encode() + b"\n")
        target = IsolatedFixture()
        target.present.add(pending.response_digest)
        restore_isolated(target, self.dump, self.journal, self.manifest, environment=ENVIRONMENT)
        self.assertEqual(target.restored, self.dump.read_bytes())
        self.assertEqual(target.replayed, [RESPONSE_DIGEST, pending.response_digest])
        self.assertEqual(target.present, set())
        self.assertEqual(target.verified, (self.manifest, pending.digest))

    def test_restore_does_not_record_success_if_replay_leaves_a_response(self) -> None:
        target = IsolatedFixture(replay_works=False)
        with self.assertRaises(InvalidBackup):
            restore_isolated(
                target, self.dump, self.journal, self.manifest, environment=ENVIRONMENT
            )
        self.assertIsNone(target.verified)

    def test_restore_does_not_touch_target_when_inputs_are_invalid(self) -> None:
        target = IsolatedFixture()
        self.journal.unlink()
        with self.assertRaises(InvalidBackup):
            restore_isolated(
                target, self.dump, self.journal, self.manifest, environment=ENVIRONMENT
            )
        self.assertIsNone(target.restored)
        self.assertIsNone(target.verified)

    def test_custody_head_rejects_truncation_after_backup_boundary(self) -> None:
        target = IsolatedFixture()
        self.journal.write_bytes(self.intent.encode() + b"\n")
        with self.assertRaises(InvalidBackup):
            restore_isolated(
                target,
                self.dump,
                self.journal,
                self.manifest,
                environment=ENVIRONMENT,
                expected_journal_head=self.applied.digest,
            )
        self.assertIsNone(target.restored)
