"""Local maintenance under the exclusive lifecycle gate."""

import argparse
import json
import os
import subprocess
from dataclasses import asdict
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

from pydantic import ValidationError
from sqlalchemy import Engine, create_engine, text
from sqlalchemy.exc import SQLAlchemyError

from themis.core.config import Settings
from themis.dike.audit import record
from themis.dike.lifecycle.database import (
    RETENTION,
    Checkpoint,
    checkpoint,
    exact,
    purge,
    reconcile,
    revoke_restored,
)
from themis.dike.lifecycle.journal import Backup, Journal, Store, Unavailable


class Incompatible(Unavailable):
    """Image code, declared revision and database revision do not agree."""


def code_head() -> str:
    from alembic.config import Config
    from alembic.script import ScriptDirectory

    head = ScriptDirectory.from_config(Config("alembic.ini")).get_current_head()
    if head is None:
        raise Incompatible
    return head


def declared_revision() -> str:
    revision = os.environ.get("THEMIS_SCHEMA_REVISION", "")
    if not revision:
        raise Incompatible
    return revision


def database_revision(engine: Engine) -> str | None:
    """Return the stamped revision, None for an empty schema; fail on anything ambiguous."""
    with engine.connect() as db:
        if db.execute(text("SELECT to_regclass('atlas.alembic_version')")).scalar() is None:
            populated = db.execute(
                text("""
                SELECT EXISTS (SELECT 1 FROM pg_class c JOIN pg_namespace n
                               ON n.oid=c.relnamespace WHERE n.nspname='atlas')
            """)
            ).scalar_one()
            if populated:
                raise Incompatible
            return None
        versions = db.execute(text("SELECT version_num FROM atlas.alembic_version")).scalars().all()
    if len(versions) != 1:
        raise Incompatible
    return str(versions[0])


def status(engine: Engine) -> dict[str, object]:
    head, declared = code_head(), os.environ.get("THEMIS_SCHEMA_REVISION") or None
    current = database_revision(engine)
    return {
        "code_head": head,
        "declared": declared,
        "database": current,
        "compatible": head == declared == current,
    }


def startup(engine: Engine, store: Store) -> None:
    """Start without migrating persistent state; only an empty database is installed."""
    expected = declared_revision()
    if expected != code_head():
        raise Incompatible
    current = database_revision(engine)
    if current is None:
        subprocess.run(["alembic", "upgrade", expected], check=True)
    elif current != expected:
        raise Incompatible
    initialize(engine, store)


def initialize(engine: Engine, store: Store) -> None:
    with engine.begin() as db:
        existing = checkpoint(db)
        if existing is None and not store.file.exists():
            entry = exact(store.initialize())
            db.execute(
                text("""
                INSERT INTO atlas.lifecycle_checkpoint (identity,epoch,sequence,digest)
                VALUES (:identity,:epoch,:sequence,:digest)
            """),
                asdict(entry),
            )
        elif existing is None or store.read().identity != existing.identity:
            raise Unavailable


def rotate(db: Engine, store: Store, journal: Journal) -> None:
    epoch = uuid4()
    with db.begin() as connection:
        connection.execute(
            text("""
            UPDATE atlas.lifecycle_checkpoint SET epoch=:epoch
        """),
            {"epoch": epoch},
        )
    journal.epoch = epoch
    journal.phase = "open"
    journal.restore = None
    store.write(journal)


def assert_open(engine: Engine, journal: Journal) -> None:
    with engine.connect() as db:
        if journal.phase != "open" or checkpoint(db) != exact(journal):
            raise Unavailable


def begin_backup(engine: Engine, store: Store) -> dict[str, object]:
    journal = store.read()
    assert_open(engine, journal)
    journal.phase = "backup"
    store.write(journal)
    return {"profile": journal.profile, **asdict(exact(journal))}


def finish_backup(engine: Engine, store: Store) -> None:
    journal = store.read()
    with engine.connect() as db:
        state = checkpoint(db)
        if (
            journal.phase != "backup"
            or state is None
            or state.identity != journal.identity
            or state.sequence != len(journal.entries)
            or state.digest != journal.head
        ):
            raise Unavailable
    rotate(engine, store, journal)


def begin_restore(store: Store, backup: Backup, now: datetime) -> None:
    journal = store.read()
    if (
        journal.phase == "backup"
        or backup.profile != journal.profile
        or backup.identity != journal.identity
        or not journal.prefix(backup.sequence, backup.digest)
        or not now - RETENTION < backup.created_at <= now
    ):
        raise Unavailable
    journal.phase = "restore"
    journal.restore = backup
    store.write(journal)


def finish_restore(engine: Engine, store: Store, now: datetime) -> tuple[int, int]:
    journal = store.read()
    backup = journal.restore
    if journal.phase != "restore" or backup is None:
        raise Unavailable
    with engine.begin() as db:
        if checkpoint(db) != Checkpoint(
            backup.identity, backup.epoch, backup.sequence, backup.digest
        ):
            raise Unavailable
        restored = db.execute(text("SELECT version_num FROM atlas.alembic_version")).scalar_one()
        if restored != code_head() or restored != declared_revision():
            raise Incompatible
        reconcile(db, journal)
        revoke_restored(db, now)
        result = purge(db, now)
        cases = [entry.target for entry in journal.entries if entry.kind == "case"]
        users = [entry.target for entry in journal.entries if entry.kind == "user"]
        valid = db.execute(
            text("""
            SELECT (SELECT count(*) FROM atlas.directory_companies)=36
            AND NOT EXISTS (SELECT 1 FROM atlas.casework_cases WHERE dataset_kind<>'synthetic')
            AND NOT EXISTS (SELECT 1 FROM atlas.identity_sessions WHERE revoked_at IS NULL)
            AND NOT EXISTS (SELECT 1 FROM atlas.identity_invitations WHERE consumed_at IS NULL)
            AND NOT EXISTS (
                SELECT 1 FROM atlas.casework_cases WHERE deleted_at IS NULL AND
                    (id=ANY(CAST(:cases AS uuid[])) OR owner_id=ANY(CAST(:users AS uuid[])))
            )
            AND NOT EXISTS (
                SELECT 1 FROM atlas.identity_users
                WHERE status<>'deleted' AND id=ANY(CAST(:users AS uuid[]))
            )
        """),
            {"cases": cases, "users": users},
        ).scalar_one()
        if not valid or checkpoint(db) != Checkpoint(
            journal.identity, backup.epoch, len(journal.entries), journal.head
        ):
            raise Unavailable
        record(db, uuid4(), "backup.restore", "success", target_type="backup")
    rotate(engine, store, journal)
    return result


def recover(engine: Engine, store: Store) -> None:
    journal = store.read()
    with engine.begin() as db:
        state = checkpoint(db)
        if journal.phase != "open" or state is None or state.epoch != journal.epoch:
            raise Unavailable
        reconcile(db, journal)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "command",
        choices=(
            "startup",
            "initialize",
            "begin-backup",
            "finish-backup",
            "begin-restore",
            "finish-restore",
            "recover",
            "purge",
            "status",
        ),
    )
    parser.add_argument("--manifest")
    args = parser.parse_args()
    settings = Settings.load("themis_migrator")
    store = Store(
        Path(os.environ.get("THEMIS_LIFECYCLE_DIR", "/var/lib/themis-lifecycle")), settings.mode
    )
    engine = create_engine(settings.database_url, hide_parameters=True)
    output: object = {"status": "ok"}
    try:
        with store.lock(exclusive=True):
            if args.command == "startup":
                startup(engine, store)
            elif args.command == "status":
                output = status(engine)
            elif args.command == "initialize":
                initialize(engine, store)
            elif args.command == "begin-backup":
                output = begin_backup(engine, store)
            elif args.command == "finish-backup":
                finish_backup(engine, store)
            elif args.command == "begin-restore":
                begin_restore(
                    store, Backup.model_validate_json(args.manifest or ""), datetime.now(UTC)
                )
            elif args.command == "finish-restore":
                journal = store.read()
                backup = journal.restore
                with engine.connect() as db:
                    if (
                        journal.phase != "restore"
                        or backup is None
                        or checkpoint(db)
                        != Checkpoint(backup.identity, backup.epoch, backup.sequence, backup.digest)
                    ):
                        raise Unavailable
                    version = db.execute(
                        text("SELECT version_num FROM atlas.alembic_version")
                    ).scalar_one()
                expected = declared_revision()
                if version != expected:
                    # An older copy is upgraded only with explicit authorization, enforced in
                    # migrations/env.py; otherwise the installation remains closed.
                    subprocess.run(["alembic", "upgrade", expected], check=True)
                output = finish_restore(engine, store, datetime.now(UTC))
            elif args.command == "recover":
                recover(engine, store)
            elif args.command == "purge":
                assert_open(engine, store.read())
                with engine.begin() as db:
                    output = purge(db, datetime.now(UTC))
    except (Unavailable, SQLAlchemyError, ValidationError, subprocess.CalledProcessError):
        parser.exit(1, "Operación de ciclo de vida no disponible; verificar el estado local.\n")
    finally:
        engine.dispose()
    print(json.dumps(output, default=str))


if __name__ == "__main__":
    main()
