from dataclasses import asdict
from hashlib import sha256
from typing import Any
from uuid import UUID, uuid4

from sqlalchemy import Connection, text
from sqlalchemy.engine import RowMapping

from themis.dike.audit import record
from themis.hermes.catalog import SOURCE_CODE, SOURCE_NAME, manifest, manifest_digest, validate


def sources(db: Connection) -> list[dict[str, Any]]:
    versions = [
        dict(row)
        for row in db.execute(
            text("""
            SELECT version, reference_date, manifest_sha256
            FROM atlas.hermes_manifest_versions ORDER BY sequence
        """)
        ).mappings()
    ]
    return [
        {
            **row,
            "name": SOURCE_NAME,
            "license_status": "synthetic",
            "provenance": "0003_synthetic_directory",
            "generator_version": "0003",
            "versions": versions,
        }
        for row in db.execute(
            text("""
            SELECT id, code, registered_at FROM atlas.hermes_sources ORDER BY code
        """)
        ).mappings()
    ]


def register(db: Connection, code: str, actor: UUID, request: UUID) -> dict[str, Any] | None:
    if code != SOURCE_CODE:
        record(db, request, "source.create", "denied", actor=actor, role="data_admin")
        return None
    db.execute(
        text("""
        INSERT INTO atlas.hermes_sources (id, code) VALUES (:id,:code)
        ON CONFLICT (code) DO NOTHING
    """),
        {"id": uuid4(), "code": code},
    )
    source = sources(db)[0]
    record(
        db,
        request,
        "source.create",
        "success",
        actor=actor,
        role="data_admin",
        target_type="source",
        target=source["id"],
    )
    return source


def ingest(
    db: Connection,
    source: UUID,
    version: str,
    dry_run: bool,
    data: bytes,
    actor: UUID,
    request: UUID,
) -> tuple[int, RowMapping | None]:
    source_exists = db.execute(
        text("SELECT 1 FROM atlas.hermes_sources WHERE id=:id"), {"id": source}
    ).scalar_one_or_none()
    revision = (
        db.execute(
            text("""
        SELECT sequence, reference_date, manifest_sha256
        FROM atlas.hermes_manifest_versions WHERE version=:version
    """),
            {"version": version},
        )
        .mappings()
        .one_or_none()
    )
    if source_exists is None or revision is None:
        record(db, request, "import.reject", "denied", actor=actor, role="data_admin")
        return 422, None

    digest = sha256(data).hexdigest()
    expected = manifest(db, revision["reference_date"])
    if manifest_digest(expected) != revision["manifest_sha256"]:
        record(db, request, "import.reject", "failure", actor=actor, role="data_admin")
        return 503, None
    result = validate(data, expected)
    if not dry_run and result.accepted:
        db.execute(
            text("SELECT pg_advisory_xact_lock(hashtextextended(:key, 0))"),
            {"key": f"hermes:{source}"},
        )
        previous = (
            db.execute(
                text("""
            SELECT i.*, m.sequence FROM atlas.hermes_imports i
            JOIN atlas.hermes_manifest_versions m ON m.version=i.source_version
            WHERE i.source_id=:source AND i.status='committed'
            ORDER BY m.sequence DESC LIMIT 1
        """),
                {"source": source},
            )
            .mappings()
            .one_or_none()
        )
        replay = (
            db.execute(
                text("""
            SELECT * FROM atlas.hermes_imports
            WHERE source_id=:source AND source_version=:version AND status='committed'
              AND file_sha256=:digest
        """),
                {"source": source, "version": version, "digest": digest},
            )
            .mappings()
            .one_or_none()
        )
        if replay is not None:
            record(
                db,
                request,
                "import.commit",
                "success",
                actor=actor,
                role="data_admin",
                target_type="import",
                target=replay["id"],
            )
            return 200, replay
        if previous and previous["sequence"] >= revision["sequence"]:
            # Persist the rejected attempt and its correlation, without changing the directory.
            status = "rejected"
            http_status = 409
        else:
            status = "committed"
            http_status = 201
    else:
        status = "previewed" if dry_run and result.structurally_valid else "rejected"
        http_status = 201 if status == "previewed" else 422

    batch = uuid4()
    summary = (
        db.execute(
            text("""
        INSERT INTO atlas.hermes_imports
          (id,source_id,source_version,file_sha256,dry_run,status,
           rows_total,rows_ok,rows_rejected,imported_by)
        VALUES (:id,:source,:version,:digest,:dry_run,:status,:total,:valid,:invalid,:actor)
        RETURNING *
    """),
            {
                "id": batch,
                "source": source,
                "version": version,
                "digest": digest,
                "dry_run": dry_run,
                "status": status,
                "total": result.total,
                "valid": len(result.accepted),
                "invalid": result.total - len(result.accepted),
                "actor": actor,
            },
        )
        .mappings()
        .one()
    )
    if result.errors:
        db.execute(
            text("""
            INSERT INTO atlas.hermes_row_errors (import_id,row_number,field,error_code)
            VALUES (:batch,:row_number,:field,:error_code)
        """),
            [{"batch": batch, **asdict(error)} for error in result.errors],
        )
    if status == "committed":
        db.execute(
            text("SELECT atlas.hermes_publish(:batch, CAST(:numbers AS integer[]))"),
            {"batch": batch, "numbers": result.accepted},
        )
    if status == "rejected":
        record(
            db,
            request,
            "import.reject",
            "denied",
            actor=actor,
            role="data_admin",
            target_type="import",
            target=batch,
        )
    else:
        record(
            db,
            request,
            "import.dry_run" if dry_run else "import.commit",
            "success",
            actor=actor,
            role="data_admin",
            target_type="import",
            target=batch,
        )
    return http_status, summary
