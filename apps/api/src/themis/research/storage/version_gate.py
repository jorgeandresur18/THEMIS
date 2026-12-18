"""Read-only anchor check for the privileged scientific startup operation."""

from __future__ import annotations

from collections.abc import Mapping, Sequence

from sqlalchemy import Connection, Engine, text
from sqlalchemy.exc import SQLAlchemyError

from ..domain.inventory import Artifact, retired_scientific_codes
from ..domain.schema import SCHEMA_REVISION
from ..lifecycle.anchors import StoredVersion, verify_anchors

__all__ = [
    "AUTHORIZED_EXTENSIONS",
    "SCHEMA_REVISION",
    "verify_database_identity",
    "verify_extensions",
    "verify_schema_revision",
    "verify_version_gate",
]
_INVENTORY = text("""
    SELECT v.code AS key, v.algorithm, v.fingerprint, v.canonical_payload,
           a.algorithm = v.algorithm AND a.fingerprint = v.fingerprint
             AND v.approved_at IS NOT NULL AND v.lifecycle IN ('approved', 'retired') AS anchored,
           v.kind, v.dictionary_code, v.catalog_code, v.lifecycle,
           ARRAY(SELECT c.consent_code::text FROM instrument.version_consents c
                 WHERE c.version_code = v.code ORDER BY c.consent_code) AS consents
    FROM instrument.versions AS v
    LEFT JOIN ops.version_anchors AS a ON a.version_code = v.code
    WHERE v.approved_at IS NOT NULL OR a.version_code IS NOT NULL
    UNION ALL
    SELECT 'algorithm:' || f.code, f.code, f.fingerprint, f.canonical_payload,
           true, 'algorithm', NULL, NULL, NULL, ARRAY[]::text[]
    FROM instrument.fingerprint_algorithms AS f
""")


def verify_database_identity(connection: Connection, role: str) -> None:
    identity = connection.execute(
        text("""
        SELECT current_database(), session_user,
               current_setting('server_version_num')::integer / 10000,
               pg_get_userbyid(datdba)
        FROM pg_database WHERE datname = current_database()
    """)
    ).one()
    if tuple(identity) != ("themis_research_test", role, 17, "research_owner"):
        raise ValueError("Identidad del clúster científico incompatible")


def verify_schema_revision(connection: Connection) -> None:
    revisions = connection.execute(text("SELECT version_num FROM ops.alembic_version"))
    if revisions.scalars().all() != [SCHEMA_REVISION]:
        raise ValueError("Revisión científica incompatible")


# AC-10 (R0/S0 precision): only the procedural language that initdb preinstalls is allowed.
AUTHORIZED_EXTENSIONS = (("plpgsql", "pg_catalog"),)
_EXTENSIONS = text("""
    SELECT e.extname::text, n.nspname::text
    FROM pg_extension AS e JOIN pg_namespace AS n ON n.oid = e.extnamespace
    ORDER BY 1, 2
""")


def verify_extensions(connection: Connection) -> None:
    """Refuse to open if the database has any extension besides preinstalled plpgsql.

    Checked only when the gate runs: an extension created by a privileged role after a
    successful gate is detected at the next startup, not while the service is running.
    """
    if tuple(tuple(row) for row in connection.execute(_EXTENSIONS)) != AUTHORIZED_EXTENSIONS:
        raise ValueError("Extensiones no autorizadas en el clúster científico")


def verify_version_gate(
    engine: Engine, expected: Mapping[str, tuple[str, str]], artifacts: Sequence[Artifact]
) -> None:
    """Refuse unknown/missing versions or an anchor mismatch; never start the service."""
    try:
        with engine.connect().execution_options(isolation_level="REPEATABLE READ") as connection:
            with connection.begin():
                connection.exec_driver_sql("SET TRANSACTION READ ONLY")
                verify_database_identity(connection, "research_migrator")
                verify_schema_revision(connection)
                verify_extensions(connection)
                pinned = {artifact.key: artifact for artifact in artifacts}
                stored = {}
                for row in connection.execute(_INVENTORY):
                    artifact = pinned.get(row.key)
                    if not row.anchored or row.key in stored or artifact is None:
                        raise ValueError("Anclaje interno no verificable")
                    expected_state = (
                        None
                        if artifact.kind == "algorithm"
                        else "retired"
                        if artifact.retired
                        else "approved"
                    )
                    if (row.kind, row.dictionary_code, row.catalog_code, row.lifecycle) != (
                        artifact.kind,
                        artifact.dictionary,
                        artifact.catalog,
                        expected_state,
                    ) or tuple(row.consents) != tuple(sorted(artifact.consents)):
                        raise ValueError("Referencias o ciclo de vida del inventario incompatibles")
                    stored[row.key] = StoredVersion(
                        row.algorithm, row.fingerprint, row.canonical_payload
                    )
                verify_anchors(expected, stored)
                codes = connection.execute(
                    text("""
                    SELECT variable, code, retired_in_version FROM instrument.retired_codes
                """)
                )
                if {tuple(row) for row in codes} != set(retired_scientific_codes()):
                    raise ValueError("Códigos retirados incompatibles")
    except SQLAlchemyError:
        raise ValueError("No se pudo verificar el catálogo científico") from None
