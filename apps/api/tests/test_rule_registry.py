"""DIK-08 registry: packaged catalog (A-02), trust boundary (M-01), lifecycle and selection."""

import json
import os
from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from datetime import UTC, date, datetime
from hashlib import sha256
from itertools import count
from pathlib import Path
from threading import Barrier
from typing import cast
from uuid import UUID, uuid4

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import Engine, create_engine, text
from sqlalchemy.exc import DBAPIError
from test_casework import worker
from test_identity import SESSION
from test_identity import client as client
from test_identity import owner as owner
from test_identity import settings as settings

from themis.core.config import Settings
from themis.dike.identity.security import token_digest
from themis.dike.lifecycle.journal import Store
from themis.dike.rules import registry
from themis.dike.rules.logic_catalog import PACKAGED, Catalog, CatalogError, ref_for, slug
from themis.dike.rules.manifests import RuleManifest, verified

pytestmark = pytest.mark.skipif(
    not os.environ.get("DIKE_TEST_RULES_PASSWORD"),
    reason="Run scripts/test-dike.ps1 (provisions the disposable themis_rules login)",
)
JAN = date(2025, 1, 1)
FEB = date(2025, 2, 1)
EVALUATED = datetime(2025, 3, 1, 12, tzinfo=UTC)
NUMBERS = count(864)


def write_rule(
    root: Path,
    code: str,
    version: str,
    *,
    valid_from: str = "2025-01-01",
    valid_to: str | None = None,
    dependencies: tuple[str, ...] = (),
    body: str = "def evaluate(snapshot):\n    return {}\n",
) -> Path:
    path = root / slug(code) / f"v{version.replace('.', '_')}.py"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        '"""Synthetic test rule; the registry never executes it."""\n'
        f"CODE = {code!r}\nVERSION = {version!r}\nDIMENSION = 'D2'\n"
        f"VALID_FROM = {valid_from!r}\nVALID_TO = {valid_to!r}\n"
        "POLICY = ('SYN-AFFILIATION', '1.0.0')\n"
        f"DEPENDENCIES = {dependencies!r}\nREFERENCES = {{}}\n\n{body}",
        encoding="utf-8",
    )
    return path


@dataclass
class Registry:
    rules: Engine
    app: Engine
    store: Store
    admin: bytes
    reviewer: bytes
    outsider: bytes
    catalog: Catalog
    root: Path
    code: str

    def register(self, version: str, session: bytes | None = None) -> UUID | None:
        with registry.administration(self.rules, self.store) as db:
            return registry.register_rule(
                db, session or self.admin, self.code, version, self.catalog
            )

    def change(self, identifier: UUID, action: registry.Change, session: bytes) -> bool:
        with registry.administration(self.rules, self.store) as db:
            digest = db.execute(
                text("SELECT manifest_sha256 FROM atlas.legal_rule_versions WHERE id=:id"),
                {"id": identifier},
            ).scalar_one()
            return registry.change(db, session, identifier, action, digest, self.catalog)

    def select(self, cutoff: date) -> registry.Selection:
        with self.rules.connect() as db:
            return registry.select(db, self.code, cutoff, EVALUATED, self.catalog)


def login(client: TestClient, owner: Engine, role: str) -> bytes:
    client.cookies.clear()
    worker(owner, client, next(NUMBERS), role)
    digest = token_digest(client.cookies[SESSION])
    assert digest is not None
    return digest


@pytest.fixture
def reg(
    owner: Engine, client: TestClient, settings: Settings, tmp_path: Path
) -> Iterator[Registry]:
    password = os.environ["DIKE_TEST_RULES_PASSWORD"]
    rules = create_engine(
        settings.database_url.set(username="themis_rules", password=password),
        hide_parameters=True,
    )
    app = create_engine(settings.database_url, hide_parameters=True)
    store: Store = cast(FastAPI, client.app).state.lifecycle_store
    admin = login(client, owner, "rules_admin")
    reviewer = login(client, owner, "legal_reviewer")
    outsider = login(client, owner, "worker")
    try:
        yield Registry(
            rules,
            app,
            store,
            admin,
            reviewer,
            outsider,
            Catalog(tmp_path),
            tmp_path,
            f"SYN-T{uuid4().hex[:8].upper()}",
        )
    finally:
        rules.dispose()
        app.dispose()


def test_aff001_stays_a_non_executable_draft(reg: Registry) -> None:
    with reg.rules.connect() as db:
        row = db.execute(
            text("""
            SELECT v.id,v.manifest,v.manifest_sha256,v.lifecycle,v.logic_sha256
            FROM atlas.legal_rule_versions v JOIN atlas.legal_rules r ON r.id=v.rule_id
            WHERE r.code='AFF-001' AND v.version='0.1.0'
        """)
        ).one()
        manifest = verified(row.manifest, row.manifest_sha256)
        assert isinstance(manifest, RuleManifest) and manifest.logic is None
        assert (row.lifecycle, row.logic_sha256) == ("draft", None)
        assert registry.select(db, "AFF-001", JAN, EVALUATED).status == "rule_not_available"
    # The packaged catalog holds no AFF-001 logic in this increment.
    with registry.administration(reg.rules, reg.store) as db:
        assert registry.register_rule(db, reg.admin, "AFF-001", "0.1.0") is None
        assert not registry.change(db, reg.admin, row.id, "activate", row.manifest_sha256)
    # The registration path for a future version exists, but activation stays locked.
    write_rule(reg.root, "AFF-001", "0.2.0")
    reg.code = "AFF-001"
    future = reg.register("0.2.0")
    assert future is not None
    assert reg.change(future, "review", reg.reviewer)
    assert not reg.change(future, "activate", reg.admin)
    assert reg.select(JAN).status == "rule_not_available"


def test_registry_requires_dedicated_login_and_live_role(reg: Registry, owner: Engine) -> None:
    write_rule(reg.root, reg.code, "1.0.0")
    with reg.app.begin() as db, pytest.raises(DBAPIError, match="permission denied"):
        db.execute(text("SELECT atlas.rule_register('\\x00'::bytea, NULL)"))
    with reg.rules.connect() as db, pytest.raises(DBAPIError, match="permission denied"):
        db.execute(text("SELECT token_hash FROM atlas.identity_sessions LIMIT 1"))
    with reg.rules.connect() as db, pytest.raises(DBAPIError, match="permission denied"):
        db.execute(text("SELECT 1 FROM atlas.casework_cases LIMIT 1"))
    assert reg.register("1.0.0", reg.outsider) is None
    assert reg.register("1.0.0", reg.reviewer) is None
    assert reg.register("1.0.0", sha256(b"forged").digest()) is None
    identifier = reg.register("1.0.0")
    assert identifier is not None
    assert not reg.change(identifier, "activate", reg.reviewer)
    assert not reg.change(identifier, "review", reg.admin)
    with owner.connect() as db:
        privileges = db.execute(
            text("""
            SELECT has_table_privilege('themis_app','atlas.legal_rule_versions','UPDATE'),
                   has_function_privilege('themis_app','atlas.rule_change(bytea,uuid,text,bytea)',
                                          'EXECUTE'),
                   (SELECT rolbypassrls FROM pg_roles WHERE rolname='themis_rules')
        """)
        ).one()
        assert tuple(privileges) == (False, False, False)
        denied = db.execute(
            text("""
            SELECT count(*) FROM atlas.audit_events
            WHERE action='rule.register' AND outcome='denied'
        """)
        ).scalar_one()
        assert denied >= 3


def test_catalog_digests_are_computed_and_tamper_evident(reg: Registry) -> None:
    shared = reg.root / "_shared" / "v1_0_0.py"
    shared.parent.mkdir()
    shared.write_text("WINDOW = 1\n", encoding="utf-8")
    module = write_rule(reg.root, reg.code, "1.0.0", dependencies=("_shared.v1_0_0",))
    identifier = reg.register("1.0.0")
    assert identifier is not None
    with reg.rules.connect() as db:
        row = db.execute(
            text(
                "SELECT manifest,manifest_sha256,logic_ref FROM atlas.legal_rule_versions "
                "WHERE id=:id"
            ),
            {"id": identifier},
        ).one()
    manifest = verified(row.manifest, row.manifest_sha256)
    assert isinstance(manifest, RuleManifest) and manifest.logic is not None
    assert row.logic_ref == ref_for(reg.code, "1.0.0")
    assert manifest.logic.sha256 == sha256(module.read_bytes()).hexdigest()
    assert manifest.dependencies == {"_shared.v1_0_0": sha256(shared.read_bytes()).hexdigest()}
    assert reg.register("1.0.0") is None  # identifier collision: no silent substitution
    assert reg.change(identifier, "activate", reg.admin)
    assert reg.select(JAN).status == "selected"
    original = module.read_bytes()
    module.write_bytes(original + b"# altered\n")
    assert reg.select(JAN).status == "dependency_not_available"
    module.write_bytes(original)
    shared.write_text("WINDOW = 2\n", encoding="utf-8")
    assert reg.select(JAN).status == "dependency_not_available"
    shared.write_text("WINDOW = 1\n", encoding="utf-8")
    assert reg.select(JAN).status == "selected"
    (reg.root / "LOCK.json").write_text(json.dumps(reg.catalog.lock()))
    reg.catalog.verify_lock()
    module.write_bytes(original + b"\n")
    with pytest.raises(CatalogError):
        reg.catalog.verify_lock()
    PACKAGED.verify_lock()


def test_lifecycle_is_forward_only_and_rows_are_append_only(
    reg: Registry, owner: Engine, client: TestClient
) -> None:
    for version in ("1.0.0", "1.1.0"):
        write_rule(
            reg.root,
            reg.code,
            version,
            valid_to="2025-01-15" if version == "1.0.0" else None,
            valid_from="2025-01-01" if version == "1.0.0" else "2025-01-15",
        )
    first, second = reg.register("1.0.0"), reg.register("1.1.0")
    assert first is not None and second is not None
    assert not reg.change(first, "retire", reg.admin)
    # A person holding both roles cannot activate what they reviewed.
    dual = login(client, owner, "legal_reviewer")
    with owner.begin() as db:
        db.execute(
            text("""
            INSERT INTO atlas.identity_user_roles(user_id,role)
            SELECT s.user_id,'rules_admin' FROM atlas.identity_sessions s WHERE s.token_hash=:d
        """),
            {"d": dual},
        )
    assert reg.change(first, "review", dual)
    assert not reg.change(first, "activate", dual)
    assert reg.change(first, "activate", reg.admin)
    with pytest.raises(DBAPIError, match="immutable"), owner.begin() as db:
        db.execute(
            text("UPDATE atlas.legal_rule_versions SET manifest='x' WHERE id=:id"), {"id": first}
        )
    with pytest.raises(DBAPIError, match="transition"), owner.begin() as db:
        db.execute(
            text("UPDATE atlas.legal_rule_versions SET lifecycle='draft' WHERE id=:id"),
            {"id": first},
        )
    with pytest.raises(DBAPIError, match="append-only"), owner.begin() as db:
        db.execute(text("DELETE FROM atlas.legal_rule_versions WHERE id=:id"), {"id": second})
    with pytest.raises(DBAPIError, match="append-only"), owner.begin() as db:
        db.execute(text("DELETE FROM atlas.rule_reviews WHERE rule_version_id=:id"), {"id": first})
    assert reg.change(first, "retire", reg.admin)
    assert not reg.change(first, "activate", reg.admin)
    with owner.connect() as db:
        assert (
            db.execute(
                text("SELECT lifecycle FROM atlas.legal_rule_versions WHERE id=:id"), {"id": first}
            ).scalar_one()
            == "retired"
        )
    with registry.administration(reg.rules, reg.store) as db:
        entry = reg.catalog.entry(reg.code, "1.1.0")
        policy = db.execute(
            text(
                "SELECT encode(manifest_sha256,'hex') FROM "
                "atlas.evidence_policy_versions WHERE version='1.0.0'"
            )
        ).scalar_one()
        body = reg.catalog.manifest(entry, policy).model_dump(mode="json")
        body["version"], body["maturity"] = "1.2.0", "validated"
        raw = json.dumps(body, sort_keys=True, separators=(",", ":")).encode()
        assert registry.submit(db, reg.admin, raw) is None  # no normative elevation


def test_cutoff_selection_and_concurrent_activation(reg: Registry) -> None:
    write_rule(reg.root, reg.code, "1.0.0", valid_to="2025-02-01")
    write_rule(reg.root, reg.code, "2.0.0", valid_from="2025-02-01")
    write_rule(reg.root, reg.code, "3.0.0", valid_from="2025-02-01")
    first = reg.register("1.0.0")
    contenders = [reg.register("2.0.0"), reg.register("3.0.0")]
    assert first is not None and all(contenders)
    assert reg.select(JAN).status == "rule_not_available"  # registered is not active
    assert reg.change(first, "activate", reg.admin)
    assert reg.select(JAN).rule_id == first
    assert reg.select(date(2025, 1, 31)).rule_id == first
    assert reg.select(FEB).status == "rule_not_available"  # [from, to): no fallback
    assert reg.select(date(2024, 12, 31)).status == "rule_not_available"
    barrier = Barrier(2, timeout=10)

    def activate(candidate: UUID | None) -> bool:
        assert candidate is not None
        with registry.administration(reg.rules, reg.store) as db:
            digest = db.execute(
                text("SELECT manifest_sha256 FROM atlas.legal_rule_versions WHERE id=:id"),
                {"id": candidate},
            ).scalar_one()
            barrier.wait()
            return registry.change(db, reg.admin, candidate, "activate", digest, reg.catalog)

    with ThreadPoolExecutor(max_workers=2) as pool:
        outcomes = list(pool.map(activate, contenders))
    assert sorted(outcomes) == [False, True]
    assert reg.select(FEB).rule_id == contenders[outcomes.index(True)]
    with pytest.raises(ValueError, match="after"):
        with reg.rules.connect() as db:
            registry.select(db, reg.code, date(2025, 3, 2), EVALUATED, reg.catalog)


def test_policy_versions_do_not_overlap_or_orphan_rules(reg: Registry) -> None:
    write_rule(reg.root, reg.code, "1.0.0")
    identifier = reg.register("1.0.0")
    assert identifier is not None and reg.change(identifier, "activate", reg.admin)
    with registry.administration(reg.rules, reg.store) as db:
        row = db.execute(
            text("""
            SELECT id,manifest,manifest_sha256 FROM atlas.evidence_policy_versions
            WHERE version='1.0.0'
        """)
        ).one()
        policy = verified(row.manifest, row.manifest_sha256)
        successor = policy.model_copy(update={"version": f"7.{next(NUMBERS)}.0"})
        new = registry.register_policy(db, reg.admin, successor)  # type: ignore[arg-type]
        assert new is not None
        assert registry.register_policy(db, reg.admin, successor) is None  # type: ignore[arg-type]
        new_digest = db.execute(
            text("SELECT manifest_sha256 FROM atlas.evidence_policy_versions WHERE id=:id"),
            {"id": new},
        ).scalar_one()
        assert not registry.change(db, reg.admin, new, "activate", new_digest)  # overlap
        assert not registry.change(db, reg.admin, row.id, "retire", row.manifest_sha256)
