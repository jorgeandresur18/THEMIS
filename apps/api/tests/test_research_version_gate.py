from __future__ import annotations

import unittest
from unittest.mock import MagicMock

from themis.research.storage.version_gate import AUTHORIZED_EXTENSIONS, verify_extensions


def _connection(rows: list[tuple[str, str]]) -> MagicMock:
    connection = MagicMock()
    connection.execute.return_value = iter(rows)
    return connection


class ExtensionGateTest(unittest.TestCase):
    def test_only_preinstalled_plpgsql_is_authorized(self) -> None:
        self.assertEqual(AUTHORIZED_EXTENSIONS, (("plpgsql", "pg_catalog"),))
        verify_extensions(_connection([("plpgsql", "pg_catalog")]))

    def test_any_other_extension_stops_the_gate(self) -> None:
        for rows in (
            [("pgcrypto", "instrument"), ("plpgsql", "pg_catalog")],
            [("dblink", "public"), ("plpgsql", "pg_catalog")],
            [("plpgsql", "public")],
            [],
        ):
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                verify_extensions(_connection(rows))
