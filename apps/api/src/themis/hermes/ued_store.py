"""PostgreSQL storage of the synthetic UED (HER-09; ADR-0028 D28-01, accepted for R0/S0).

Persists a built :class:`CatalogRelease` in one transaction of the caller, as the dedicated
login ``themis_ued_importer`` of a disposable domain A profile (migration ``0012``). Source
releases are immutable and reused when their content is identical, so importing the same
delivery again changes nothing (AC28-02). Before returning, the release is rebuilt from the
stored claims and compared byte for byte with its manifest; any difference refuses the whole
transaction. Only codes and counts leave this module; no value is logged. Never imported by the
``api`` process, ``web`` or ``themis.research`` (AC28-36).
"""

from __future__ import annotations

import json
from collections import defaultdict
from collections.abc import Mapping
from hashlib import sha256

from sqlalchemy import Connection, RowMapping, text
from sqlalchemy.exc import DBAPIError

from themis.hermes.ued.canonical import (
    CanonicalRecord,
    Establishment,
    EstablishmentKind,
    OrganizationClass,
    RegistryStatus,
)
from themis.hermes.ued.normalize import normalize_name
from themis.hermes.ued.pipeline import (
    CatalogRelease,
    ImportRejected,
    JSONValue,
    PrecedenceSet,
    PreviousRelease,
    SourceSummary,
    check_release,
    views,
)
from themis.hermes.ued.release import MANIFEST, dumps, fingerprint, lines

NAMES = ("legal_name", "trade_name", "former_names")


class StoreRefused(Exception):
    """Closed refusal code of the store; never carries a value."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def record_claims(record: CanonicalRecord) -> dict[str, JSONValue]:
    """Every stated field of one canonical record, as stored claims."""
    values: dict[str, JSONValue] = {
        "organization_class": record.organization_class.value,
        "legal_name": record.legal_name,
        "trade_name": record.trade_name,
        "former_names": list(record.former_names) or None,
        "source_nature_code": record.source_nature_code,
        "activity_code": record.activity_code,
        "activity_scheme": record.activity_scheme,
        "registry_status": record.registry_status.value,
        "registry_province": record.registry_province,
        "establishments": [
            {
                "canton": site.canton,
                "code": site.code,
                "kind": site.kind.value,
                "province": site.province,
                "status": site.status.value,
            }
            for site in record.establishments
        ]
        or None,
    }
    return {key: value for key, value in values.items() if value is not None}


def _record(identifier: str, claims: Mapping[str, JSONValue]) -> CanonicalRecord:
    return CanonicalRecord(
        id=identifier,
        organization_class=OrganizationClass(claims["organization_class"]),
        legal_name=claims["legal_name"],
        registry_status=RegistryStatus(claims["registry_status"]),
        trade_name=claims.get("trade_name"),
        former_names=tuple(claims.get("former_names") or ()),
        source_nature_code=claims.get("source_nature_code"),
        activity_code=claims.get("activity_code"),
        activity_scheme=claims.get("activity_scheme"),
        registry_province=claims.get("registry_province"),
        establishments=tuple(
            Establishment(
                code=site["code"],
                kind=EstablishmentKind(site["kind"]),
                status=RegistryStatus(site["status"]),
                province=site["province"],
                canton=site["canton"],
            )
            for site in claims.get("establishments") or ()
        ),
    )


def records_fingerprint(records: Mapping[str, CanonicalRecord]) -> str:
    content = [[identifier, record_claims(records[identifier])] for identifier in sorted(records)]
    return sha256(dumps(content)).hexdigest()


def _norm(attribute: str, value: JSONValue) -> str | None:
    if attribute in ("legal_name", "trade_name"):
        return json.dumps(normalize_name(value), ensure_ascii=False)
    if attribute == "former_names":
        return json.dumps([normalize_name(name) for name in value], ensure_ascii=False)
    return None


def _source(db: Connection, summary: SourceSummary) -> None:
    descriptor = summary.descriptor
    row = {
        "code": descriptor.source_code,
        "institution": descriptor.institution,
        "dataset": descriptor.dataset,
        "terms": descriptor.terms_reference,
        "verified": descriptor.terms_verified_on,
    }
    db.execute(
        text("""
        INSERT INTO atlas.ued_sources
            (code, institution, dataset, license_status, terms_reference, terms_verified_on)
        VALUES (:code, :institution, :dataset, 'synthetic', :terms, :verified)
        ON CONFLICT (code) DO NOTHING
    """),
        row,
    )
    stored = (
        db.execute(
            text("""
            SELECT institution, dataset, license_status, terms_reference, terms_verified_on
            FROM atlas.ued_sources WHERE code = :code
        """),
            row,
        )
        .mappings()
        .one()
    )
    if stored["license_status"] != "synthetic":
        raise StoreRefused("source_revoked")
    if (
        stored["institution"],
        stored["dataset"],
        stored["terms_reference"],
        stored["terms_verified_on"],
    ) != (row["institution"], row["dataset"], row["terms"], row["verified"]):
        raise StoreRefused("source_changed")


def _organization_ids(db: Connection, identifiers: list[str]) -> dict[str, int]:
    db.execute(
        text("""
        INSERT INTO atlas.ued_organizations (id_kind, identifier)
        SELECT 'synthetic', item FROM unnest(CAST(:ids AS text[])) AS item
        ON CONFLICT (id_kind, identifier) DO NOTHING
    """),
        {"ids": identifiers},
    )
    rows = db.execute(
        text("""
        SELECT identifier, id FROM atlas.ued_organizations
        WHERE id_kind = 'synthetic' AND identifier = ANY(CAST(:ids AS text[]))
    """),
        {"ids": identifiers},
    )
    return {identifier: key for identifier, key in rows}


def _source_release(
    db: Connection, summary: SourceSummary, records: Mapping[str, CanonicalRecord]
) -> int:
    descriptor = summary.descriptor
    contract = descriptor.contract
    key = {
        "source": descriptor.source_code,
        "input": summary.input_sha256,
        "contract": contract.fingerprint(),
        "records": records_fingerprint(records),
    }
    existing = db.execute(
        text("""
        SELECT id FROM atlas.ued_source_releases
        WHERE source_code = :source AND input_sha256 = :input
          AND contract_sha256 = :contract AND records_sha256 = :records
    """),
        key,
    ).scalar()
    if existing is not None:
        return int(existing)  # same delivery, same content: nothing changes (AC28-02)
    release_id = int(
        db.execute(
            text("""
            INSERT INTO atlas.ued_source_releases
                (source_code, mode, origin, published_version, obtained_on, input_sha256,
                 contract_version, contract_sha256, minimized, records_sha256, rows_read,
                 rows_admitted)
            VALUES (:source, :mode, :origin, :version, :obtained, :input, :contract_version,
                    :contract, :minimized, :records, :rows_read, :rows_admitted)
            RETURNING id
        """),
            {
                **key,
                "mode": descriptor.mode.value,
                "origin": descriptor.origin,
                "version": summary.published_version,
                "obtained": summary.obtained_on,
                "contract_version": contract.version,
                "minimized": contract.minimized,
                "rows_read": summary.rows_read,
                "rows_admitted": summary.rows_admitted,
            },
        ).scalar_one()
    )
    if summary.rejections:
        db.execute(
            text("""
            INSERT INTO atlas.ued_rejection_counts (source_release_id, reason, rows)
            VALUES (:release, :reason, :rows)
        """),
            [
                {"release": release_id, "reason": reason, "rows": rows}
                for reason, rows in summary.rejections.items()
            ],
        )
    ids = _organization_ids(db, sorted(records))
    sites = [
        {"organization": ids[identifier], "code": site.code}
        for identifier, record in records.items()
        for site in record.establishments
    ]
    if sites:
        db.execute(
            text("""
            INSERT INTO atlas.ued_establishments (organization_id, code)
            VALUES (:organization, :code) ON CONFLICT DO NOTHING
        """),
            sites,
        )
    claims = [
        {
            "release": release_id,
            "organization": ids[identifier],
            "attribute": attribute,
            "value": json.dumps(value, ensure_ascii=False, sort_keys=True),
            "norm": _norm(attribute, value),
        }
        for identifier, record in records.items()
        for attribute, value in record_claims(record).items()
    ]
    db.execute(
        text("""
        INSERT INTO atlas.ued_claims
            (source_release_id, organization_id, attribute, value, value_norm)
        VALUES (:release, :organization, :attribute, CAST(:value AS jsonb),
                CAST(:norm AS jsonb))
    """),
        claims,
    )
    return release_id


def persist(db: Connection, release: CatalogRelease, files: Mapping[str, bytes]) -> str:
    """Store one catalogue release in the caller's transaction; idempotent for the same release.

    Raises :class:`StoreRefused` with a closed code; the caller must roll back. The release rules
    (precedence coverage, classification and coherence of the views) are applied again before
    anything is written, so a release not built by the pipeline cannot skip them (V-03).
    """
    failure: str | None = None
    try:
        check_release(release)
    except ImportRejected as error:
        failure = error.code
    if failure is not None:
        raise StoreRefused(f"release_{failure}")
    digest = fingerprint(dict(files))
    stored = db.execute(
        text("SELECT fingerprint FROM atlas.ued_catalog_releases WHERE code = :code"),
        {"code": release.code},
    ).scalar()
    if stored is not None:
        if stored != digest:
            raise StoreRefused("catalog_exists")
        return digest
    precedence = release.precedence
    db.execute(
        text("""
        INSERT INTO atlas.ued_precedence_sets (version, rule)
        VALUES (:version, CAST(:rule AS jsonb))
        ON CONFLICT (version) DO NOTHING
    """),
        {"version": precedence.version, "rule": json.dumps(precedence.as_json())},
    )
    rule = db.execute(
        text("SELECT rule FROM atlas.ued_precedence_sets WHERE version = :version"),
        {"version": precedence.version},
    ).scalar_one()
    if rule != precedence.as_json():
        raise StoreRefused("precedence_changed")
    if release.previous is not None:
        previous = db.execute(
            text("SELECT fingerprint FROM atlas.ued_catalog_releases WHERE code = :code"),
            {"code": release.previous.code},
        ).scalar()
        if previous != release.previous.fingerprint:
            raise StoreRefused("previous_missing")
    release_ids: list[int] = []
    for summary in release.sources:
        _source(db, summary)
        release_ids.append(
            _source_release(db, summary, release.records[summary.descriptor.source_code])
        )
    db.execute(
        text("""
        INSERT INTO atlas.ued_catalog_releases
            (code, fingerprint, manifest, precedence_version, previous_code, organizations, claims)
        VALUES (:code, :fingerprint, :manifest, :precedence, :previous, :organizations, :claims)
    """),
        {
            "code": release.code,
            "fingerprint": digest,
            "manifest": files[MANIFEST],
            "precedence": precedence.version,
            "previous": release.previous.code if release.previous else None,
            "organizations": len(release.organizations),
            "claims": len(release.claims),
        },
    )
    db.execute(
        text("""
        INSERT INTO atlas.ued_catalog_sources (catalog_code, source_release_id)
        VALUES (:code, :release)
    """),
        [{"code": release.code, "release": key} for key in release_ids],
    )
    if release.carried:
        carried = _organization_ids(db, list(release.carried))
        db.execute(
            text("""
            INSERT INTO atlas.ued_catalog_carried (catalog_code, organization_id)
            VALUES (:code, :organization)
        """),
            [{"code": release.code, "organization": carried[item]} for item in release.carried],
        )
    if verify_stored(db, release.code) != digest:
        raise StoreRefused("rebuild_mismatch")
    return digest


def _catalog(db: Connection, code: str) -> RowMapping:
    row = (
        db.execute(
            text("""
            SELECT c.code, c.fingerprint, c.manifest, c.previous_code, p.version, p.rule
            FROM atlas.ued_catalog_releases c
            JOIN atlas.ued_precedence_sets p ON p.version = c.precedence_version
            WHERE c.code = :code
        """),
            {"code": code},
        )
        .mappings()
        .one_or_none()
    )
    if row is None:
        raise StoreRefused("catalog_missing")
    return row


def rebuild(
    db: Connection, code: str
) -> tuple[tuple[dict[str, JSONValue], ...], tuple[dict[str, JSONValue], ...]]:
    """Organisation views and claims of a stored release, rebuilt from its stored claims."""
    catalog = _catalog(db, code)
    stated: dict[str, dict[str, dict[str, JSONValue]]] = defaultdict(lambda: defaultdict(dict))
    rows = db.execute(
        text("""
        SELECT r.source_code, o.identifier, c.attribute, c.value
        FROM atlas.ued_catalog_sources s
        JOIN atlas.ued_source_releases r ON r.id = s.source_release_id
        JOIN atlas.ued_claims c ON c.source_release_id = r.id
        JOIN atlas.ued_organizations o ON o.id = c.organization_id
        WHERE s.catalog_code = :code
    """),
        {"code": code},
    )
    for source, identifier, attribute, value in rows:
        stated[source][identifier][attribute] = value
    records = {
        source: {identifier: _record(identifier, claims) for identifier, claims in items.items()}
        for source, items in stated.items()
    }
    carried = sorted(
        db.execute(
            text("""
            SELECT o.identifier FROM atlas.ued_catalog_carried k
            JOIN atlas.ued_organizations o ON o.id = k.organization_id
            WHERE k.catalog_code = :code
        """),
            {"code": code},
        ).scalars()
    )
    previous: PreviousRelease | None = None
    if catalog["previous_code"] is not None:
        prior = _catalog(db, catalog["previous_code"])
        organizations, _ = rebuild(db, catalog["previous_code"])
        previous = PreviousRelease(prior["code"], prior["fingerprint"], organizations)
    precedence = PrecedenceSet.from_json(catalog["version"], catalog["rule"])
    return views(records, precedence, previous, carried)


def verify_stored(db: Connection, code: str) -> str:
    """Rebuild a stored release and check its data files against the stored manifest."""
    catalog = _catalog(db, code)
    manifest = json.loads(bytes(catalog["manifest"]))
    organizations, claims = rebuild(db, code)
    rebuilt = {
        "organizations.jsonl": sha256(lines(organizations)).hexdigest(),
        "claims.jsonl": sha256(lines(claims)).hexdigest(),
    }
    if (
        rebuilt != manifest["files"]
        or sha256(bytes(catalog["manifest"])).hexdigest() != (catalog["fingerprint"])
    ):
        raise StoreRefused("rebuild_mismatch")
    return str(catalog["fingerprint"])


def previous_from_store(db: Connection, code: str) -> PreviousRelease:
    organizations, _ = rebuild(db, code)
    return PreviousRelease(code, verify_stored(db, code), organizations)


def revoke(db: Connection, source_code: str) -> None:
    """Suspend new imports of a source; released versions stay as D-24 decides (AC28-41)."""
    changed = db.execute(
        text("""
        UPDATE atlas.ued_sources SET license_status = 'revoked', revoked_at = clock_timestamp()
        WHERE code = :code AND license_status = 'synthetic'
    """),
        {"code": source_code},
    ).rowcount
    if changed != 1:
        raise StoreRefused("not_revocable")


def refused_by_database(error: DBAPIError) -> str:
    """Closed code of a database refusal raised by the directory triggers, without values."""
    diag = getattr(error.orig, "diag", None)
    message = getattr(diag, "message_primary", None)
    known = ("ued_immutable", "ued_source_revoked", "ued_sealed")
    return message if message in known else "database_error"
