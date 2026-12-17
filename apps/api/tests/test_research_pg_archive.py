from __future__ import annotations

import subprocess
import unittest
from unittest.mock import patch

from themis.research.lifecycle.pg_archive import PostgresRestoreTarget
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
    def test_failed_replay_does_not_expose_client_diagnostics(self, run: unittest.mock.Mock) -> None:
        run.side_effect = subprocess.CalledProcessError(1, ["psql"], stderr=b"SYN-marker")
        with self.assertRaisesRegex(InvalidBackup, "^Falló una operación del cliente"):
            PostgresRestoreTarget(_COMPOSE).replay_withdrawal("b" * 64)

    @patch("themis.research.lifecycle.pg_archive.subprocess.run")
    def test_open_target_is_refused_before_consuming_dump(self, run: unittest.mock.Mock) -> None:
        from io import BytesIO

        run.return_value.stdout = b"f\n"
        with self.assertRaises(InvalidBackup):
            PostgresRestoreTarget(_COMPOSE).restore_dump(BytesIO(b"SYN"))
        run.assert_called_once()
