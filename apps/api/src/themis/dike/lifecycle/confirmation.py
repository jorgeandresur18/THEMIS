from datetime import UTC, datetime
from typing import Literal
from uuid import UUID

from fastapi import Request
from pydantic import BaseModel, ConfigDict
from sqlalchemy import Connection

from themis.dike.lifecycle.database import apply
from themis.dike.lifecycle.journal import Kind, Store


class DeletionConfirmation(BaseModel):
    model_config = ConfigDict(extra="forbid")
    confirm: Literal["DELETE"]


def confirm(db: Connection, request: Request, kind: Kind, target: UUID) -> None:
    store: Store = request.app.state.lifecycle_store
    entry = store.append(request.state.lifecycle_journal, kind, target, datetime.now(UTC))
    apply(db, entry, owner_request=True)
