"""Internal DIK-08 service. The database never supplies a module to import."""

from collections.abc import Iterator, Mapping
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import date, datetime
from hashlib import sha256
from typing import Literal, cast
from uuid import UUID

from sqlalchemy import Connection, Engine, text

from themis.dike.lifecycle.database import checkpoint, exact
from themis.dike.lifecycle.journal import Store, Unavailable
from themis.dike.rules.manifests import PolicyManifest, RuleManifest, canonical, verified
from themis.dike.rules.temporal import validate_cutoff

Change = Literal["review", "activate", "retire"]
SelectionStatus = Literal["selected", "rule_not_available", "dependency_not_available"]


@dataclass(frozen=True)
class Selection:
    status: SelectionStatus
    generation: int
    rule_id: UUID | None = None
    rule: RuleManifest | None = None
    policy: PolicyManifest | None = None


CATALOG = "(SELECT jsonb_object_agg(scope,manifest_digest) FROM atlas.evidence_catalog)"


@contextmanager
def administration(engine: Engine, store: Store) -> Iterator[Connection]:
    with store.lock(exclusive=False):
        journal = store.read()
        with engine.begin() as db:
            if journal.phase != "open" or checkpoint(db) != exact(journal):
                raise Unavailable
            yield db


def policy_available(policy: PolicyManifest, catalog: Mapping[str, str]) -> bool:
    return bool(policy.catalog) and all(
        catalog.get(ref) == digest for ref, digest in policy.catalog.items()
    )


def logic_available(rule: RuleManifest, artifacts: Mapping[str, bytes]) -> bool:
    if rule.logic is None:
        return False
    items = [*rule.dependencies.items(), (rule.logic.ref, rule.logic.sha256)]
    return all(
        ref in artifacts and sha256(artifacts[ref]).hexdigest() == digest for ref, digest in items
    )


def register(
    db: Connection, session_digest: bytes, manifest: RuleManifest | PolicyManifest
) -> UUID | None:
    payload = canonical(manifest)
    # Re-validate the serialized form, including mutable collections in otherwise frozen models.
    verified(payload, sha256(payload).digest())
    if isinstance(manifest, PolicyManifest):
        catalog = db.execute(text(f"SELECT {CATALOG}")).scalar_one()
        if not policy_available(manifest, catalog):
            return cast(
                UUID | None,
                db.execute(
                    text("SELECT atlas.rule_register(:session,NULL)"), {"session": session_digest}
                ).scalar_one(),
            )
    return cast(
        UUID | None,
        db.execute(
            text("SELECT atlas.rule_register(:session,:manifest)"),
            {"session": session_digest, "manifest": payload},
        ).scalar_one(),
    )


def change(
    db: Connection,
    session_digest: bytes,
    version_id: UUID,
    action: Change,
    expected_digest: bytes,
    artifacts: Mapping[str, bytes],
) -> bool:
    accepted_digest: bytes | None = expected_digest
    if action != "retire":
        row = db.execute(
            text(f"""
            SELECT manifest,manifest_sha256,{CATALOG} AS catalog
            FROM (
                SELECT manifest,manifest_sha256 FROM atlas.legal_rule_versions WHERE id=:id
                UNION ALL
                SELECT manifest,manifest_sha256 FROM atlas.evidence_policy_versions WHERE id=:id
            ) versions
        """),
            {"id": version_id},
        ).one_or_none()
        try:
            if row is None or row.manifest_sha256 != expected_digest:
                raise ValueError("Manifest not available")
            manifest = verified(row.manifest, expected_digest)
            available = (
                policy_available(manifest, row.catalog)
                if isinstance(manifest, PolicyManifest)
                else logic_available(manifest, artifacts)
            )
            if not available:
                raise ValueError("Dependencies not available")
        except ValueError:
            accepted_digest = None
    return bool(
        db.execute(
            text("SELECT atlas.rule_change(:session,:id,:action,:digest)"),
            {
                "session": session_digest,
                "id": version_id,
                "action": action,
                "digest": accepted_digest,
            },
        ).scalar_one()
    )


def select(
    db: Connection, code: str, as_of: date, evaluated_at: datetime, artifacts: Mapping[str, bytes]
) -> Selection:
    validate_cutoff(as_of, evaluated_at)
    row = db.execute(
        text(f"""
        SELECT g.generation,v.id,v.manifest,v.manifest_sha256,r.dimension,v.jurisdiction,
            v.version,p.manifest AS policy,p.manifest_sha256 AS policy_digest,
            p.lifecycle AS policy_state,p.validity @> :cutoff AS policy_applies,{CATALOG} AS catalog
        FROM atlas.rule_registry g
        LEFT JOIN atlas.legal_rules r ON r.code=:code
        LEFT JOIN atlas.legal_rule_versions v ON v.rule_id=r.id AND v.lifecycle='active'
            AND v.validity @> :cutoff
        LEFT JOIN atlas.evidence_policy_versions p ON p.id=v.policy_id
        WHERE g.singleton
    """),
        {"code": code, "cutoff": as_of},
    ).one()
    if row.id is None:
        return Selection("rule_not_available", row.generation)
    try:
        rule = verified(row.manifest, row.manifest_sha256)
        policy = verified(row.policy, row.policy_digest)
        if (
            isinstance(rule, RuleManifest)
            and isinstance(policy, PolicyManifest)
            and (rule.code, rule.dimension, rule.jurisdiction, rule.version)
            == (code, row.dimension, row.jurisdiction, row.version)
            and rule.policy.sha256 == row.policy_digest.hex()
            and (rule.policy.code, rule.policy.version) == (policy.code, policy.version)
            and row.policy_state == "active"
            and row.policy_applies
            and policy_available(policy, row.catalog)
            and logic_available(rule, artifacts)
        ):
            return Selection("selected", row.generation, row.id, rule, policy)
    except ValueError:
        pass
    return Selection("dependency_not_available", row.generation, row.id)
