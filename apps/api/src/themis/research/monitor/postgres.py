"""Read adapter of the private panel (053, ADR-0035, Proposed).

Connects with ``research_monitor`` (r0011, RR-053-1 corrected): a role without any table
privilege that only executes the aggregate functions of schema ``monitor``, read-only by default.
They return counts of the whole campaign and marginal counts of one variable at a time, never a
response, an identifier, a code digest, an organisation reference or a time finer than the
campaign. Every connection checks the dataset profile of the cluster first (ADR-0033 D33-02).
"""

from __future__ import annotations

from collections.abc import Mapping
from datetime import date

from sqlalchemy import URL, Engine, create_engine, text
from sqlalchemy.exc import SQLAlchemyError

from ..domain.profile import DatasetProfile
from .aggregates import Campaign, Snapshot
from .questions import PANEL_VARIABLES
from .results import CONFIGURATIONS


class MonitorUnavailable(Exception):
    """The scientific cluster could not be read (never carries a statement or a value)."""


_PROFILE = text("SELECT kind, purpose, database FROM instrument.dataset_profile()")
_CAMPAIGNS = text("SELECT * FROM monitor.campaigns()")
_COUNTERS = text("SELECT code, value FROM monitor.counters()")
_TOTALS = text("SELECT * FROM monitor.totals()")
# One variable per call, from the closed list that the function itself enforces.
_MARGINAL = text("SELECT value, n FROM monitor.marginal(:variable)")
# 056 (r0012): the shape of the multiple answer and the classes of CD-3 to CD-5.
_SHAPE = text("SELECT kind, n FROM monitor.shape(:variable)")
_INDICATOR = text("SELECT class, n FROM monitor.indicator(:code)")
MULTI_VARIABLES: tuple[str, ...] = ("V13",)


class MonitorReader:
    def __init__(self, engine: Engine, profile: DatasetProfile) -> None:
        self._engine = engine
        self._profile = profile

    @classmethod
    def connect(cls, password: str, profile: DatasetProfile) -> MonitorReader:
        url = URL.create(
            "postgresql+psycopg",
            username="research_monitor",
            password=password,
            host="research-db",
            database=profile.database,
        )
        engine = create_engine(
            url,
            hide_parameters=True,
            pool_pre_ping=True,
            connect_args={"connect_timeout": 3, "options": "-c default_transaction_read_only=on"},
        )
        return cls(engine, profile)

    def close(self) -> None:
        self._engine.dispose()

    def available(self) -> bool:
        try:
            with self._engine.connect() as connection:
                connection.execute(text("SELECT 1"))
            return True
        except SQLAlchemyError:
            return False

    def snapshot(self) -> Snapshot:
        try:
            # 056: one snapshot of the database for every call, so each denominator matches its
            # table even while responses arrive (read-only role, repeatable read).
            with self._engine.connect().execution_options(
                isolation_level="REPEATABLE READ"
            ) as connection:
                row = connection.execute(_PROFILE).one()
                expected = (self._profile.kind, self._profile.purpose, self._profile.database)
                if tuple(row) != expected:
                    raise MonitorUnavailable
                campaigns = tuple(
                    Campaign(code, status, _day(opens), _day(deadline), reason, tuple(versions))
                    for code, status, opens, deadline, reason, versions in connection.execute(
                        _CAMPAIGNS
                    )
                )
                counters = {code: int(value) for code, value in connection.execute(_COUNTERS)}
                totals = connection.execute(_TOTALS).one()
                stored, with_organisation, organisations, pending = totals
                marginals: dict[str, Mapping[str, int]] = {}
                for variable in PANEL_VARIABLES:
                    marginals[variable] = {
                        str(value): int(count)
                        for value, count in connection.execute(_MARGINAL, {"variable": variable})
                    }
                shapes: dict[str, Mapping[str, int]] = {
                    variable: {
                        str(kind): int(count)
                        for kind, count in connection.execute(_SHAPE, {"variable": variable})
                    }
                    for variable in MULTI_VARIABLES
                }
                classes: dict[str, Mapping[str, int]] = {
                    code: {
                        str(kind): int(count)
                        for kind, count in connection.execute(_INDICATOR, {"code": code})
                    }
                    for code in CONFIGURATIONS
                }
        except SQLAlchemyError:
            raise MonitorUnavailable from None
        return Snapshot(
            profile=f"{self._profile.kind}/{self._profile.purpose}",
            campaigns=campaigns,
            counters=counters,
            stored=int(stored),
            with_organisation=int(with_organisation),
            organisations=int(organisations),
            withdrawals_pending=int(pending),
            marginals=marginals,
            shapes=shapes,
            classes=classes,
        )


def _day(value: object) -> date:
    if not isinstance(value, date):
        raise MonitorUnavailable
    return value
