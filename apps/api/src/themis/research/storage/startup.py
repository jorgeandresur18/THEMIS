"""One-shot provisioning, startup gate and application-role smoke check."""

from __future__ import annotations

import argparse
import os
from contextlib import ExitStack
from pathlib import Path

from sqlalchemy import URL, Engine, create_engine
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.pool import NullPool

from ..lifecycle.inventory_manifest import load_inventory_manifest
from .postgres import PostgresSubmissionStorage, ResearchStorageError
from .provision import provision_inventory
from .version_gate import verify_database_identity, verify_schema_revision, verify_version_gate


def _engine(role: str) -> Engine:
    return create_engine(
        URL.create(
            "postgresql+psycopg",
            username=f"research_{role}",
            password=os.environ[f"RESEARCH_DB_{role.upper()}_PASSWORD"],
            host="research-db",
            database="themis_research_test",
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
    if os.environ.get("RESEARCH_STARTUP_MODE") != "synthetic_test":
        parser.exit(1, "Perfil científico desechable no autorizado\n")
    try:
        with ExitStack() as stack:
            if args.operation == "storage-ready":
                engine = _engine("app")
                stack.callback(engine.dispose)
                with engine.begin() as connection:
                    verify_database_identity(connection, "research_app")
                storage = PostgresSubmissionStorage(engine)
                if storage.record_event("SYN-NO-CAMPAIGN-readiness", "", "CNT-02") != "not_open":
                    raise ValueError("El almacenamiento científico no respondió como se esperaba")
                return
            expected, artifacts = load_inventory_manifest(
                args.anchors, test_anchors=args.test_anchors, test_inventory=args.test_inventory
            )
            reader = _engine("migrator")
            stack.callback(reader.dispose)
            if args.operation == "provision":
                if args.test_anchors is not None:
                    raise ValueError("El aprovisionamiento solo registra el inventario científico")
                with reader.begin() as connection:
                    verify_database_identity(connection, "research_migrator")
                    verify_schema_revision(connection)
                operator, approver = _engine("operator"), _engine("approver")
                stack.callback(operator.dispose)
                stack.callback(approver.dispose)
                provision_inventory(reader, operator, approver, artifacts)
            verify_version_gate(reader, expected, artifacts)
    except (KeyError, ValueError, SQLAlchemyError, ResearchStorageError):
        parser.exit(1, "Apertura científica detenida: operación no verificada\n")


if __name__ == "__main__":
    main()
