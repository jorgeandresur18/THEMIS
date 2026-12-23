"""MNE-11 without a database: codes, the journal file and the withdrawal procedure."""

from __future__ import annotations

import hashlib
import random
import tempfile
import unittest
from pathlib import Path
from typing import Literal

from themis.research.domain.withdrawal_codes import PREFIX, canonical_code, code_digest, new_code
from themis.research.lifecycle.journal import InvalidJournal, JournalEntry, verify_journal
from themis.research.withdrawal.journal_file import FileJournal
from themis.research.withdrawal.service import ApplyResult, process

ENV = "SYN-ENV-test"


def digest(n: int) -> str:
    return hashlib.sha256(f"SYN-{n}".encode()).hexdigest()


def _format_code(body: str) -> str:
    """A synthetic code for a fixed 32-hex body, written from ADR-0026 D11-02, not the module:
    the check group is the first four hex digits of sha256 of the prefix and the body."""
    full = body + hashlib.sha256(f"{PREFIX}{body}".encode("ascii")).hexdigest()[:4]
    return PREFIX + "-".join(full[i : i + 4] for i in range(0, 36, 4))


class CodesTest(unittest.TestCase):
    def test_codes_are_random_canonical_and_checked(self) -> None:
        codes = {new_code() for _ in range(200)}
        self.assertEqual(len(codes), 200)
        for code in list(codes)[:20]:
            self.assertTrue(code.startswith(PREFIX))
            self.assertEqual(len(code), len(PREFIX) + 9 * 4 + 8)
            self.assertEqual(canonical_code(code), code)
            body = code[len(PREFIX) :]
            self.assertEqual(canonical_code(body.upper()), code)  # prefix may be omitted
            self.assertEqual(canonical_code(" ".join(body.split("-"))), code)
            self.assertEqual(code_digest(code), hashlib.sha256(code.encode()).digest())

    def test_single_typing_errors_are_detected(self) -> None:
        # 024-F.1 E0.4: deterministic instead of one fresh random code. With a 16-bit check
        # group a single-character error in the random body escapes with probability 2**-16,
        # so the former test (all 540 errors of one ``new_code()``) failed in about 0.8 % of
        # runs. The criterion is kept (detection rate above 0.999) on a fixed sample 40 times
        # larger, and two stricter checks are added: every error in the check group itself is
        # detected, and the escapes stay within a bound consistent with 2**-16.
        rng = random.Random(20261223)
        detected = total = escaped = 0
        for _ in range(40):
            body = f"{rng.getrandbits(128):032x}"
            code = _format_code(body)
            self.assertEqual(canonical_code(code), code)
            positions = [i for i, ch in enumerate(code) if i >= len(PREFIX) and ch != "-"]
            check_group = positions[-4:]
            for i in positions:
                for ch in "0123456789abcdef":
                    if ch != code[i]:
                        caught = canonical_code(code[:i] + ch + code[i + 1 :]) is None
                        if i in check_group:
                            self.assertTrue(caught, "error in the check group not detected")
                        total += 1
                        detected += caught
                        escaped += not caught
        self.assertEqual(total, 40 * 36 * 15)
        self.assertGreater(detected / total, 0.999)
        # Expected escapes: 40 * 32 * 15 / 65536, about 0.3; more than 5 would mean a weak check.
        self.assertLessEqual(escaped, 5)

    def test_new_codes_carry_a_valid_check_group(self) -> None:
        for _ in range(200):
            code = new_code()
            self.assertEqual(canonical_code(code), code)
            body = code[len(PREFIX) :].replace("-", "")
            self.assertEqual(_format_code(body[:32]), code)

    def test_rejects_other_shapes(self) -> None:
        for value in (None, 1, "", "SYN-RET-", "SYN-RET-" + "g" * 36, "a" * 129, new_code() + "0"):
            self.assertIsNone(canonical_code(value))


class Journal:
    """In-memory journal with the same verification as the file."""

    def __init__(self) -> None:
        self.lines: list[bytes] = []
        self.fail_append_at: int | None = None

    def entries(self) -> tuple[JournalEntry, ...]:
        return verify_journal(self.lines, environment=ENV)

    def append(self, response_digest: str, state: Literal["intent", "applied"]) -> JournalEntry:
        if self.fail_append_at == len(self.lines) + 1:
            raise InvalidJournal("simulated failure")
        entries = self.entries()
        previous = entries[-1].digest if entries else "0" * 64
        entry = JournalEntry(len(entries) + 1, previous, ENV, "withdrawal", response_digest, state)
        verify_journal([*self.lines, entry.encode() + b"\n"], environment=ENV)
        self.lines.append(entry.encode() + b"\n")
        return entry


class Database:
    def __init__(self, requested: set[str]) -> None:
        self.responses = set(requested) | {digest(99)}
        self.requested = set(requested)
        self.applied: dict[int, str] = {}
        self.cnt10 = 0
        self.journal: Journal | None = None
        self.fail_apply = False

    def pending(self) -> tuple[str, ...]:
        return tuple(sorted(self.requested))

    def apply(self, response_digest: str, sequence: int) -> ApplyResult:
        # The intent must already be in the journal when the database deletes.
        assert self.journal is not None
        intents = {e.response_digest for e in self.journal.entries() if e.state == "intent"}
        assert response_digest in intents
        if sequence in self.applied:
            assert response_digest not in self.responses
            return "already_applied"
        if response_digest not in self.responses:
            return "absent"
        if self.fail_apply:
            raise RuntimeError("simulated database failure")
        self.responses.remove(response_digest)
        self.requested.discard(response_digest)
        self.applied[sequence] = response_digest
        self.cnt10 += 1
        return "applied"


class ProcessTest(unittest.TestCase):
    def setUp(self) -> None:
        self.journal = Journal()
        self.database = Database({digest(1), digest(2)})
        self.database.journal = self.journal

    def test_intent_before_deletion_then_applied(self) -> None:
        report = process(self.database, self.journal)
        self.assertEqual((report.reconciled, report.applied, report.absent), (0, 2, 0))
        states = [(e.response_digest, e.state) for e in self.journal.entries()]
        first, second = sorted((digest(1), digest(2)))
        self.assertEqual(
            states,
            [(first, "intent"), (first, "applied"), (second, "intent"), (second, "applied")],
        )
        self.assertEqual(self.database.responses, {digest(99)})
        self.assertEqual(self.database.cnt10, 2)
        again = process(self.database, self.journal)  # idempotent: nothing left
        self.assertEqual((again.reconciled, again.applied), (0, 0))

    def test_failure_after_intent_is_reconciled_next_run(self) -> None:
        self.database.fail_apply = True
        with self.assertRaises(RuntimeError):
            process(self.database, self.journal)
        self.assertEqual(len(self.journal.entries()), 1)  # one pending intent
        self.database.fail_apply = False
        report = process(self.database, self.journal)
        self.assertEqual((report.reconciled, report.applied), (1, 2))
        self.assertEqual(self.database.responses, {digest(99)})

    def test_failure_before_marking_applied_is_reconciled_idempotently(self) -> None:
        self.journal.fail_append_at = 2  # the database deleted; the journal was not marked
        with self.assertRaises(InvalidJournal):
            process(self.database, self.journal)
        self.assertEqual(self.database.cnt10, 1)
        self.journal.fail_append_at = None
        report = process(self.database, self.journal)
        self.assertEqual((report.reconciled, report.applied), (1, 1))
        self.assertEqual(self.database.cnt10, 2)  # never counted twice

    def test_pending_already_in_the_journal_fails_closed(self) -> None:
        process(self.database, self.journal)
        self.database.requested.add(digest(1))  # e.g. an unverified restore
        self.database.responses.add(digest(1))
        with self.assertRaises(InvalidJournal):
            process(self.database, self.journal)
        self.assertIn(digest(1), self.database.responses)  # nothing deleted


class FileJournalTest(unittest.TestCase):
    def test_appends_verify_and_survive_reopening(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "journal.jsonl"
            path.write_bytes(b"")
            journal = FileJournal(path, environment=ENV)
            journal.append(digest(1), "intent")
            journal.append(digest(1), "applied")
            reopened = FileJournal(path, environment=ENV).entries()
            self.assertEqual([e.state for e in reopened], ["intent", "applied"])
            with self.assertRaises(InvalidJournal):
                journal.append(digest(1), "intent")  # a duplicate intent is refused
            with self.assertRaises(InvalidJournal):
                journal.append(digest(2), "applied")  # applied without intent
            with self.assertRaises(InvalidJournal):
                FileJournal(path, environment="SYN-ENV-other").entries()
            self.assertEqual(len(path.read_bytes().splitlines()), 2)

    def test_missing_or_broken_journal_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "journal.jsonl"
            with self.assertRaises(InvalidJournal):
                FileJournal(path, environment=ENV).entries()  # never created here
            path.write_bytes(b'{"sequence": 1}\n')
            with self.assertRaises(InvalidJournal):
                FileJournal(path, environment=ENV).append(digest(1), "intent")


if __name__ == "__main__":
    unittest.main()
