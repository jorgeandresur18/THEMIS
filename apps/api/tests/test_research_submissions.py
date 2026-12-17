from __future__ import annotations

import hashlib
import unittest
from collections.abc import Mapping

from themis.research.domain.instrument import CONSENT_VERSION, INSTRUMENT_VERSION, ITEM_BY_VAR
from themis.research.storage.submissions import Submission, SubmissionResult, submit


class RecordingStorage:
    def __init__(self) -> None:
        self.calls: list[tuple[str, Submission, Mapping[str, object] | None]] = []

    def admit(
        self, submission: Submission, answers: Mapping[str, object] | None
    ) -> SubmissionResult:
        self.calls.append(("admit", submission, answers))
        return "admitted" if answers is not None else "invalid"

    def reject_invalid(self, submission: Submission) -> SubmissionResult:
        self.calls.append(("reject_invalid", submission, None))
        return "invalid"


class SubmitTest(unittest.TestCase):
    def setUp(self) -> None:
        self.storage = RecordingStorage()
        self.answers = dict.fromkeys(ITEM_BY_VAR, "AB")
        self.answers.update(V16="SE", V06b="SE", V06c="SE")

    def send(
        self,
        answers: object,
        *,
        version: object = INSTRUMENT_VERSION,
        consent: object = CONSENT_VERSION,
        affirmed: object = True,
        key: object = "SYN-K02-test",
    ) -> SubmissionResult:
        return submit(
            self.storage, campaign="SYN-CAMP-test", k02=key, consent_affirmed=affirmed,
            consent_version=consent, instrument_version=version, answers=answers,
        )

    def test_forwards_coded_answers_and_digest_only(self) -> None:
        self.assertEqual(self.send(self.answers), "admitted")
        route, submission, answers = self.storage.calls[0]
        self.assertEqual(route, "admit")
        self.assertEqual(answers, self.answers)
        self.assertEqual(submission.digest, hashlib.sha256(b"SYN-K02-test").digest())

    def test_structural_rejection_does_not_forward_unknown_key(self) -> None:
        self.send({**self.answers, "SYN-unexpected": "SYN-marker"})
        self.assertEqual(self.storage.calls[0][::2], ("admit", None))

    def test_value_rejection_forwards_same_envelope_without_answers(self) -> None:
        self.send(self.answers, affirmed=False)
        self.send({**self.answers, "V08": "SYN-marker"}, affirmed=False)
        first, second = self.storage.calls
        self.assertEqual(second, ("reject_invalid", first[1], None))
        self.assertFalse(second[1].consent_affirmed)

    def test_malformed_versions_are_reduced_without_preempting_database_precedence(self) -> None:
        self.send(self.answers, version="x" * 10_000, consent="\0", affirmed="true")
        route, envelope, answers = self.storage.calls[0]
        self.assertEqual(route, "admit")
        self.assertIsNone(answers)
        self.assertIsNone(envelope.instrument_version)
        self.assertIsNone(envelope.consent_version)
        self.assertFalse(envelope.consent_affirmed)
        self.assertIsNotNone(envelope.digest)

    def test_recognizable_version_code_reaches_database_for_attribution(self) -> None:
        self.send(self.answers, version="SYN-INSTR-S0-v0.1")
        self.assertEqual(self.storage.calls[0][1].instrument_version, "SYN-INSTR-S0-v0.1")
        self.assertIsNone(self.storage.calls[0][2])
