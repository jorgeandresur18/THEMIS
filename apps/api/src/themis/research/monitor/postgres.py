"""Read adapter of the private panel (053, ADR-0035, Proposed).

Connects with the read-only role ``research_backup`` that ``up.sh status`` already uses (040),
and only runs the aggregate statements below: counts of the whole campaign and marginal counts of
one variable at a time. No statement returns a response, an identifier, a code digest, an
organisation reference or a time finer than the campaign. Every connection checks the dataset
profile of the cluster first (ADR-0033 D33-02).
"""

from __future__ import annotations

from collections.abc import Mapping
from datetime import date

from sqlalchemy import URL, Engine, create_engine, text
from sqlalchemy.exc import SQLAlchemyError

from ..domain.profile import DatasetProfile
from .aggregates import MARGINALS, Campaign, Snapshot


class MonitorUnavailable(Exception):
    """The scientific cluster could not be read (never carries a statement or a value)."""


_PROFILE = text("SELECT kind, purpose, database FROM ops.dataset_profile")
_CAMPAIGNS = text("""
    SELECT c.code, c.status,
           (c.opens_at AT TIME ZONE 'America/Guayaquil')::date,
           (c.deadline AT TIME ZONE 'America/Guayaquil')::date,
           coalesce(c.pause_reason, c.close_reason),
           array_agg(v.instrument_version ORDER BY v.instrument_version)
      FROM admission.campaigns AS c
      JOIN admission.campaign_versions AS v ON v.campaign = c.code
     GROUP BY c.code ORDER BY c.opens_at, c.code
""")
_COUNTERS = text("SELECT code, sum(value)::bigint FROM admission.counters GROUP BY code")
_STORED = text("""
    SELECT count(*), count(organisation_ref), count(DISTINCT organisation_ref)
      FROM corpus.responses
""")
_PENDING = text("SELECT count(*) FROM withdrawal.codes WHERE requested")
# One variable per statement; the variable name is bound, never interpolated. A multiple answer
# is counted once per chosen code (none of the panel's variables is multiple today).
_MARGINAL = text("""
    SELECT value, count(*)
      FROM corpus.responses AS r,
           LATERAL (SELECT CASE jsonb_typeof(r.answers -> :variable)
                             WHEN 'string' THEN r.answers ->> :variable
                           END AS value
                    UNION ALL
                    SELECT jsonb_array_elements_text(r.answers -> :variable)
                     WHERE jsonb_typeof(r.answers -> :variable) = 'array') AS a
     WHERE value IS NOT NULL
     GROUP BY value
""")


class MonitorReader:
    def __init__(self, engine: Engine, profile: DatasetProfile) -> None:
        self._engine = engine
        self._profile = profile

    @classmethod
    def connect(cls, password: str, profile: DatasetProfile) -> MonitorReader:
        url = URL.create(
            "postgresql+psycopg",
            username="research_backup",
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
            with self._engine.connect() as connection:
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
                stored, with_organisation, organisations = connection.execute(_STORED).one()
                pending = connection.execute(_PENDING).scalar_one()
                marginals: dict[str, Mapping[str, int]] = {}
                for variable, _title in MARGINALS:
                    marginals[variable] = {
                        str(value): int(count)
                        for value, count in connection.execute(_MARGINAL, {"variable": variable})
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
        )


def _day(value: object) -> date:
    if not isinstance(value, date):
        raise MonitorUnavailable
    return value
