from __future__ import annotations

import hashlib
import unittest
from collections.abc import Mapping
from dataclasses import replace

from test_research_versions import TEST_CODE, full_inventory, resolver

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
        self.pinned, artifacts = full_inventory()
        self.rows = {a.code: a for a in artifacts if a.kind == "instrument" and not a.retired}
        self.versions = resolver(self.rows, self.pinned)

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
            self.storage,
            versions=self.versions,
            campaign="SYN-CAMP-test",
            k02=key,
            consent_affirmed=affirmed,
            consent_version=consent,
            instrument_version=version,
            answers=answers,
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
        # Every attempt carries its own fresh withdrawal code digest (MNE-11).
        envelope = replace(first[1], withdrawal_digest=second[1].withdrawal_digest)
        self.assertEqual(second, ("reject_invalid", envelope, None))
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

    def test_values_are_validated_against_the_resolved_version(self) -> None:
        hybrid = {**self.answers, "V17": "hybrid_site"}
        self.assertEqual(self.send(hybrid, version=TEST_CODE), "admitted")
        self.assertEqual(self.storage.calls[-1][::2], ("admit", hybrid))
        self.assertEqual(self.send(hybrid), "invalid")  # S0 v0.2 does not list hybrid_site
        self.assertEqual(self.storage.calls[-1][0], "reject_invalid")
        self.assertEqual(self.send(self.answers, version=TEST_CODE), "admitted")

    def test_unanchored_or_unapproved_versions_are_never_validated(self) -> None:
        hybrid = {**self.answers, "V17": "hybrid_site"}
        unanchored = {k: v for k, v in self.pinned.items() if k != TEST_CODE}
        for versions in (resolver(self.rows, unanchored), resolver({}, self.pinned)):
            self.versions = versions
            for version in (TEST_CODE, "SYN-INSTR-S0-v0.1", "SYN-INSTR-x-z"):
                self.send(hybrid, version=version)
                self.assertEqual(self.storage.calls[-1][0], "admit")
                self.assertIsNone(self.storage.calls[-1][2])
        self.send(self.answers)  # S0 v0.2 is not approved in this database either
        self.assertEqual(self.storage.calls[-1][::2], ("admit", None))
