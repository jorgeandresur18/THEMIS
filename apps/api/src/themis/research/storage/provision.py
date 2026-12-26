"""Provision the pinned inventory using separate operator and approver identities."""

from __future__ import annotations

from collections.abc import Sequence

from sqlalchemy import Connection, Engine, text

from ..domain.inventory import Artifact, retired_codes_for
from ..domain.profile import SYNTHETIC, DatasetProfile


def provision_inventory(
    inspection: Engine,
    operator: Engine,
    approver: Engine,
    artifacts: Sequence[Artifact],
    profile: DatasetProfile = SYNTHETIC,
) -> None:
    # Serialize provisioners; each action must commit as its own role. An interrupted run
    # can continue only from rows that still match the pinned inventory.
    with inspection.begin() as reader:
        reader.execute(text("SELECT pg_advisory_xact_lock(40022)"))
        for artifact in artifacts:
            if artifact.kind == "algorithm":
                existing = reader.execute(
                    text("""
                    SELECT fingerprint, canonical_payload
                    FROM instrument.fingerprint_algorithms WHERE code = :code
                """),
                    {"code": artifact.code},
                ).one_or_none()
                if existing is None:
                    _operate(
                        operator,
                        """
                        SELECT instrument.register_algorithm(
                            :code, :payload, :fingerprint
                        )
                    """,
                        code=artifact.code,
                        payload=artifact.payload,
                        fingerprint=artifact.digest,
                    )
                elif tuple(existing) != (artifact.digest, artifact.payload):
                    raise ValueError("Algoritmo persistido incompatible")
                continue

            row = reader.execute(
                text("""
                SELECT kind, algorithm, fingerprint, canonical_payload, dictionary_code,
                       catalog_code, lifecycle, approved_at IS NOT NULL AS was_approved
                  FROM instrument.versions WHERE code = :code
            """),
                {"code": artifact.code},
            ).one_or_none()
            state = "draft"
            if row is None:
                _operate(
                    operator,
                    """
                    SELECT instrument.register_version(
                        :code, :kind, :algorithm, :payload, :fingerprint, :dictionary,
                        :catalog, CAST(:consents AS instrument.synthetic_code[])
                    )
                """,
                    code=artifact.code,
                    kind=artifact.kind,
                    algorithm=artifact.algorithm,
                    payload=artifact.payload,
                    fingerprint=artifact.digest,
                    dictionary=artifact.dictionary,
                    catalog=artifact.catalog,
                    consents=list(artifact.consents),
                )
            else:
                links = (
                    reader.execute(
                        text("""
                    SELECT consent_code FROM instrument.version_consents WHERE version_code = :code
                """),
                        {"code": artifact.code},
                    )
                    .scalars()
                    .all()
                )
                if tuple(row)[:6] != (
                    artifact.kind,
                    artifact.algorithm,
                    artifact.digest,
                    artifact.payload,
                    artifact.dictionary,
                    artifact.catalog,
                ) or set(links) != set(artifact.consents):
                    raise ValueError("Versión persistida incompatible")
                state = row.lifecycle
                if state == "retired" and (not artifact.retired or not row.was_approved):
                    raise ValueError("Estado de versión incompatible")
            if not artifact.retired and artifact.kind == "instrument":
                # The codes reference the current draft, so approval checks they are not reused.
                _provision_retired_codes(reader, approver, profile)
            if state == "draft":
                _operate(approver, "SELECT instrument.approve_version(:code)", code=artifact.code)
            if artifact.retired and state != "retired":
                _operate(approver, "SELECT instrument.retire_version(:code)", code=artifact.code)


def _provision_retired_codes(reader: Connection, approver: Engine, profile: DatasetProfile) -> None:
    # The historical version has been approved and retired, and the current version is
    # registered, before activating these codes.
    existing = {
        tuple(row)
        for row in reader.execute(
            text("SELECT variable, code, retired_in_version FROM instrument.retired_codes")
        )
    }
    expected = set(retired_codes_for(profile))
    if not existing <= expected:
        raise ValueError("Inventario de códigos retirados incompatible")
    for variable, code, version in sorted(expected - existing):
        _operate(
            approver,
            "SELECT instrument.register_retired_code(:variable, :code, :version)",
            variable=variable,
            code=code,
            version=version,
        )


def _operate(engine: Engine, statement: str, **parameters: object) -> None:
    with engine.begin() as connection:
        connection.execute(text(statement), parameters)
