"""Adapter from persisted evidence to the DIK-08 temporal filter (A-01).

The caller supplies a connection authorized to read the case; DIK-09 will fix that principal
inside its consistent capture. No HTTP surface uses this module (OBS-02). The adapter only maps
stored states: unknown dates stay unknown, and authority to treat validity as not applicable
comes from the catalog check enforced when the document was recorded.
"""

from dataclasses import dataclass
from datetime import date, datetime, timedelta
from typing import Any, Literal
from uuid import UUID

from sqlalchemy import Connection, text

from themis.dike.rules.manifests import PolicyManifest
from themis.dike.rules.temporal import (
    Check,
    Eligibility,
    Evidence,
    Origin,
    RetrospectivePermission,
    eligible,
)

ROWS = text("""
    SELECT a.id AS claim, a.revision, a.source_id, a.source_revision, a.scope, s.kind,
           a.observed_on, a.observation_of, s.issued_on, s.emission_of, s.validity_state,
           lower(s.validity) AS validity_from, upper(s.validity) AS validity_after,
           a.recorded_at, a.start_min, a.end_max, a.retired,
           EXISTS (SELECT 1 FROM atlas.evidence_assertions n
                   WHERE n.case_id=a.case_id AND n.scope=a.scope AND n.id=a.id
                     AND n.revision>a.revision) AS superseded,
           c.deleted_at IS NULL AS visible
    FROM atlas.evidence_assertions a
    JOIN atlas.evidence_sources s ON
        (s.case_id,s.scope,s.id,s.revision)=(a.case_id,a.scope,a.source_id,a.source_revision)
    JOIN atlas.casework_cases c ON c.id=a.case_id
    WHERE a.case_id=:case AND a.scope=:scope
    ORDER BY a.id, a.revision
""")
HEAD = text("""
    SELECT h.policy, h.checked_at, h.expires_at,
           atlas.evidence_check_state(:case,:scope,:claim,:revision,:day,:as_at) AS state
    FROM atlas.evidence_heads(:case,:scope,:claim,:revision,:day,:as_at) h
    ORDER BY h.id, h.revision
""")


@dataclass(frozen=True)
class Reference:
    claim: UUID
    revision: int


def evidence(row: Any, check: Check | None) -> Evidence:
    """Map one stored assertion revision without completing missing information."""
    document = row.kind == "simulated_document"
    observation = (row.claim, row.observation_of or row.revision)
    emission = (row.source_id, row.emission_of or row.source_revision) if document else None
    validity: tuple[date, date] | Literal["not_applicable_authorized"] | None
    if row.validity_state == "known":
        validity = (row.validity_from, row.validity_after - timedelta(days=1))
    elif row.validity_state == "not_applicable":
        validity = "not_applicable_authorized"
    else:
        validity = None
    return Evidence(
        source=(row.source_id, row.source_revision),
        assertion=(row.claim, row.revision),
        scope=row.scope,
        kind=row.kind,
        origin=Origin(row.observed_on, row.issued_on if document else None, observation, emission),
        recorded_at=row.recorded_at,
        earliest_occurrence=row.start_min,
        latest_occurrence=row.end_max,
        validity=validity,
        visible=row.visible,
        superseded=row.superseded,
        withdrawn=row.retired,
        check=check,
    )


def load(
    db: Connection, case: UUID, scope: str, day: date, as_at: datetime
) -> list[tuple[Reference, Evidence]]:
    """All assertion revisions of one scope, with the effective check on one civil day."""
    loaded = []
    for row in db.execute(ROWS, {"case": case, "scope": scope}):
        check = None
        if row.kind == "simulated_document":
            heads = db.execute(
                HEAD,
                {
                    "case": case,
                    "scope": scope,
                    "claim": row.claim,
                    "revision": row.revision,
                    "day": day,
                    "as_at": as_at,
                },
            ).all()
            if heads:
                first = heads[0]
                check = Check(
                    first.policy,
                    first.checked_at,
                    first.expires_at,
                    first.state,
                    (row.source_id, row.source_revision),
                    (row.claim, row.revision),
                )
        loaded.append((Reference(row.claim, row.revision), evidence(row, check)))
    return loaded


def eligibility(
    db: Connection,
    case: UUID,
    scope: str,
    policy: PolicyManifest,
    as_of: date,
    evaluated_at: datetime,
    day: date,
    permission: RetrospectivePermission | None = None,
) -> list[tuple[Reference, Eligibility]]:
    """Apply the R2 temporal table to every visible revision; invisible ones yield nothing."""
    results = []
    for reference, entry in load(db, case, scope, day, evaluated_at):
        decision = eligible(entry, scope, policy, as_of, evaluated_at, permission)
        if decision is not None:
            results.append((reference, decision))
    return results
