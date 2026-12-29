"""Account of the private research panel (053, ADR-0035, Proposed).

``python -m themis.admin.cli account --number N`` issues the invitation of
``research_admin-NNN@example.test`` and accepts it in the same transaction, with the operator
commands of domain A (themis.dike.identity.cli): the same catalogue, argon2id hash, lockout and
audit. Prints the account and its generated password once, as JSON, for the owner to keep in a
password manager; the password is never stored in clear. ``reissue`` and ``revoke-role`` stay
in themis.dike.identity.cli.
"""

import argparse
import json
import os
from pathlib import Path
from uuid import uuid4

from sqlalchemy import create_engine
from sqlalchemy.exc import SQLAlchemyError

from themis.core.config import Settings
from themis.dike.identity import service
from themis.dike.identity.cli import OperatorError, issue
from themis.dike.lifecycle.database import checkpoint, exact
from themis.dike.lifecycle.journal import Store, Unavailable

from .settings import ROLE


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    account = commands.add_parser("account")
    account.add_argument("--number", type=int, required=True)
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
            issued = issue(db, ROLE, args.number)
            user = service.accept(db, issued["token"], uuid4())
            if user is None or ROLE not in user.roles:
                raise OperatorError("No se pudo activar la cuenta")
    except OperatorError as error:
        parser.exit(1, f"{error}\n")
    except (SQLAlchemyError, Unavailable):
        parser.exit(1, "Operación de base de datos no disponible\n")
    finally:
        engine.dispose()
    print(json.dumps({"email": issued["email"], "password": issued["password"]}))


if __name__ == "__main__":
    main()
