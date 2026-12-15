"""Register a packaged rule version, or a synthetic policy manifest, as a draft.

Runs with the dedicated ``themis_rules`` database login (DB_PASSWORD) and asks interactively
for a live rules_admin session token; neither is accepted as an argument.

    python -m themis.dike.rules.sync rule <CODE> <VERSION>
    python -m themis.dike.rules.sync policy <manifest.json>
"""

import argparse
import os
from getpass import GetPassWarning, getpass
from pathlib import Path
from uuid import UUID
from warnings import catch_warnings, simplefilter

from pydantic import ValidationError
from sqlalchemy import create_engine
from sqlalchemy.exc import SQLAlchemyError

from themis.core.config import Settings
from themis.dike.identity.security import token_digest
from themis.dike.lifecycle.journal import Store, Unavailable
from themis.dike.rules.manifests import MANIFEST, PolicyManifest
from themis.dike.rules.registry import administration, register_policy, register_rule


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kind", choices=("rule", "policy"))
    parser.add_argument("target")
    parser.add_argument("version", nargs="?")
    args = parser.parse_args()
    version: UUID | None = None
    try:
        policy: PolicyManifest | None = None
        if args.kind == "policy":
            with Path(args.target).open("rb") as source:
                payload = source.read(16385)
            if len(payload) > 16384:
                raise ValueError("Manifest too large")
            parsed = MANIFEST.validate_json(payload)
            if not isinstance(parsed, PolicyManifest):
                raise ValueError("Rules are registered from the packaged catalog")
            policy = parsed
        elif not args.version:
            raise ValueError("Version required")
        with catch_warnings():
            simplefilter("error", GetPassWarning)
            session = token_digest(getpass("Sesión administrativa de THEMIS: "))
        if session is None:
            raise ValueError("Invalid session")
        settings = Settings.load("themis_rules")
        store = Store(
            Path(os.environ.get("THEMIS_LIFECYCLE_DIR", "/var/lib/themis-lifecycle")),
            settings.mode,
        )
        engine = create_engine(settings.database_url, hide_parameters=True)
        try:
            with administration(engine, store) as db:
                version = (
                    register_policy(db, session, policy)
                    if policy is not None
                    else register_rule(db, session, args.target, args.version)
                )
        finally:
            engine.dispose()
    except (
        OSError,
        ValueError,
        ValidationError,
        EOFError,
        SQLAlchemyError,
        Unavailable,
        GetPassWarning,
    ):
        parser.exit(1, "No se pudo registrar la versión sintética.\n")
    if version is None:
        parser.exit(1, "Registro denegado.\n")
    print(version)


if __name__ == "__main__":
    main()
