"""SQLAlchemy Core adapter of the withdrawal operator; connects only as research_operator."""

from __future__ import annotations

from datetime import datetime
from typing import cast

from sqlalchemy import Engine, text
from sqlalchemy.exc import SQLAlchemyError

from ..domain.profile import SYNTHETIC, DatasetProfile
from ..storage.postgres import ResearchStorageError
from ..storage.snapshots import operator_engine
from ..storage.version_gate import verify_database_identity
from .service import ApplyResult

_APPLY_RESULTS = frozenset({"applied", "already_applied", "absent"})
_LIMITS = (
    "SET LOCAL lock_timeout = '5s'",
    "SET LOCAL statement_timeout = '30s'",
)


class PostgresWithdrawals:
    def __init__(self, engine: Engine, profile: DatasetProfile = SYNTHETIC) -> None:
        self._engine = engine
        self._profile = profile

    @classmethod
    def disposable(cls, password: str, profile: DatasetProfile = SYNTHETIC) -> PostgresWithdrawals:
        return cls(operator_engine(password, profile.database), profile)

    def close(self) -> None:
        self._engine.dispose()

    def pending(self) -> tuple[str, ...]:
        try:
            with self._engine.begin() as connection:
                verify_database_identity(connection, "research_operator", self._profile)
                rows = connection.execute(text("SELECT response_digest FROM withdrawal.pending()"))
                return tuple(str(row.response_digest) for row in rows)
        except SQLAlchemyError:
            raise ResearchStorageError("Falló la lectura de retiros solicitados") from None

    def apply(self, response_digest: str, sequence: int) -> ApplyResult:
        try:
            with self._engine.begin() as connection:
                verify_database_identity(connection, "research_operator", self._profile)
                for statement in _LIMITS:
                    connection.exec_driver_sql(statement)
                result = connection.execute(
                    text("SELECT withdrawal.apply(:digest, :sequence)"),
                    {"digest": response_digest, "sequence": sequence},
                ).scalar_one()
        except SQLAlchemyError:
            raise ResearchStorageError("Falló la aplicación del retiro") from None
        if result not in _APPLY_RESULTS:
            raise ResearchStorageError("Resultado científico no reconocido")
        return cast(ApplyResult, result)

    # 027 (R-E2-1, R-E2-2, D-24 proposal): the operator's review signal and purges.
    def failure_windows(self) -> tuple[tuple[datetime, int], ...]:
        try:
            with self._engine.begin() as connection:
                verify_database_identity(connection, "research_operator", self._profile)
                rows = connection.execute(
                    text("SELECT window_start, failures FROM withdrawal.failure_windows()")
                )
                return tuple((row.window_start, int(row.failures)) for row in rows)
        except SQLAlchemyError:
            raise ResearchStorageError("Falló la lectura de la señal de retiros") from None

    def purge_failed_attempts(self) -> int:
        return self._count("SELECT withdrawal.purge_failed_attempts()", {})

    def close_campaign(self, campaign: str) -> int:
        return self._count("SELECT withdrawal.close_campaign(:campaign)", {"campaign": campaign})

    def _count(self, statement: str, parameters: dict[str, str]) -> int:
        try:
            with self._engine.begin() as connection:
                verify_database_identity(connection, "research_operator", self._profile)
                for limit in _LIMITS:
                    connection.exec_driver_sql(limit)
                return int(connection.execute(text(statement), parameters).scalar_one())
        except SQLAlchemyError:
            raise ResearchStorageError("Falló la purga del operador") from None
