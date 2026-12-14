from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, date, datetime
from hashlib import sha256
from threading import Barrier
from typing import cast
from uuid import UUID

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import Engine, create_engine, text
from sqlalchemy.exc import DBAPIError
from test_identity import SESSION, credentials, invitation, login
from test_identity import client as client
from test_identity import owner as owner
from test_identity import pytestmark as pytestmark
from test_identity import settings as settings

from themis.core.config import Settings
from themis.dike.identity.security import token_digest
from themis.dike.lifecycle.journal import Store
from themis.dike.rules import registry
from themis.dike.rules.manifests import (
    LogicReference,
    PolicyManifest,
    PolicyReference,
    RuleManifest,
    canonical,
    verified,
)

START = date(2025, 1, 1)
BOUNDARY = date(2025, 2, 1)
EVALUATED = datetime(2025, 3, 1, 12, tzinfo=UTC)
ARTIFACT = "SYN-fixture"
BYTES = b"synthetic fixture metadata only"
ARTIFACTS = {ARTIFACT: BYTES}


def session(client: TestClient, owner: Engine, number: int, role: str) -> bytes:
    info = invitation(owner, number, role)
    client.cookies.clear()
    credentials(client, info)
    login(client, info)
    digest = token_digest(client.cookies[SESSION])
    assert digest is not None
    return digest


def digest(manifest: RuleManifest | PolicyManifest) -> bytes:
    return sha256(canonical(manifest)).digest()


def test_rule_registry(owner: Engine, client: TestClient, settings: Settings) -> None:
    admin = session(client, owner, 861, "rules_admin")
    reviewer = session(client, owner, 862, "legal_reviewer")
    outsider = session(client, owner, 863, "worker")
    app = create_engine(settings.database_url, hide_parameters=True)
    store: Store = cast(FastAPI, client.app).state.lifecycle_store
    try:
        with app.connect() as db:
            policy_row = db.execute(
                text("""
                SELECT id,manifest,manifest_sha256 FROM atlas.evidence_policy_versions
                WHERE version='1.0.0'
            """)
            ).one()
            policy = verified(policy_row.manifest, policy_row.manifest_sha256)
            assert isinstance(policy, PolicyManifest)
            aff_row = db.execute(
                text("""
                SELECT v.id,v.manifest,v.manifest_sha256,v.lifecycle
                FROM atlas.legal_rule_versions v JOIN atlas.legal_rules r ON r.id=v.rule_id
                WHERE r.code='AFF-001'
            """)
            ).one()
            aff = verified(aff_row.manifest, aff_row.manifest_sha256)
            assert isinstance(aff, RuleManifest) and aff.logic is None
            assert aff_row.lifecycle == "draft"
            assert (
                registry.select(db, "AFF-001", START, EVALUATED, {}).status == "rule_not_available"
            )

        rule = RuleManifest(
            code="SYN-RULE-021",
            version="1.0.0",
            dimension="D2",
            valid_from=START,
            valid_to=BOUNDARY,
            policy=PolicyReference(
                code=policy.code, version=policy.version, sha256=digest(policy).hex()
            ),
            logic=LogicReference(ref=ARTIFACT, sha256=sha256(BYTES).hexdigest()),
            dependencies={},
            references={},
        )
        with registry.administration(app, store) as db:
            assert registry.register(db, outsider, rule) is None
            identifier = registry.register(db, admin, rule)
            assert identifier is not None
            assert registry.register(db, admin, rule) is None
            assert registry.register(db, admin, rule.model_copy(update={"dimension": "D1"})) is None
            assert not registry.change(
                db, admin, aff_row.id, "activate", aff_row.manifest_sha256, {}
            )
            not_experimental = canonical(rule).replace(b'"experimental"', b'"validated"')
            assert (
                db.execute(
                    text("SELECT atlas.rule_register(:session,:payload)"),
                    {
                        "session": admin,
                        "payload": not_experimental,
                    },
                ).scalar_one()
                is None
            )
            assert not registry.change(db, admin, identifier, "retire", digest(rule), ARTIFACTS)
            assert not registry.change(db, admin, identifier, "review", digest(rule), ARTIFACTS)
            assert not registry.change(
                db, reviewer, identifier, "activate", digest(rule), ARTIFACTS
            )
            assert registry.change(db, reviewer, identifier, "review", digest(rule), ARTIFACTS)
            assert not registry.change(db, admin, identifier, "activate", digest(rule), {})
            assert registry.change(db, admin, identifier, "activate", digest(rule), ARTIFACTS)
            assert registry.select(db, rule.code, START, EVALUATED, ARTIFACTS).status == "selected"
            assert (
                registry.select(db, rule.code, START, EVALUATED, {}).status
                == "dependency_not_available"
            )
            assert (
                registry.select(db, rule.code, BOUNDARY, EVALUATED, ARTIFACTS).status
                == "rule_not_available"
            )
            assert not registry.change(db, admin, policy_row.id, "retire", digest(policy), {})

        with owner.begin() as db, pytest.raises(DBAPIError, match="immutable"):
            db.execute(
                text("UPDATE atlas.legal_rule_versions SET manifest='bad' WHERE id=:id"),
                {
                    "id": identifier,
                },
            )

        first = rule.model_copy(
            update={"version": "2.0.0", "valid_from": BOUNDARY, "valid_to": None}
        )
        second = first.model_copy(update={"version": "3.0.0"})
        with registry.administration(app, store) as db:
            contenders = [
                (registry.register(db, admin, item), digest(item)) for item in (first, second)
            ]
            assert all(candidate_id for candidate_id, _ in contenders)
        barrier = Barrier(2, timeout=10)

        def activate(candidate: tuple[UUID | None, bytes]) -> bool:
            candidate_id, candidate_digest = candidate
            assert candidate_id is not None
            with registry.administration(app, store) as db:
                barrier.wait()
                return registry.change(
                    db, admin, candidate_id, "activate", candidate_digest, ARTIFACTS
                )

        with ThreadPoolExecutor(max_workers=2) as executor:
            results = list(executor.map(activate, contenders))
        assert sorted(results) == [False, True]

        with registry.administration(app, store) as db:
            result = registry.select(db, rule.code, BOUNDARY, EVALUATED, ARTIFACTS)
            assert result.status == "selected"
            assert result.rule_id == contenders[results.index(True)][0]
            assert registry.change(db, admin, identifier, "retire", digest(rule), ARTIFACTS)
            assert not registry.change(db, admin, identifier, "activate", digest(rule), ARTIFACTS)
            assert (
                registry.select(db, rule.code, START, EVALUATED, ARTIFACTS).status
                == "rule_not_available"
            )
            assert (
                db.execute(
                    text("SELECT lifecycle FROM atlas.legal_rule_versions WHERE id=:id"),
                    {
                        "id": identifier,
                    },
                ).scalar_one()
                == "retired"
            )
            successor = policy.model_copy(update={"version": "2.0.0"})
            policy_id = registry.register(db, admin, successor)
            assert policy_id is not None
            assert not registry.change(db, admin, policy_id, "activate", digest(successor), {})
            assert registry.register(db, admin, successor) is None
            winner_id, winner_digest = contenders[results.index(True)]
            assert winner_id is not None
            assert registry.change(db, admin, winner_id, "retire", winner_digest, ARTIFACTS)
            assert registry.change(db, admin, policy_row.id, "retire", digest(policy), {})
            assert registry.change(db, admin, policy_id, "activate", digest(successor), {})
            assert (
                db.execute(
                    text("""
                SELECT lifecycle FROM atlas.evidence_policy_versions WHERE version='1.0.0'
            """)
                ).scalar_one()
                == "retired"
            )
        with owner.connect() as db:
            events = db.execute(
                text("""
                SELECT DISTINCT action,outcome FROM atlas.audit_events
                WHERE target_type IN ('rule','policy')
            """)
            ).all()
            assert {
                ("rule.register", "success"),
                ("rule.review", "success"),
                ("rule.activate", "denied"),
                ("rule.activate", "success"),
                ("rule.retire", "success"),
            } <= set(events)
    finally:
        app.dispose()
