from dataclasses import dataclass
from datetime import datetime, timedelta
from uuid import UUID, uuid4

from sqlalchemy import Connection, text

from themis.dike.audit import record
from themis.dike.lifecycle.journal import Journal, Marker, Unavailable

RETENTION = timedelta(days=30)


@dataclass(frozen=True)
class Checkpoint:
    identity: UUID
    epoch: UUID
    sequence: int
    digest: str


def checkpoint(db: Connection) -> Checkpoint | None:
    row = db.execute(
        text("""
        SELECT identity,epoch,sequence,digest FROM atlas.lifecycle_checkpoint WHERE singleton
    """)
    ).one_or_none()
    return Checkpoint(*row) if row else None


def exact(journal: Journal) -> Checkpoint:
    return Checkpoint(journal.identity, journal.epoch, len(journal.entries), journal.head)


def apply(db: Connection, entry: Marker, *, owner_request: bool = False) -> None:
    function = "confirm_own_tombstone" if owner_request else "apply_tombstone"
    db.execute(
        text(f"""
        SELECT atlas.{function}(:kind,:target,:requested_at,:sequence,:digest)
    """),
        entry.model_dump(exclude={"previous"}),
    )


def reconcile(db: Connection, journal: Journal) -> None:
    head = checkpoint(db)
    if (
        head is None
        or head.identity != journal.identity
        or not journal.prefix(head.sequence, head.digest)
    ):
        raise Unavailable
    for entry in journal.entries[head.sequence :]:
        apply(db, entry)
        record(
            db,
            uuid4(),
            "tombstones.reapply",
            "success",
            target_type=entry.kind,
            target=entry.target,
        )


def revoke_restored(db: Connection, now: datetime) -> None:
    db.execute(
        text("""
        UPDATE atlas.identity_sessions SET revoked_at=:now WHERE revoked_at IS NULL
    """),
        {"now": now},
    )
    db.execute(
        text("""
        UPDATE atlas.identity_invitations SET consumed_at=:now,intended_password_hash=NULL
        WHERE consumed_at IS NULL
    """),
        {"now": now},
    )


def purge(db: Connection, now: datetime) -> tuple[int, int]:
    cutoff = {"cutoff": now - RETENTION}
    cases = list(
        db.execute(
            text("""
        DELETE FROM atlas.casework_cases WHERE deleted_at<=:cutoff RETURNING id
    """),
            cutoff,
        ).scalars()
    )
    for case_id in cases:
        record(db, uuid4(), "case.purge", "success", target_type="case", target=case_id)
    db.execute(
        text("""
        DELETE FROM atlas.identity_invitations i USING atlas.identity_users u
        WHERE u.deleted_at<=:cutoff AND
          (i.intended_identity=u.email OR i.consumed_by=u.id OR i.created_by=u.id)
    """),
        cutoff,
    )
    db.execute(
        text("""
        DELETE FROM atlas.identity_login_attempts a USING atlas.identity_users u
        WHERE u.deleted_at<=:cutoff AND a.bucket_key=u.email
    """),
        cutoff,
    )
    users = list(
        db.execute(
            text("""
        DELETE FROM atlas.identity_users WHERE deleted_at<=:cutoff RETURNING id
    """),
            cutoff,
        ).scalars()
    )
    for user in users:
        record(db, uuid4(), "account.purge", "success", target_type="user", target=user)
    return len(cases), len(users)
