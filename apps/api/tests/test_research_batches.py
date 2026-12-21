"""PostgresBatchTransaction without a database: parameters, result sets and sanitization."""

from __future__ import annotations

import unittest
from typing import Any, cast
from unittest.mock import MagicMock

from sqlalchemy import Connection
from sqlalchemy.exc import OperationalError

from themis.research.intake.manifest import BatchManifest
from themis.research.storage.batches import (
    CAPACITY_RESULTS,
    DECISION_RESULTS,
    STATUS_RESULTS,
    PostgresBatchTransaction,
)
from themis.research.storage.postgres import ResearchStorageError

MANIFEST = BatchManifest(
    "SYN-CAMP-x", "SYN-BATCH-01", "SYN-INSTR-S0-v0.2", "ab" * 32, 10, 1, ("K02",)
)


def transaction(value: object) -> tuple[PostgresBatchTransaction, MagicMock]:
    connection = MagicMock()
    connection.execute.return_value.scalar_one.return_value = value
    return PostgresBatchTransaction(cast(Connection, connection)), connection


class BatchTransactionTest(unittest.TestCase):
    def test_status_sends_only_manifest_data(self) -> None:
        tx, connection = transaction("proceed")
        self.assertEqual(tx.status(MANIFEST), "proceed")
        parameters: dict[str, Any] = connection.execute.call_args.args[1]
        self.assertEqual(set(parameters), {"campaign", "digest", "batch", "instrument"})
        self.assertEqual(parameters["digest"], bytes.fromhex("ab" * 32))

    def test_capacity_sends_key_digests(self) -> None:
        tx, connection = transaction("fits")
        self.assertEqual(tx.capacity(MANIFEST, [b"\x00" * 32]), "fits")
        self.assertEqual(connection.execute.call_args.args[1]["k02"], [b"\x00" * 32])

    def test_decision_shape_is_checked(self) -> None:
        admitted = {
            "result": "admitted",
            "admitted_rows": 1,
            "duplicate_rows": 0,
            "coded_digests": ["11" * 32],
        }
        tx, _ = transaction(admitted)
        decision = tx.decide(
            MANIFEST, [{"k02_digest": "00" * 32}], structure_ok=True, content_ok=True
        )
        self.assertEqual((decision.result, decision.admitted_rows), ("admitted", 1))
        self.assertEqual(decision.coded_digests, frozenset({"11" * 32}))
        for bad in (
            {"result": "admitted"},
            {"result": "SYN-unknown"},
            "admitted",
            None,
            # MNE-11: one registered code per admitted row, no more, no fewer, no repeats.
            {**admitted, "coded_digests": []},
            {**admitted, "coded_digests": ["11" * 32, "11" * 32]},
            {**admitted, "coded_digests": "11" * 32},
        ):
            tx, _ = transaction(bad)
            with self.subTest(bad=bad), self.assertRaises(ResearchStorageError):
                tx.decide(MANIFEST, None, structure_ok=None, content_ok=None)

    def test_unknown_results_and_errors_are_sanitized(self) -> None:
        tx, _ = transaction("SYN-unknown")
        with self.assertRaises(ResearchStorageError):
            tx.status(MANIFEST)
        connection = MagicMock()
        connection.execute.side_effect = OperationalError(
            "SELECT", {"x": "SYN-marker"}, Exception()
        )
        with self.assertRaisesRegex(ResearchStorageError, "^Falló la operación de importación"):
            PostgresBatchTransaction(cast(Connection, connection)).status(MANIFEST)

    def test_result_sets_match_the_matrix(self) -> None:
        self.assertIn("proceed", STATUS_RESULTS)
        self.assertNotIn("proceed", CAPACITY_RESULTS | DECISION_RESULTS)
        self.assertTrue({"capacity", "fits"} <= CAPACITY_RESULTS)
        self.assertTrue({"admitted", "retry_required", "capacity"} <= DECISION_RESULTS)
        self.assertNotIn("fits", DECISION_RESULTS)


if __name__ == "__main__":
    unittest.main()
