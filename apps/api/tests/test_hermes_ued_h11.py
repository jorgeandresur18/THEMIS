"""H11 mode (ADR-0029 *Proposed*, HER-11): disabled by default, isolated, synthetic data only.

The deliveries imitate the minimised SRI RUC delivery: identifiers are ``SYN`` + 13 digits (the
H11 opaque form keeps the prefix in tests, ADR-0010), names carry «SINTÉTICA» and the type and
status labels are invented. No real file, no network, no database.
"""

from __future__ import annotations

import contextlib
import io
import json
import shutil
import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest import mock

from themis.hermes.ued.__main__ import main
from themis.hermes.ued.canonical import (
    CanonicalError,
    CanonicalRecord,
    OrganizationClass,
    RegistryStatus,
)
from themis.hermes.ued.file_provider import FileProvider
from themis.hermes.ued.h11 import ENVIRONMENT, H11, H11Refused, activate, load_vocabulary, provider
from themis.hermes.ued.pipeline import PREC_H11, ImportRejected, SourceInput, build, ingest
from themis.hermes.ued.provider import FileRequest
from themis.hermes.ued.snapshot import SnapshotError, from_release, verify_snapshot
from themis.hermes.ued.sri_ruc import KEPT_COLUMNS, SYN_VOCABULARY, mapper, synthetic_provider

REPO = Path(__file__).resolve().parents[3]
ACT = "H11-TEST"
ON = date(2026, 12, 25)
SEED = "0" * 32
ROWS = (
    "SYN0000000101001,EMPRESA ANDINA SINTÉTICA S.A.,SOCIEDAD SINTETICA,ACTIVO SINTETICO,G4711.01",
    "SYN0000000102001,COOPERATIVA RÍO SINTÉTICA,SOCIEDAD SINTETICA,CERRADO SINTETICO,",
)


class H11Test(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="ued-h11-"))
        self.delivery = self.tmp / "delivery.csv"
        self.delivery.write_text(
            "\n".join((",".join(KEPT_COLUMNS[:5]), *ROWS)) + "\n", encoding="utf-8"
        )
        self.vocabulary = self.write_vocabulary()

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def write_vocabulary(self, name: str = "vocabulary.json", **changes: object) -> Path:
        config: dict[str, object] = {
            "format": "H11-SRI-RUC-VOCABULARY v1",
            "enabled": True,
            "reference": "ADR-0010: vocabulario sintético",
            "natural_person_values": ["PERSONA NATURAL SINTETICA"],
            "organization_values": ["SOCIEDAD SINTETICA"],
            "status_values": {"ACTIVO SINTETICO": "active", "CERRADO SINTETICO": "closed"},
            "encoding": "utf-8",
            "delimiter": "pipe",
            **changes,
        }
        path = self.tmp / name
        path.write_text(json.dumps(config), encoding="utf-8")
        return path

    def h11(self) -> H11:
        result = activate(ACT, {ENVIRONMENT: ACT})
        assert result is not None
        return result

    def cli(self, *argv: str, env: dict[str, str] | None = None) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        with (
            mock.patch.dict("os.environ", env if env is not None else {ENVIRONMENT: ACT}),
            contextlib.redirect_stdout(out),
            contextlib.redirect_stderr(err),
        ):
            status = main(list(argv))
        return status, out.getvalue(), err.getvalue()

    def build_args(self, out: Path, *extra: str) -> list[str]:
        return [
            "build", "--h11-act", ACT, "--release", "H11-UED-0.1.0",
            "--input", "SRI-RUC", str(self.delivery), "SRI-RUC-SYN-1", "2026-12-25",
            "--vocabulary", str(self.vocabulary), "--out", str(out), *extra,
        ]  # fmt: skip

    def assert_no_values(self, text: str) -> None:
        for leaked in ("SYN0", "SINTÉTICA", "ANDINA", str(self.tmp)):
            self.assertNotIn(leaked, text)

    # --- activation -----------------------------------------------------------------------

    def test_disabled_by_default_and_only_with_the_matching_environment(self) -> None:
        self.assertIsNone(activate(None, {ENVIRONMENT: ACT}))
        for act, environ in (
            (ACT, {}),
            (ACT, {ENVIRONMENT: "H11-OTRA"}),
            ("x y", {ENVIRONMENT: "x y"}),
        ):
            with self.subTest(act=act, environ=environ):
                with self.assertRaises(H11Refused):
                    activate(act, environ)
        with self.assertRaises(H11Refused):
            H11(ACT, object())  # not built by activate()
        self.assertEqual(self.h11().act, ACT)

    def test_repository_is_found_by_its_agents_file(self) -> None:
        from themis.hermes.ued import h11

        self.assertEqual(h11.REPOSITORY, REPO)

    def test_cli_refuses_an_act_without_the_environment(self) -> None:
        out = self.tmp / "release"
        status, stdout, err = self.cli(*self.build_args(out), env={})
        self.assertEqual((status, stdout, err.strip()), (3, "", "refused: not_activated"))
        self.assertFalse(out.exists())

    # --- the ordinary synthetic environment does not change --------------------------------

    def test_ordinary_build_refuses_the_h11_source_and_codes(self) -> None:
        real = SourceInput(
            provider(load_vocabulary(self.vocabulary)), FileRequest(self.delivery, "V1", ON)
        )
        with self.assertRaises(ImportRejected) as caught:
            build("SYN-UED-1.0.0", [real], PREC_H11)
        self.assertEqual(caught.exception.code, "descriptor_source_code")
        with self.assertRaises(ImportRejected) as caught:
            build("H11-UED-0.1.0", [real], PREC_H11)
        self.assertEqual(caught.exception.code, "release_code")

    def test_record_kind_must_match_the_mode(self) -> None:
        # Synthetic descriptor, H11 records: refused by an ordinary build.
        crossed = FileProvider(synthetic_provider().describe(), mapper(SYN_VOCABULARY, "h11_ruc"))
        with self.assertRaises(ImportRejected) as caught:
            ingest(SourceInput(crossed, FileRequest(self.delivery, "V1", ON)))
        self.assertEqual(caught.exception.code, "id_kind")
        # A synthetic source is refused by an H11 build.
        with self.assertRaises(ImportRejected) as caught:
            build(
                "H11-UED-0.1.0",
                [SourceInput(synthetic_provider(), FileRequest(self.delivery, "V1", ON))],
                PREC_H11,
                h11=self.h11(),
            )
        self.assertEqual(caught.exception.code, "descriptor_source_code")

    def test_synthetic_records_still_need_synthetic_names_and_ids(self) -> None:
        company, active = OrganizationClass.COMPANY, RegistryStatus.ACTIVE
        with self.assertRaises(CanonicalError):
            CanonicalRecord("SYN0000000101001", company, "X SINTÉTICA", active)
        with self.assertRaises(CanonicalError):
            CanonicalRecord("SYN0000000101", company, "SIN MARCA", active)
        with self.assertRaises(CanonicalError):
            CanonicalRecord("SYN0000000101", company, "X SINTÉTICA", active, id_kind="otro")

    # --- H11 end to end, through the command line ----------------------------------------

    def test_h11_build_snapshot_and_verification(self) -> None:
        release = self.tmp / "release"
        status, out, err = self.cli(*self.build_args(release))
        self.assertEqual((status, err), (0, ""))
        self.assert_no_values(out)
        summary = json.loads(out)
        self.assertEqual(
            (summary["release"], summary["organizations"], summary["precedence"]),
            ("H11-UED-0.1.0", 2, "H11-PREC-0.1"),
        )
        manifest = json.loads((release / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["sources"][0]["descriptor"]["license_status"], "permitted")
        rows = [
            json.loads(line)
            for line in (release / "organizations.jsonl").read_text("utf-8").splitlines()
        ]
        self.assertEqual({row["id_kind"] for row in rows}, {"h11_ruc"})
        self.assertEqual({row["id"] for row in rows}, {"SYN0000000101001", "SYN0000000102001"})
        self.assertEqual({row["v18_group"] for row in rows}, {"SYN-V18-OTR"})

        snapshot = self.tmp / "H11-UED-SEL-0.1.0.json"
        status, out, err = self.cli(
            "snapshot", "--h11-act", ACT, "--release", str(release), "--code", "H11-UED-SEL-0.1.0",
            "--out", str(snapshot), "--seed", SEED,
        )  # fmt: skip
        self.assertEqual((status, err), (0, ""))
        self.assert_no_values(out)
        fingerprint = json.loads(out)["fingerprint"]
        content = snapshot.read_bytes()
        self.assertEqual(
            verify_snapshot(content, fingerprint, self.h11())["snapshot"], "H11-UED-SEL-0.1.0"
        )

        # The ordinary consumers refuse both the snapshot and the release.
        with self.assertRaises(SnapshotError):
            verify_snapshot(content)
        with self.assertRaises(SnapshotError):
            from_release(release, "SYN-UED-SEL-0.1.0", SEED)
        with self.assertRaises(SnapshotError):
            from_release(release, "SYN-UED-SEL-0.1.0", SEED, h11=self.h11())  # wrong code
        status, out, err = self.cli("verify-snapshot", "--file", str(snapshot), env={})
        self.assertEqual((status, err.strip()), (2, "rejected: malformed"))
        status, out, err = self.cli(
            "verify-snapshot",
            "--h11-act",
            ACT,
            "--file",
            str(snapshot),
            "--fingerprint",
            fingerprint,
        )
        self.assertEqual(status, 0)

    def test_h11_consolidates_establishments_and_counts_activity_conflicts(self) -> None:
        # 025-E (H-1) and 025-G (trade name): one row per establishment, as in the SRI file.
        def write(*rows: tuple[str, ...]) -> None:
            lines = [
                f"{r[0]},{r[1]} SINTÉTICA S.A.,SOCIEDAD SINTETICA,{r[2]} SINTETICO,{r[3]},"
                + (f"{r[4]} SINTÉTICA" if len(r) > 4 else "")
                for r in rows
            ]
            self.delivery.write_text("\n".join((",".join(KEPT_COLUMNS), *lines)) + "\n", "utf-8")

        write(
            ("SYN0000000201001", "SAME CIIU", "ACTIVO", "G4711.01", "TIENDA UNO"),
            ("SYN0000000201001", "SAME CIIU", "ACTIVO", "G4711.01"),
            ("SYN0000000202001", "MIXED CIIU", "ACTIVO", "G4711.01", "LOCAL A"),
            ("SYN0000000202001", "MIXED CIIU", "ACTIVO", "I5610.01", "LOCAL B"),
            ("SYN0000000202001", "MIXED CIIU", "ACTIVO", "4711"),
            ("SYN0000000203001", "OTHER NAME", "ACTIVO", "G4711.01"),
            ("SYN0000000203001", "RENAMED", "ACTIVO", "I5610.01"),
            ("SYN0000000204001", "STATUS", "ACTIVO", "G4711.01"),
            ("SYN0000000204001", "STATUS", "CERRADO", "G4711.01"),
        )
        request = FileRequest(self.delivery, "V1", ON)
        vocabulary = load_vocabulary(self.vocabulary)
        release = build(
            "H11-UED-0.1.0", [SourceInput(provider(vocabulary), request)], PREC_H11, h11=self.h11()
        )
        (source,) = release.sources
        # Kept: same CIIU (merged) and mixed CIIU (activity undetermined, counted once).
        self.assertEqual((source.rows_read, source.rows_admitted, source.organizations), (9, 5, 2))
        # Other differences (name, status) are still conflicting duplicates.
        self.assertEqual(source.rejections, {"conflicting_duplicate": 4})
        self.assertEqual(source.activity_undetermined, 1)
        # One trade name among the establishments is kept; two different ones are not.
        self.assertEqual(source.trade_name_undetermined, 1)
        rows = {row["id"]: row for row in release.organizations}
        self.assertEqual(rows["SYN0000000201001"]["trade_name"], "TIENDA UNO SINTÉTICA")
        self.assertIsNone(rows["SYN0000000202001"]["trade_name"])
        self.assertEqual(set(rows), {"SYN0000000201001", "SYN0000000202001"})
        self.assertEqual(rows["SYN0000000201001"]["v20_group"], "SYN-V20-G")
        self.assertIsNone(rows["SYN0000000202001"]["v20_group"])  # existing «underived» form
        mixed = next(r for r in release.records["SRI-RUC"].values() if r.id == "SYN0000000202001")
        self.assertEqual((mixed.activity_code, mixed.activity_scheme), (None, None))

        # The command line reports only the count; the snapshot keeps both organisations.
        out = self.tmp / "release"
        status, stdout, err = self.cli(*self.build_args(out))
        self.assertEqual((status, err), (0, ""))
        self.assert_no_values(stdout)
        self.assertEqual(json.loads(stdout)["sources"][0]["activity_undetermined"], 1)
        manifest = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["sources"][0]["activity_undetermined"], 1)
        content = from_release(out, "H11-UED-SEL-0.1.0", SEED, h11=self.h11())
        entries = {e["id"]: e for e in json.loads(content)["entries"]}
        self.assertEqual(set(entries), {"SYN0000000201001", "SYN0000000202001"})
        self.assertIsNone(entries["SYN0000000202001"]["v20"])
        self.assertEqual(entries["SYN0000000201001"]["trade"], "TIENDA UNO SINTÉTICA")
        self.assertEqual(manifest["sources"][0]["trade_name_undetermined"], 1)

        # The ordinary rule does not change: mixed activities are a conflicting duplicate.
        write(
            ("SYN0000000202001", "MIXED CIIU", "ACTIVO", "G4711.01"),
            ("SYN0000000202001", "MIXED CIIU", "ACTIVO", "I5610.01"),
            ("SYN0000000203001", "ONE", "ACTIVO", "G4711.01"),
        )
        ordinary = ingest(SourceInput(synthetic_provider(), request))
        self.assertEqual(ordinary.rejections, {"conflicting_duplicate": 2})
        self.assertEqual(ordinary.activity_undetermined, 0)

    def test_h11_still_refuses_natural_persons(self) -> None:
        self.delivery.write_text(
            ",".join(KEPT_COLUMNS[:5]) + "\n"
            "SYN0000000201001,EMPRESA SINTÉTICA S.A.,SOCIEDAD SINTETICA,ACTIVO SINTETICO,G4711.01\n"
            "SYN0000000299001,PERSONA SINTÉTICA,PERSONA NATURAL SINTETICA,ACTIVO SINTETICO,4711\n",
            encoding="utf-8",
        )
        source = SourceInput(
            provider(load_vocabulary(self.vocabulary)), FileRequest(self.delivery, "V1", ON)
        )
        with self.assertRaises(ImportRejected) as caught:
            build("H11-UED-0.1.0", [source], PREC_H11, h11=self.h11())
        self.assertEqual(caught.exception.code, "natural_person_present")

    def test_h11_refuses_paths_inside_the_repository(self) -> None:
        inside = REPO / "h11-must-not-exist"
        status, out, err = self.cli(*self.build_args(inside))
        self.assertEqual((status, err.strip()), (3, "refused: inside_repository"))
        self.assertFalse(inside.exists())
        antecedent = REPO / "scripts" / "h11" / "sri_ruc_vocabulary.json"
        args = self.build_args(self.tmp / "release")
        args[args.index("--vocabulary") + 1] = str(antecedent)
        status, out, err = self.cli(*args)
        self.assertEqual((status, err.strip()), (3, "refused: inside_repository"))

    def test_h11_refuses_other_arguments_and_disabled_vocabularies(self) -> None:
        out = self.tmp / "release"
        for extra in (["--previous", str(self.tmp)], ["--precedence", "SYN-PREC-0.2"]):
            with self.subTest(extra=extra):
                status, _, err = self.cli(*self.build_args(out, *extra))
                self.assertEqual((status, err.strip()), (3, "refused: h11_arguments"))
        self.vocabulary = self.write_vocabulary("disabled.json", enabled=False)
        status, _, err = self.cli(*self.build_args(out))
        self.assertEqual((status, err.strip()), (3, "refused: vocabulary_disabled"))
        self.vocabulary = self.write_vocabulary("nostatus.json", status_values={})
        status, _, err = self.cli(*self.build_args(out))
        self.assertEqual((status, err.strip()), (3, "refused: vocabulary_incomplete"))
        self.assertFalse(out.exists())

    def test_a_status_can_be_inactive_without_suspension_or_closure(self) -> None:
        # 025-H: the owner maps «PASIVO» to inactive, not to a suspension or a closure.
        path = self.write_vocabulary(
            "inactive.json",
            status_values={"ACTIVO SINTETICO": "active", "PASIVO SINTETICO": "inactive"},
        )
        status = load_vocabulary(path).status
        self.assertIs(status["PASIVO SINTETICO"], RegistryStatus.INACTIVE)

    def test_long_legal_names_are_kept_only_in_h11(self) -> None:
        # 025-H: real legal names reach 812 characters; synthetic records keep the 300 limit.
        long = "EMPRESA " + "A" * 800 + " SINTÉTICA"
        record = CanonicalRecord(
            id="SYN0000000101001",
            id_kind="h11_ruc",
            organization_class=OrganizationClass.OTHER_NON_NATURAL,
            legal_name=long,
            registry_status=RegistryStatus.ACTIVE,
        )
        self.assertEqual(record.legal_name, long)
        for kind, ident, name in (
            ("h11_ruc", "SYN0000000101001", "A" * 1001),
            ("synthetic", "SYN0000000101", long),
        ):
            with self.subTest(kind=kind), self.assertRaises(CanonicalError):
                CanonicalRecord(
                    id=ident,
                    id_kind=kind,
                    organization_class=OrganizationClass.OTHER_NON_NATURAL,
                    legal_name=name,
                    registry_status=RegistryStatus.ACTIVE,
                )

    def test_ordinary_build_refuses_a_vocabulary_argument(self) -> None:
        status, _, err = self.cli(
            "build", "--release", "SYN-UED-1.0.0", "--input", "SYN-TAX", str(self.delivery), "V1",
            "2026-12-25", "--vocabulary", str(self.vocabulary), "--out", str(self.tmp / "r"),
        )  # fmt: skip
        self.assertEqual((status, err.strip()), (2, "rejected: h11_arguments"))


if __name__ == "__main__":
    unittest.main()
