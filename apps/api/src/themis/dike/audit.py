from datetime import datetime
from typing import Literal
from uuid import UUID

from sqlalchemy import Connection, text

Outcome = Literal["success", "denied", "failure"]


def record(
    connection: Connection,
    request_id: UUID,
    action: str,
    outcome: Outcome,
    *,
    actor: UUID | None = None,
    role: str | None = None,
    affected_role: str | None = None,
    target_type: str | None = None,
    target: UUID | None = None,
) -> None:
    connection.execute(
        text("""
            INSERT INTO atlas.audit_events
                (request_id, actor_id, actor_role, action, outcome, target_type, target_id,
                 metadata)
            VALUES (:request_id, :actor, :role, :action, :outcome, :target_type, :target,
                    jsonb_strip_nulls(jsonb_build_object('role', CAST(:affected_role AS text))))
        """),
        {
            "request_id": request_id,
            "actor": actor,
            "role": role,
            "affected_role": affected_role,
            "action": action,
            "outcome": outcome,
            "target_type": target_type,
            "target": target,
        },
    )


def list_events(
    connection: Connection,
    action: str | None,
    since: datetime | None,
    until: datetime | None,
    actor: UUID | None,
    page: int,
    size: int,
) -> tuple[list[dict[str, object]], int]:
    filters = {
        "action": ("action = :action", action),
        "since": ("occurred_at >= :since", since),
        "until": ("occurred_at <= :until", until),
        "actor": ("actor_id = :actor", actor),
    }
    conditions = [condition for condition, value in filters.values() if value is not None]
    where = " WHERE " + " AND ".join(conditions) if conditions else ""
    params = {key: value for key, (_, value) in filters.items() if value is not None}
    total = connection.execute(
        text(f"SELECT count(*) FROM atlas.audit_events{where}"), params
    ).scalar_one()
    rows = connection.execute(
        text(f"""
            SELECT id, occurred_at, actor_id, actor_role, action, target_type, target_id,
                   outcome, request_id, metadata FROM atlas.audit_events{where}
             ORDER BY occurred_at DESC, id DESC LIMIT :size OFFSET :offset
        """),
        {**params, "size": size, "offset": (page - 1) * size},
    ).mappings()
    return [dict(row) for row in rows], int(total)
