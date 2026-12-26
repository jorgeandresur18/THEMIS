"""One-shot provisioning, startup gate and application-role smoke check.

RESEARCH_STARTUP_MODE states the dataset profile (ADR-0033): ``synthetic_test`` (R0/S0),
``real_check`` (disposable verification of the real profile) or ``real_r1`` (real cluster). Each
profile connects to its own database, provisions its own inventory and checks its own anchors.
"""

from __future__ import annotations

import argparse
import os
from contextlib import ExitStack
from pathlib import Path

from sqlalchemy import URL, Engine, create_engine
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.pool import NullPool

from ..domain.profile import SYNTHETIC, DatasetProfile, profile_for_mode
from ..lifecycle.inventory_manifest import load_inventory_manifest
from .postgres import PostgresSubmissionStorage, ResearchStorageError
from .provision import provision_inventory
from .version_gate import verify_database_identity, verify_schema_revision, verify_version_gate


def _engine(role: str, profile: DatasetProfile = SYNTHETIC) -> Engine:
    return create_engine(
        URL.create(
            "postgresql+psycopg",
            username=f"research_{role}",
            password=os.environ[f"RESEARCH_DB_{role.upper()}_PASSWORD"],
            host="research-db",
            database=profile.database,
        ),
        hide_parameters=True,
        poolclass=NullPool,
        isolation_level="READ COMMITTED",
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("operation", choices=("provision", "gate", "storage-ready"))
    parser.add_argument("--anchors", type=Path, default=Path("/research/anchors.json"))
    # Test-only second instrument: definition and independent anchors (both required).
    parser.add_argument("--test-anchors", type=Path)
    parser.add_argument("--test-inventory", type=Path)
    args = parser.parse_args()
    profile = profile_for_mode(os.environ.get("RESEARCH_STARTUP_MODE"))
    if profile is None:
        parser.exit(1, "Perfil científico no autorizado\n")
    try:
        with ExitStack() as stack:
            if args.operation == "storage-ready":
                engine = _engine("app", profile)
                stack.callback(engine.dispose)
                with engine.begin() as connection:
                    verify_database_identity(connection, "research_app", profile)
                storage = PostgresSubmissionStorage(engine, profile)
                probe = f"{profile.code_prefix}NO-CAMPAIGN-readiness"
                if storage.record_event(probe, "", "CNT-02") != "not_open":
                    raise ValueError("El almacenamiento científico no respondió como se esperaba")
                return
            expected, artifacts = load_inventory_manifest(
                args.anchors,
                test_anchors=args.test_anchors,
                test_inventory=args.test_inventory,
                profile=profile,
            )
            reader = _engine("migrator", profile)
            stack.callback(reader.dispose)
            if args.operation == "provision":
                if args.test_anchors is not None:
                    raise ValueError("El aprovisionamiento solo registra el inventario científico")
                with reader.begin() as connection:
                    verify_database_identity(connection, "research_migrator", profile)
                    verify_schema_revision(connection)
                operator, approver = _engine("operator", profile), _engine("approver", profile)
                stack.callback(operator.dispose)
                stack.callback(approver.dispose)
                provision_inventory(reader, operator, approver, artifacts, profile)
            verify_version_gate(reader, expected, artifacts, profile)
    except (KeyError, ValueError, SQLAlchemyError, ResearchStorageError):
        parser.exit(1, "Apertura científica detenida: operación no verificada\n")


if __name__ == "__main__":
    main()
