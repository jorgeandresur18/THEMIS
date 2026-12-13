"""Operator commands for the local synthetic catalog. Never accept user-supplied secrets."""

import argparse
import json
import os
from datetime import UTC, datetime, timedelta
from pathlib import Path
from secrets import token_urlsafe
from typing import Literal
from uuid import uuid4

from sqlalchemy import Connection, create_engine, text
from sqlalchemy.exc import SQLAlchemyError

from themis.core.config import Settings
from themis.dike.audit import record
from themis.dike.identity.security import PASSWORDS, ROLES, catalog_email, token_digest
from themis.dike.identity.service import lock_account
from themis.dike.lifecycle.database import checkpoint, exact
from themis.dike.lifecycle.journal import Store, Unavailable


class OperatorError(Exception):
    """A safe, user-facing error."""


def issue(db: Connection, role: str, number: int) -> dict[str, str]:
    email = f"{role}-{number:03d}@example.test"
    if catalog_email(email) is None:
        raise OperatorError("Identidad fuera del catálogo sintético")
    lock_account(db, email)
    if db.execute(
        text("SELECT id FROM atlas.identity_users WHERE email=:email"), {"email": email}
    ).first():
        raise OperatorError("La identidad ya existe")
    db.execute(
        text("""
        DELETE FROM atlas.identity_invitations WHERE intended_identity=:email
          AND expires_at <= now() AND consumed_at IS NULL
    """),
        {"email": email},
    )
    if db.execute(
        text("""
        SELECT id FROM atlas.identity_invitations
         WHERE intended_identity=:email AND consumed_at IS NULL
    """),
        {"email": email},
    ).first():
        raise OperatorError("La identidad ya tiene una invitación pendiente")

    password, token = token_urlsafe(24), token_urlsafe(32)
    invitation_id = uuid4()
    db.execute(
        text("""
        INSERT INTO atlas.identity_invitations
            (id, intended_role, intended_identity, intended_password_hash, token_hash, expires_at)
        VALUES (:id, :role, :email, :password, :digest, :expires)
    """),
        {
            "id": invitation_id,
            "role": role,
            "email": email,
            "password": PASSWORDS.hash(password),
            "digest": token_digest(token),
            "expires": datetime.now(UTC) + timedelta(hours=72),
        },
    )
    record(
        db,
        uuid4(),
        "auth.invitation_issue",
        "success",
        affected_role=role,
        target_type="invitation",
        target=invitation_id,
    )
    return {"email": email, "password": password, "token": token}


def administer(db: Connection, command: str, email: str, role: str | None) -> dict[str, str]:
    if catalog_email(email) != email:
        raise OperatorError("Identidad fuera del catálogo sintético")
    lock_account(db, email)
    user = db.execute(
        text("""
        SELECT id FROM atlas.identity_users WHERE email=:email AND status='active'
    """),
        {"email": email},
    ).scalar_one_or_none()
    if user is None:
        raise OperatorError("Cuenta no disponible")
    if command == "reissue":
        password = token_urlsafe(24)
        db.execute(
            text("""
            UPDATE atlas.identity_users SET password_hash=:hash, updated_at=now() WHERE id=:id
        """),
            {"hash": PASSWORDS.hash(password), "id": user},
        )
        db.execute(
            text("""
            UPDATE atlas.identity_sessions SET revoked_at=now()
             WHERE user_id=:id AND revoked_at IS NULL
        """),
            {"id": user},
        )
        record(db, uuid4(), "auth.credential_reissue", "success", target_type="user", target=user)
        return {"email": email, "password": password}
    if command == "grant-role":
        changed = db.execute(
            text("""
            INSERT INTO atlas.identity_user_roles (user_id, role)
            VALUES (:id, :role) ON CONFLICT DO NOTHING RETURNING role
        """),
            {"id": user, "role": role},
        ).scalar_one_or_none()
        action = "user.role_grant"
    else:
        changed = db.execute(
            text("""
            DELETE FROM atlas.identity_user_roles WHERE user_id=:id AND role=:role RETURNING role
        """),
            {"id": user, "role": role},
        ).scalar_one_or_none()
        action = "user.role_revoke"
    outcome: Literal["success", "denied"] = "success" if changed else "denied"
    record(db, uuid4(), action, outcome, affected_role=role, target_type="user", target=user)
    return {"status": "changed" if changed else "unchanged"}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    invite = commands.add_parser("invite")
    invite.add_argument("--role", choices=ROLES, default="worker")
    invite.add_argument("--number", type=int, required=True)
    for action in ("reissue", "grant-role", "revoke-role"):
        command = commands.add_parser(action)
        command.add_argument("email")
        if action != "reissue":
            command.add_argument("--role", choices=ROLES, required=True)
    args = parser.parse_args()
    settings = Settings.load("themis_migrator")
    engine = create_engine(settings.database_url, hide_parameters=True)
    store = Store(
        Path(os.environ.get("THEMIS_LIFECYCLE_DIR", "/var/lib/themis-lifecycle")), settings.mode
    )
    try:
        with store.lock(exclusive=False), engine.begin() as db:
            journal = store.read()
            if journal.phase != "open" or checkpoint(db) != exact(journal):
                raise Unavailable
            if args.command == "invite":
                result = issue(db, args.role, args.number)
            else:
                result = administer(db, args.command, args.email, getattr(args, "role", None))
    except OperatorError as error:
        parser.exit(1, f"{error}\n")
    except (SQLAlchemyError, Unavailable):
        parser.exit(1, "Operación de base de datos no disponible\n")
    finally:
        engine.dispose()
    print(json.dumps(result))


if __name__ == "__main__":
    main()
