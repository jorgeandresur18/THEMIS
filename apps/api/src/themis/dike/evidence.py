"""Internal evidence writes; callers authenticate the worker before passing their ID."""

from dataclasses import asdict
from datetime import datetime
from json import dumps
from typing import Literal, cast
from uuid import UUID, uuid4

from sqlalchemy import Engine, text

from themis.dike.lifecycle.database import exact
from themis.dike.lifecycle.journal import Store, Unavailable

Execution = Literal["applied", "already_applied", "denied"]


def declare(
    engine: Engine,
    store: Store,
    worker: UUID,
    case: UUID,
    declaration: dict[str, object],
    request_id: UUID | None = None,
) -> bool:
    """Record a worker declaration; the audit row carries the caller's request ID."""
    with store.lock(exclusive=False):
        journal = store.read()
        if journal.phase != "open":
            raise Unavailable
        with engine.begin() as db:
            db.execute(
                text("SELECT set_config('app.user_id', :owner, true)"), {"owner": str(worker)}
            )
            return bool(
                db.execute(
                    text("""
                        SELECT atlas.evidence_declare(:case, CAST(:item AS jsonb), :request,
                            :identity, :epoch, :sequence, :digest)
                    """),
                    {
                        "case": case,
                        "item": dumps(declaration),
                        "request": request_id or uuid4(),
                        **asdict(exact(journal)),
                    },
                ).scalar_one()
            )


def approve(
    engine: Engine, store: Store, case: UUID, plan: dict[str, object], expires_at: datetime
) -> UUID | None:
    if expires_at.utcoffset() is None:
        raise ValueError("An aware expiration is required")
    with store.lock(exclusive=False):
        journal = store.read()
        if journal.phase != "open":
            raise Unavailable
        with engine.begin() as db:
            return cast(
                UUID | None,
                db.execute(
                    text("""
                        SELECT atlas.evidence_approve(:case, CAST(:item AS jsonb), :expires,
                            :identity, :epoch, :sequence, :digest)
                    """),
                    {
                        "case": case,
                        "item": dumps(plan),
                        "expires": expires_at,
                        **asdict(exact(journal)),
                    },
                ).scalar_one(),
            )


def execute(engine: Engine, store: Store, approval: UUID) -> Execution:
    with store.lock(exclusive=False):
        journal = store.read()
        if journal.phase != "open":
            raise Unavailable
        with engine.begin() as db:
            return cast(
                Execution,
                db.execute(
                    text("""
                        SELECT atlas.evidence_execute(:approval, :identity, :epoch,
                            :sequence, :digest)
                    """),
                    {"approval": approval, **asdict(exact(journal))},
                ).scalar_one(),
            )


def revoke(engine: Engine, store: Store, approval: UUID) -> bool:
    with store.lock(exclusive=False):
        journal = store.read()
        if journal.phase != "open":
            raise Unavailable
        with engine.begin() as db:
            return bool(
                db.execute(
                    text("""
                        SELECT atlas.evidence_revoke(:approval, :identity, :epoch,
                            :sequence, :digest)
                    """),
                    {"approval": approval, **asdict(exact(journal))},
                ).scalar_one()
            )
