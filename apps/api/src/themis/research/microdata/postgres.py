"""Read adapter of the microdata functions (057, r0013, ADR-0036).

Connects with ``research_microdata``: a role without any table privilege that only executes the
functions of schema ``microdata``. Each call records itself in ``microdata.access_log`` with the
panel account that asked (or ``operator`` for the export command on the server). The export reads
and seals in one transaction: the plain CSV is built here, its SHA-256 stored with the read, and
nothing is returned unless both committed.
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from datetime import datetime
from typing import Any

from sqlalchemy import URL, Connection, Engine, Row, create_engine, text
from sqlalchemy.exc import SQLAlchemyError

from ..domain.profile import DatasetProfile
from .dataset import FORMAT, PSEUDONYM, Record, csv_bytes

_PROFILE = text("SELECT kind, purpose, database FROM instrument.dataset_profile()")
_LIST = text("SELECT * FROM microdata.responses(:account, :purpose)")
_ONE = text("SELECT * FROM microdata.response(:account, :pseudonym)")
_SEAL = text("SELECT microdata.seal(:account, :digest)")
_EXPORT_ID = text("SELECT current_setting('themis.microdata_export', true)")
_EXPORTS = text("SELECT * FROM microdata.exports()")


class MicrodataUnavailable(Exception):
    """The microdata functions could not be read (role, profile or database)."""


@dataclass(frozen=True)
class Export:
    id: int
    occurred_at: datetime
    account: str
    rows: int
    watermark: int
    digest: str
    obsolete: bool


class MicrodataReader:
    def __init__(self, engine: Engine, profile: DatasetProfile) -> None:
        self._engine = engine
        self._profile = profile

    @classmethod
    def connect(cls, password: str, profile: DatasetProfile) -> MicrodataReader:
        url = URL.create(
            "postgresql+psycopg",
            username="research_microdata",
            password=password,
            host="research-db",
            database=profile.database,
        )
        engine = create_engine(
            url, hide_parameters=True, pool_pre_ping=True, connect_args={"connect_timeout": 3}
        )
        return cls(engine, profile)

    def close(self) -> None:
        self._engine.dispose()

    def _check(self, connection: Connection) -> None:
        row = connection.execute(_PROFILE).one()
        if tuple(row) != (self._profile.kind, self._profile.purpose, self._profile.database):
            raise MicrodataUnavailable

    def responses(self, account: str) -> list[Record]:
        try:
            with self._engine.begin() as connection:
                self._check(connection)
                return _records(connection.execute(_LIST, {"account": account, "purpose": "list"}))
        except SQLAlchemyError:
            raise MicrodataUnavailable from None

    def response(self, account: str, pseudonym: str) -> Record | None:
        if not PSEUDONYM.fullmatch(pseudonym):
            return None
        try:
            with self._engine.begin() as connection:
                self._check(connection)
                found = _records(
                    connection.execute(_ONE, {"account": account, "pseudonym": pseudonym})
                )
        except SQLAlchemyError:
            raise MicrodataUnavailable from None
        return found[0] if found else None

    def export(self, account: str) -> tuple[bytes, dict[str, object]]:
        """The plain CSV of every response and its manifest, sealed in the same transaction."""
        try:
            with self._engine.begin() as connection:
                self._check(connection)
                records = _records(
                    connection.execute(_LIST, {"account": account, "purpose": "export"})
                )
                payload = csv_bytes(records)
                digest = hashlib.sha256(payload).hexdigest()
                connection.execute(_SEAL, {"account": account, "digest": digest})
                export_id = int(connection.execute(_EXPORT_ID).scalar_one())
                exports = {e.id: e for e in _exports(connection)}
        except (SQLAlchemyError, ValueError, TypeError):
            raise MicrodataUnavailable from None
        sealed = exports.get(export_id)
        if sealed is None or sealed.digest != digest or sealed.rows != len(records):
            raise MicrodataUnavailable
        manifest: dict[str, object] = {
            "format": FORMAT,
            "export": export_id,
            "rows": len(records),
            "sha256_csv": digest,
            "withdrawal_watermark": sealed.watermark,
            "instruments": sorted({r.instrument for r in records}),
            "consents": sorted({r.consent for r in records}),
        }
        return payload, manifest

    def exports(self) -> list[Export]:
        try:
            with self._engine.connect() as connection:
                self._check(connection)
                return _exports(connection)
        except SQLAlchemyError:
            raise MicrodataUnavailable from None


def _records(rows: Iterable[Row[Any]]) -> list[Record]:
    out = []
    for row in rows:
        pseudonym, instrument, consent, answers = tuple(row)
        if not isinstance(answers, Mapping) or not PSEUDONYM.fullmatch(str(pseudonym)):
            raise MicrodataUnavailable
        out.append(Record(str(pseudonym), str(instrument), str(consent), dict(answers)))
    return out


def _exports(connection: Connection) -> list[Export]:
    return [
        Export(int(i), when, str(who), int(n), int(mark), str(sha), bool(old))
        for i, when, who, n, mark, sha, old in connection.execute(_EXPORTS)
    ]


def manifest_line(manifest: Mapping[str, object]) -> str:
    return json.dumps(manifest, ensure_ascii=False, sort_keys=True)
