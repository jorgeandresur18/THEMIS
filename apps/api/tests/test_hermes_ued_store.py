"""HER-09: UED storage in a disposable PostgreSQL 17 profile of domain A (synthetic only).

Runs only under ``scripts/test-ued.ps1``, which creates an internal Docker network, a throwaway
database at migration ``0012_ued_directory`` and the dedicated login ``themis_ued_importer``.
Without its credentials every test is skipped. Never DEV or DEMO.
"""

from __future__ import annotations

import json
import os
import shutil
import tempfile
import unittest
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import replace
from datetime import date
from hashlib import sha256
from pathlib import Path
from typing import Any

from sqlalchemy import URL, Connection, Engine, create_engine, text
from sqlalchemy.exc import DBAPIError
from sqlalchemy.pool import NullPool

from themis.hermes.ued.generator import generate
from themis.hermes.ued.pipeline import (
    ATTRIBUTES,
    PREC_0_2,
    PREC_0_3,
    CatalogRelease,
    ImportRejected,
    PrecedenceSet,
    PreviousRelease,
    SourceInput,
    build,
)
from themis.hermes.ued.provider import FileRequest
from themis.hermes.ued.release import dumps, fingerprint, render
from themis.hermes.ued.sources import PROVIDERS
from themis.hermes.ued_store import (
    StoreRefused,
    persist,
    previous_from_store,
    refused_by_database,
    revoke,
    verify_stored,
)

IMPORTER = os.environ.get("UED_TEST_PASSWORD")
APP = os.environ.get("UED_TEST_APP_PASSWORD")
ON = date(2026, 12, 23)
SIZE = 300
SOURCES = ("SYN-TAX", "SYN-SOC", "SYN-EPS", "SYN-NFL", "SYN-PUB", "SYN-HEALTH")
SWITCHED = ("SYN-TAX2", "SYN-SOC2", "SYN-EPS", "SYN-NFL", "SYN-PUB", "SYN-HEALTH")
FORBIDDEN = ("REPRESENTANTE", "TELÉFONO", "DOMICILIO", "DIRECCIÓN", "CAPITAL", "PERSONA NATURAL")


def engine(role: str, password: str) -> Engine:
    url = URL.create(
        "postgresql+psycopg",
        username=role,
        password=password,
        host="db",
        port=5432,
        database="themis_dev",
    )
    return create_engine(url, poolclass=NullPool, hide_parameters=True)


@unittest.skipUnless(IMPORTER, "disposable UED profile only (scripts/test-ued.ps1)")
class StoreTest(unittest.TestCase):
    def setUp(self) -> None:
        assert IMPORTER is not None
        self.db = engine("themis_ued_importer", IMPORTER)
        self.tmp = Path(tempfile.mkdtemp(prefix="ued-store-"))

    def tearDown(self) -> None:
        self.db.dispose()
        shutil.rmtree(self.tmp, ignore_errors=True)

    def inputs(self, edition: str, sources: tuple[str, ...] = SOURCES) -> list[SourceInput]:
        files = generate(SIZE, edition)
        result = []
        for code in sources:
            path = self.tmp / f"{edition}-{code}.csv"
            path.write_bytes(files[code])
            request = FileRequest(path, f"{code}-{edition}", ON)
            result.append(SourceInput(PROVIDERS[code](), request))
        return result

    def store(self, release: CatalogRelease) -> str:
        with self.db.begin() as db:
            return persist(db, release, render(release))

    def count(self, db: Connection, table: str) -> int:
        return int(db.execute(text(f"SELECT count(*) FROM atlas.{table}")).scalar_one())

    def counts(self) -> dict[str, int]:
        tables = ("ued_source_releases", "ued_claims", "ued_organizations", "ued_catalog_releases")
        with self.db.connect() as db:
            return {table: self.count(db, table) for table in tables}

    @contextmanager
    def refused(self) -> Iterator[list[str]]:
        codes: list[str] = []
        with self.assertRaises(DBAPIError) as caught:
            yield codes
        codes.append(refused_by_database(caught.exception))

    def test_v_directory_lifecycle(self) -> None:
        # 1.0.0: six sources stored and rebuilt byte for byte from the claims.
        first = build("SYN-UED-1.0.0", self.inputs("1.0.0"), PREC_0_2)
        digest = self.store(first)
        self.assertEqual(digest, fingerprint(render(first)))
        with self.db.connect() as db:
            self.assertEqual(verify_stored(db, "SYN-UED-1.0.0"), digest)
        before = self.counts()

        # The same release again, and a new code from the same deliveries: nothing duplicated.
        self.assertEqual(self.store(first), digest)
        self.assertEqual(self.counts(), before)
        again = build("SYN-UED-1.0.1", self.inputs("1.0.0"), PREC_0_2)
        self.store(again)
        after = self.counts()
        self.assertEqual(after["ued_source_releases"], before["ued_source_releases"])
        self.assertEqual(after["ued_claims"], before["ued_claims"])
        self.assertEqual(after["ued_catalog_releases"], before["ued_catalog_releases"] + 1)

        # A different release under an existing code is refused.
        with self.assertRaises(StoreRefused) as caught, self.db.begin() as db:
            other = build("SYN-UED-1.0.0", self.inputs("1.1.0"), PREC_0_2)
            persist(db, other, render(other))
        self.assertEqual(caught.exception.code, "catalog_exists")

        # 1.1.0 on top of the stored 1.0.0: renames, closures and organisations carried as closed.
        with self.db.connect() as db:
            previous = previous_from_store(db, "SYN-UED-1.0.0")
        second = build("SYN-UED-1.1.0", self.inputs("1.1.0"), PREC_0_2, previous)
        self.assertTrue(second.carried)
        events = {event for item in second.organizations for event in item["history"]}
        self.assertEqual(events, {"absent_from_sources", "renamed", "status_changed"})
        second_digest = self.store(second)
        with self.db.connect() as db:
            self.assertEqual(verify_stored(db, "SYN-UED-1.1.0"), second_digest)
            self.assertEqual(verify_stored(db, "SYN-UED-1.0.0"), digest)
            stored = self.count(db, "ued_catalog_carried")
        self.assertEqual(stored, len(second.carried))

        # Nothing personal reached the tables for releases built with the classifying source.
        self.assert_no_personal_values()

    def assert_no_personal_values(self) -> None:
        with self.db.connect() as db:
            dump = db.execute(text("SELECT string_agg(value::text, ' ') FROM atlas.ued_claims"))
            content = dump.scalar_one() or ""
        found = [marker for marker in FORBIDDEN if marker in content]
        self.assertEqual(found, [])  # markers only: the stored values are never printed

    def test_x_provider_switch_l_h9_1(self) -> None:
        with self.db.connect() as db:
            previous = previous_from_store(db, "SYN-UED-1.1.0")
        before = self.counts()
        # A minimised class authority with a source that is not minimised: refused before any
        # acquisition, so nothing reaches the store (L-H9-1, fail closed).
        mixed = PrecedenceSet(
            "SYN-PREC-9.9", {attribute: ("SYN-TAX2", "SYN-SOC") for attribute in ATTRIBUTES}
        )
        with self.assertRaises(ImportRejected) as caught:
            build("SYN-UED-1.2.0", self.inputs("1.1.0", ("SYN-TAX2", "SYN-SOC")), mixed, previous)
        self.assertEqual(caught.exception.code, "no_classifier")
        self.assertEqual(self.counts(), before)
        # The valid transition: every source minimised (SYN-PREC-0.3); 1.1.0 stays intact.
        switched = build("SYN-UED-1.2.0", self.inputs("1.1.0", SWITCHED), PREC_0_3, previous)
        digest = self.store(switched)
        with self.db.connect() as db:
            self.assertEqual(verify_stored(db, "SYN-UED-1.2.0"), digest)
            self.assertEqual(verify_stored(db, "SYN-UED-1.1.0"), previous.fingerprint)
        self.assert_no_personal_values()

    def test_y_revocation_ac28_41(self) -> None:
        with self.db.connect() as db:
            second_digest = verify_stored(db, "SYN-UED-1.1.0")
        with self.db.begin() as db:
            revoke(db, "SYN-SOC")
        with self.assertRaises(StoreRefused) as caught, self.db.begin() as db:
            late = build("SYN-UED-1.3.0", self.inputs("1.1.0"), PREC_0_2)
            persist(db, late, render(late))
        self.assertEqual(caught.exception.code, "source_revoked")
        with self.db.connect() as db:
            self.assertIsNone(
                db.execute(
                    text("SELECT 1 FROM atlas.ued_catalog_releases WHERE code='SYN-UED-1.3.0'")
                ).scalar()
            )
            self.assertEqual(verify_stored(db, "SYN-UED-1.1.0"), second_digest)
            with self.refused() as codes, db.begin_nested():
                db.execute(
                    text("""
                    INSERT INTO atlas.ued_source_releases
                        (source_code, mode, published_version, obtained_on, input_sha256,
                         contract_version, contract_sha256, minimized, records_sha256,
                         rows_read, rows_admitted)
                    VALUES ('SYN-SOC','P1_file','v','2026-12-23',repeat('a',64),'c',
                            repeat('b',64),false,repeat('c',64),0,0)
                """)
                )
        self.assertEqual(codes, ["ued_source_revoked"])

    def test_z_checked_and_sealed_v03_v05(self) -> None:
        # V-03: a release not built by the pipeline cannot skip the classification rule.
        release = build("SYN-UED-1.4.0", self.inputs("1.0.0"), PREC_0_2)
        soc = dict(release.records["SYN-SOC"])
        soc["SYN0000000099"] = replace(next(iter(soc.values())), id="SYN0000000099")
        forged = replace(release, records={**release.records, "SYN-SOC": soc})
        before = self.counts()
        with self.assertRaises(StoreRefused) as caught, self.db.begin() as db:
            persist(db, forged, render(release))
        self.assertEqual(caught.exception.code, "release_unclassified_identifier")
        self.assertEqual(self.counts(), before)
        # V-05: nothing can be added to a release registered by an earlier transaction.
        with self.db.connect() as db:
            for statement in (
                "INSERT INTO atlas.ued_rejection_counts VALUES ((SELECT min(id) FROM "
                "atlas.ued_source_releases), 'unclassified_identifier', 1)",
                "INSERT INTO atlas.ued_claims VALUES ((SELECT min(id) FROM "
                "atlas.ued_source_releases), (SELECT max(id) FROM atlas.ued_organizations), "
                "'activity_scheme', '\"CIIU 4.1\"', NULL)",
                "INSERT INTO atlas.ued_catalog_carried VALUES ('SYN-UED-1.0.0', "
                "(SELECT min(id) FROM atlas.ued_organizations))",
                "INSERT INTO atlas.ued_catalog_sources VALUES ('SYN-UED-1.0.0', (SELECT max(id) "
                "FROM atlas.ued_source_releases WHERE source_code = 'SYN-TAX'))",
            ):
                with self.refused() as codes, db.begin_nested():
                    db.execute(text(statement))
                self.assertEqual(codes, ["ued_sealed"], statement)

    def test_zz_previous_and_manifest_checked_v16_v03b_v18(self) -> None:
        # SYN-SOC was revoked by test_y: the switched, all-minimised set is used.
        with self.db.connect() as db:
            previous = previous_from_store(db, "SYN-UED-1.0.0")
        # V-16: the right code and fingerprint, but organisations that are not the stored ones.
        forged = PreviousRelease(previous.code, previous.fingerprint, previous.organizations[1:])
        release = build("SYN-UED-1.5.0", self.inputs("1.1.0", SWITCHED), PREC_0_3, forged)
        before = self.counts()
        with self.assertRaises(StoreRefused) as caught, self.db.begin() as db:
            persist(db, release, render(release))
        self.assertEqual(caught.exception.code, "previous_mismatch")
        # V-03b: the files must be those of the release itself.
        genuine = build("SYN-UED-1.5.0", self.inputs("1.1.0", SWITCHED), PREC_0_3, previous)
        other = replace(genuine, code="SYN-UED-1.5.1")
        with self.assertRaises(StoreRefused) as caught, self.db.begin() as db:
            persist(db, genuine, render(other))
        self.assertEqual(caught.exception.code, "files_mismatch")
        self.assertEqual(self.counts(), before)

        # V-03b: every section of a stored manifest is compared with the database. Copies of
        # SYN-UED-1.2.0 are registered in a transaction that is always rolled back.
        def tamper_sources(manifest: dict[str, Any]) -> None:
            manifest["sources"][0]["rows_read"] += 1

        def tamper_counts(manifest: dict[str, Any]) -> None:
            manifest["counts"]["organizations_with_conflicts"] += 1

        def tamper_previous(manifest: dict[str, Any]) -> None:
            manifest["previous"]["fingerprint"] = "0" * 64

        with self.db.connect() as db:
            outer = db.begin()
            try:
                stored = (
                    db.execute(
                        text(
                            "SELECT * FROM atlas.ued_catalog_releases WHERE code = 'SYN-UED-1.2.0'"
                        )
                    )
                    .mappings()
                    .one()
                )
                cases = {
                    "SYN-UED-9.0.0": None,
                    "SYN-UED-9.0.1": tamper_sources,
                    "SYN-UED-9.0.2": tamper_counts,
                    "SYN-UED-9.0.3": tamper_previous,
                }
                for code, tamper in cases.items():
                    manifest = json.loads(bytes(stored["manifest"]))
                    manifest["release"] = code
                    if tamper is not None:
                        tamper(manifest)
                    self.copy_catalog(db, stored, code, dumps(manifest) + b"\n")
                    if tamper is None:
                        self.assertEqual(len(verify_stored(db, code)), 64)  # the control passes
                    else:
                        with self.assertRaises(StoreRefused) as caught:
                            verify_stored(db, code)
                        self.assertEqual(caught.exception.code, "rebuild_mismatch", code)
                # V-18: stored data that no longer rebuild give a closed code, not the error.
                extra = db.execute(
                    text("""
                    INSERT INTO atlas.ued_organizations (id_kind, identifier)
                    VALUES ('synthetic', 'SYN0000000098') RETURNING id
                """)
                ).scalar_one()
                db.execute(
                    text("INSERT INTO atlas.ued_catalog_carried VALUES ('SYN-UED-9.0.0', :id)"),
                    {"id": extra},
                )
                with self.assertRaises(StoreRefused) as caught:
                    verify_stored(db, "SYN-UED-9.0.0")
                self.assertEqual(caught.exception.code, "rebuild_mismatch")
                self.assertIsNone(caught.exception.__cause__)
                self.assertIsNone(caught.exception.__context__)
            finally:
                outer.rollback()
        self.assertEqual(self.counts(), before)

    def copy_catalog(self, db: Connection, stored: Any, code: str, manifest: bytes) -> None:
        db.execute(
            text("""
            INSERT INTO atlas.ued_catalog_releases
                (code, fingerprint, manifest, precedence_version, previous_code, organizations,
                 claims)
            VALUES (:code, :fingerprint, :manifest, :precedence, :previous, :organizations,
                    :claims)
        """),
            {
                "code": code,
                "fingerprint": sha256(manifest).hexdigest(),
                "manifest": manifest,
                "precedence": stored["precedence_version"],
                "previous": stored["previous_code"],
                "organizations": stored["organizations"],
                "claims": stored["claims"],
            },
        )
        for table, column in (
            ("ued_catalog_sources", "source_release_id"),
            ("ued_catalog_carried", "organization_id"),
        ):
            db.execute(
                text(f"""
                INSERT INTO atlas.{table} (catalog_code, {column})
                SELECT :code, {column} FROM atlas.{table} WHERE catalog_code = :source
            """),
                {"code": code, "source": stored["code"]},
            )

    def test_w_stored_rows_are_immutable_and_never_natural_persons(self) -> None:
        with self.db.connect() as db:
            for statement in (
                "UPDATE atlas.ued_claims SET value = '1'",
                "DELETE FROM atlas.ued_claims",
                "UPDATE atlas.ued_catalog_releases SET organizations = organizations",
                "DELETE FROM atlas.ued_organizations",
            ):
                with self.refused() as codes, db.begin_nested():
                    db.execute(text(statement))
                self.assertIn(codes[0], ("ued_immutable", "database_error"), statement)
            with self.assertRaises(DBAPIError), db.begin_nested():
                db.execute(text("TRUNCATE atlas.ued_claims"))
            with self.assertRaises(DBAPIError), db.begin_nested():
                db.execute(
                    text("""
                    INSERT INTO atlas.ued_claims VALUES
                        ((SELECT min(id) FROM atlas.ued_source_releases),
                         (SELECT min(id) FROM atlas.ued_organizations),
                         'organization_class', '"natural_person"', NULL)
                """)
                )
            with self.assertRaises(DBAPIError), db.begin_nested():
                db.execute(
                    text(
                        "INSERT INTO atlas.ued_organizations (id_kind, identifier) "
                        "VALUES ('ruc', '0990000000001')"
                    )
                )

    @unittest.skipUnless(APP, "application role credentials not provided")
    def test_application_role_has_no_access(self) -> None:
        assert APP is not None
        app = engine("themis_app", APP)
        try:
            with app.connect() as db:
                for table in ("ued_claims", "ued_organizations", "ued_catalog_releases"):
                    with self.assertRaises(DBAPIError), db.begin_nested():
                        db.execute(text(f"SELECT 1 FROM atlas.{table} LIMIT 1"))
        finally:
            app.dispose()
