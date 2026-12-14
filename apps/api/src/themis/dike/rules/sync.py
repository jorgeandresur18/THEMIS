"""Register a local synthetic manifest as a draft using a rules_admin session."""

import argparse
import os
from getpass import GetPassWarning, getpass
from pathlib import Path
from warnings import catch_warnings, simplefilter

from sqlalchemy import create_engine
from sqlalchemy.exc import SQLAlchemyError

from themis.core.config import Settings
from themis.dike.identity.security import token_digest
from themis.dike.lifecycle.journal import Store, Unavailable
from themis.dike.rules.manifests import MANIFEST
from themis.dike.rules.registry import administration, register


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    args = parser.parse_args()
    try:
        with args.manifest.open("rb") as source:
            payload = source.read(16385)
        if len(payload) > 16384:
            raise ValueError("Manifest too large")
        manifest = MANIFEST.validate_json(payload)
        with catch_warnings():
            simplefilter("error", GetPassWarning)
            session = token_digest(getpass("Sesión administrativa de THEMIS: "))
        if session is None:
            raise ValueError("Invalid session")
        settings = Settings.load("themis_app")
        store = Store(
            Path(os.environ.get("THEMIS_LIFECYCLE_DIR", "/var/lib/themis-lifecycle")),
            settings.mode,
        )
        engine = create_engine(settings.database_url, hide_parameters=True)
        try:
            with administration(engine, store) as db:
                version = register(db, session, manifest)
        finally:
            engine.dispose()
    except (OSError, ValueError, EOFError, SQLAlchemyError, Unavailable, GetPassWarning):
        parser.exit(1, "No se pudo registrar el manifiesto sintético.\n")
    if version is None:
        parser.exit(1, "Registro denegado.\n")
    print(version)


if __name__ == "__main__":
    main()
