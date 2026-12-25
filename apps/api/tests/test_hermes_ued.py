"""HER-08 (ADR-0028, accepted in part for R0/S0): UED providers, canonical model and pipeline.

Synthetic data only. No database, no network. Acceptance tests AC28-01 to AC28-12, AC28-30,
AC28-31, AC28-34 and AC28-35 of the HER-07 design (§9), as applicable to HER-08.
"""

from __future__ import annotations

import ast
import io
import json
import logging
import os
import shutil
import sys
import tempfile
import unicodedata
import unittest
from collections.abc import Iterator
from contextlib import redirect_stderr, redirect_stdout
from dataclasses import replace
from datetime import date
from hashlib import sha256
from pathlib import Path
from typing import Any
from unittest import mock

from themis.hermes.ued import __main__ as cli
from themis.hermes.ued.canonical import (
    CanonicalError,
    CanonicalRecord,
    OrganizationClass,
    Reason,
    RegistryStatus,
    Rejection,
)
from themis.hermes.ued.file_provider import FileProvider
from themis.hermes.ued.normalize import canonical_identifier, legal_form, normalize_name
from themis.hermes.ued.pipeline import ImportRejected, SourceInput, build
from themis.hermes.ued.provider import (
    AcquireRequest,
    Delivery,
    Descriptor,
    FileRequest,
    LicenseStatus,
    Mapped,
    Mode,
)
from themis.hermes.ued.release import (
    ReleaseWriteError,
    current,
    fingerprint,
    publish,
    render,
    verify,
    write,
)
from themis.hermes.ued.sources import TAX_CONTRACT, map_tax, soc_provider, tax_provider

FIXTURES = Path(__file__).resolve().parent / "fixtures" / "ued"
TAX = FIXTURES / "syn-tax-1.csv"
SOC = FIXTURES / "syn-soc-1.csv"
SRC = Path(__file__).resolve().parents[1] / "src"
UED = SRC / "themis" / "hermes" / "ued"
ON = date(2026, 12, 23)
RELEASE = "SYN-UED-1.0.0"
# Values of discarded columns and of rejected rows: they must never reach any output or log.
FORBIDDEN = (
    "QX",
    "REPRESENTANTE",
    "TELÉFONO",
    "DOMICILIO",
    "DIRECCIÓN",
    "CAPITAL SINTÉTICO",
    "CARGO SINTÉTICO",
    "SYN-EXP",
    "PERSONA NATURAL",
    "SYN0000000901",
    "SIN CLASE",
    "SIN REGISTRO",
    "SIN CEROS",
    "SIN MARCA",
    "EN CONFLICTO",
    "INCOMPLETA",
    "TIPO DESCONOCIDO",
)


def tax(path: Path = TAX, version: str = "SYN-TAX-1") -> SourceInput:
    return SourceInput(tax_provider(), FileRequest(path, version, ON))


def soc(path: Path = SOC) -> SourceInput:
    return SourceInput(soc_provider(), FileRequest(path, "SYN-SOC-1", ON))


def by_id(files: dict[str, bytes]) -> dict[str, dict[str, Any]]:
    rows = [json.loads(line) for line in files["organizations.jsonl"].decode().splitlines()]
    return {row["id"]: row for row in rows}


def manifest(files: dict[str, bytes]) -> dict[str, Any]:
    value: dict[str, Any] = json.loads(files["manifest.json"])
    return value


class Workspace(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="ued-test-"))

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def csv(self, name: str, text: str) -> Path:
        path = self.tmp / name
        path.write_bytes(text.encode())
        return path


class NormalizationTest(unittest.TestCase):
    def test_shared_vector_ac28_06(self) -> None:
        vectors = json.loads((FIXTURES / "normalization-vectors.json").read_text("utf-8"))
        for raw, normalized, form in vectors:
            self.assertEqual(normalize_name(raw), normalized, raw)
            self.assertEqual(legal_form(normalized), form, raw)

    def test_identifier_representations_ac28_05(self) -> None:
        self.assertEqual(canonical_identifier("SYN0000000101"), ("SYN0000000101", None))
        self.assertEqual(canonical_identifier(" syn 0000-000.101 "), ("SYN0000000101", None))
        self.assertEqual(canonical_identifier("SYN0000000101002"), ("SYN0000000101", "002"))
        for bad in (
            "SYN101",
            "",
            "0990000000001",
            "SYN00000001010",
            "SYNABCDEFGHIJ",
            "XYZ0000000101",
        ):
            self.assertIsNone(canonical_identifier(bad), bad)

    def test_canonical_record_has_no_natural_person_class(self) -> None:
        self.assertNotIn("natural_person", {member.value for member in OrganizationClass})

    def test_canonical_invariants_fail_with_closed_reasons(self) -> None:
        good = CanonicalRecord(
            id="SYN0000000101",
            organization_class=OrganizationClass.COMPANY,
            legal_name="EMPRESA SINTÉTICA S.A.",
            registry_status=RegistryStatus.ACTIVE,
        )
        cases: dict[Reason, dict[str, Any]] = {
            Reason.INVALID_IDENTIFIER: {"id": "SYN01"},
            Reason.NOT_SYNTHETIC: {"legal_name": "EMPRESA DE PRUEBA S.A."},
            Reason.INVALID_VALUE: {"activity_code": "Z9999", "activity_scheme": "CIIU 4.1"},
        }
        for reason, change in cases.items():
            with self.assertRaises(CanonicalError) as caught:
                replace(good, **change)
            self.assertIs(caught.exception.reason, reason)
            self.assertEqual(str(caught.exception), reason.value)
        with self.assertRaises(CanonicalError):
            replace(good, trade_name="NOMBRE SIN MARCA")


class ReleaseTest(Workspace):
    def setUp(self) -> None:
        super().setUp()
        self.files = render(build(RELEASE, [tax(), soc()]))
        self.orgs = by_id(self.files)
        self.manifest = manifest(self.files)

    def test_reproducible_byte_for_byte_ac28_02(self) -> None:
        again = render(build(RELEASE, [tax(), soc()]))
        self.assertEqual(again, self.files)
        # The order of the inputs does not change the release (O-1).
        self.assertEqual(render(build(RELEASE, [soc(), tax()])), self.files)
        # Pinned: any change of the canonical output is a reviewed change of this test.
        self.assertEqual(fingerprint(self.files), PINNED_FINGERPRINT)

    def test_checksums_and_manifest_pin_every_file(self) -> None:
        for line in self.files["SHA256SUMS"].decode().splitlines():
            digest, name = line.split("  ")
            self.assertEqual(sha256(self.files[name]).hexdigest(), digest)
        for name, digest in self.manifest["files"].items():
            self.assertEqual(sha256(self.files[name]).hexdigest(), digest)
        self.assertEqual(
            sorted(self.files),
            ["SHA256SUMS", "claims.jsonl", "manifest.json", "organizations.jsonl"],
        )

    def test_provenance_and_versions_are_recorded(self) -> None:
        sources = {item["source_code"]: item for item in self.manifest["sources"]}
        self.assertEqual(sources["SYN-TAX"]["input_sha256"], sha256(TAX.read_bytes()).hexdigest())
        contract = sources["SYN-TAX"]["contract"]
        self.assertEqual(contract["version"], "SYN-TAX-CONTRACT-1")
        self.assertEqual(contract["sha256"], TAX_CONTRACT.fingerprint())
        self.assertFalse(contract["minimized"])
        descriptor = sources["SYN-TAX"]["descriptor"]
        self.assertEqual(descriptor["mode"], "P1_file")
        self.assertEqual(descriptor["license_status"], "synthetic")
        self.assertIsNone(descriptor["origin"])
        self.assertIn("terms_verified_on", descriptor)
        self.assertEqual(sources["SYN-SOC"]["obtained_on"], "2026-12-23")
        self.assertEqual(self.manifest["canonical_version"], "UED-CANON v1")
        self.assertEqual(
            self.manifest["normalization"],
            {"version": "UED-NORM-3", "unicode": unicodedata.unidata_version},
        )
        # Sources are ordered by code (O-1).
        self.assertEqual(
            [item["source_code"] for item in self.manifest["sources"]], ["SYN-SOC", "SYN-TAX"]
        )
        self.assertEqual(self.manifest["precedence"]["version"], "SYN-PREC-0.1")
        self.assertEqual(self.manifest["mapping"]["version"], "SYN-MAP-0.1")

    def test_another_input_changes_the_recorded_hash_ac28_02(self) -> None:
        altered = self.csv("tax.csv", TAX.read_text("utf-8") + "\n")
        other = manifest(render(build(RELEASE, [tax(altered), soc()])))
        self.assertNotEqual(
            other["sources"][1]["input_sha256"], self.manifest["sources"][1]["input_sha256"]
        )
        self.assertEqual(other["sources"][1]["source_code"], "SYN-TAX")
        # A blank line does not change the content: the data files stay identical.
        self.assertEqual(other["files"], self.manifest["files"])

    def test_rejections_are_counts_by_closed_reason_ac28_04(self) -> None:
        sources = {item["source_code"]: item for item in self.manifest["sources"]}
        self.assertEqual(
            sources["SYN-TAX"]["rejections"],
            {
                "conflicting_duplicate": 2,
                "excluded_identifier": 1,
                "invalid_identifier": 1,
                "malformed_row": 1,
                "missing_identifier": 1,
                "natural_person": 1,
                "not_synthetic": 1,
                "unknown_class": 1,
            },
        )
        self.assertEqual(
            sources["SYN-SOC"]["rejections"],
            # SYN0000000106 is only in the company registry: no positive classification (V-01).
            {"excluded_identifier": 1, "invalid_value": 1, "unclassified_identifier": 1},
        )
        self.assertEqual(sources["SYN-TAX"]["rows_read"], 26)
        self.assertEqual(sources["SYN-TAX"]["rows_admitted"], 17)
        self.assertEqual(sources["SYN-SOC"]["rows_read"], 8)
        self.assertEqual(sources["SYN-SOC"]["rows_admitted"], 5)

    def test_natural_person_identifiers_are_excluded_from_every_source_ac28_04(self) -> None:
        # SYN0000000901 is a natural person in SYN-TAX and appears as a company in SYN-SOC;
        # SYN0000000902 has an unknown class in one SYN-TAX row and a company class in another.
        self.assertNotIn("SYN0000000901", self.orgs)
        self.assertNotIn("SYN0000000902", self.orgs)
        claims = self.files["claims.jsonl"].decode()
        self.assertNotIn("SYN0000000901", claims)
        self.assertNotIn("SYN0000000902", claims)

    def test_no_personal_or_rejected_value_in_any_output_ac28_03(self) -> None:
        text = b"".join(self.files.values()).decode()
        for forbidden in FORBIDDEN:
            self.assertNotIn(forbidden, text)
        self.assertNotIn("representante", text.lower())
        self.assertNotIn(str(TAX.parent), text)

    def test_same_identifier_in_two_sources_is_one_organization_ac28_07(self) -> None:
        org = self.orgs["SYN0000000101"]
        self.assertEqual(org["sources"], ["SYN-SOC", "SYN-TAX"])
        claims = [
            json.loads(line)
            for line in self.files["claims.jsonl"].decode().splitlines()
            if json.loads(line)["organization"] == "SYN0000000101"
            and json.loads(line)["attribute"] == "legal_name"
        ]
        self.assertEqual({claim["source"] for claim in claims}, {"SYN-SOC", "SYN-TAX"})
        self.assertEqual(org["conflicts"], [])

    def test_conflicting_duplicates_are_rejected_identical_ones_merged_ac28_08(self) -> None:
        self.assertNotIn("SYN0000000904", self.orgs)
        self.assertIn("SYN0000000105", self.orgs)

    def test_homonyms_stay_separate_ac28_09(self) -> None:
        self.assertEqual(
            self.orgs["SYN0000000101"]["legal_name_norm"],
            self.orgs["SYN0000000108"]["legal_name_norm"],
        )
        self.assertNotEqual(
            self.orgs["SYN0000000101"]["legal_form"], self.orgs["SYN0000000103"]["legal_form"]
        )
        self.assertEqual(
            len({"SYN0000000101", "SYN0000000103", "SYN0000000108"} & set(self.orgs)), 3
        )

    def test_missing_identifier_is_never_linked_ac28_10_partial(self) -> None:
        self.assertFalse(any("taller" in org["legal_name_norm"] for org in self.orgs.values()))

    def test_former_names_and_closed_organizations_are_kept_ac28_11_partial(self) -> None:
        self.assertEqual(
            self.orgs["SYN0000000401"]["former_names"], ["FUNDACIÓN SINTÉTICA SALUD BARRIAL"]
        )
        self.assertEqual(self.orgs["SYN0000000104"]["registry_status"], "closed")

    def test_conflicts_are_kept_and_precedence_applied_ac28_12(self) -> None:
        clinic = self.orgs["SYN0000000102"]
        self.assertEqual(clinic["conflicts"], ["activity_code"])
        self.assertEqual(clinic["activity_code"], "Q8610")
        values = {
            claim["source"]: claim["value"]
            for claim in map(json.loads, self.files["claims.jsonl"].decode().splitlines())
            if claim["organization"] == "SYN0000000102" and claim["attribute"] == "activity_code"
        }
        self.assertEqual(values, {"SYN-SOC": "G4772", "SYN-TAX": "Q8610"})
        university = self.orgs["SYN0000000502"]
        self.assertEqual(university["conflicts"], ["organization_class"])
        self.assertEqual(university["organization_class"], "nonprofit")

    def test_classes_establishments_and_groups(self) -> None:
        expected = {
            "SYN0000000101": ("company", "SYN-V18-PRIV"),
            "SYN0000000201": ("public_entity", "SYN-V18-PUB"),
            "SYN0000000301": ("eps_organization", "SYN-V18-EPS"),
            "SYN0000000401": ("nonprofit", "SYN-V18-NFL"),
            "SYN0000000601": ("eps_organization", "SYN-V18-EPS"),
            "SYN0000000602": ("nonprofit", "SYN-V18-NFL"),
            "SYN0000000701": ("other_non_natural", "SYN-V18-OTR"),
        }
        for identifier, (klass, group) in expected.items():
            self.assertEqual(
                (self.orgs[identifier]["organization_class"], self.orgs[identifier]["v18_group"]),
                (klass, group),
            )
        self.assertEqual(self.orgs["SYN0000000301"]["v20_group"], "SYN-V20-K")
        self.assertIsNone(self.orgs["SYN0000000701"]["v20_group"])
        sites = self.orgs["SYN0000000101"]["establishments"]
        self.assertEqual([site["code"] for site in sites], ["001", "002"])
        self.assertEqual({site["province"] for site in sites}, {"SYN-PROV-01", "SYN-PROV-09"})
        self.assertEqual(self.orgs["SYN0000000101"]["registry_province"], "SYN-PROV-01")
        self.assertEqual(
            [site["code"] for site in self.orgs["SYN0000000201"]["establishments"]], ["001", "002"]
        )
        # Only in the company registry, which is no classifier: not published (V-01).
        self.assertNotIn("SYN0000000106", self.orgs)

    def test_nature_never_comes_from_the_name(self) -> None:
        self.assertEqual(self.orgs["SYN0000000501"]["organization_class"], "public_entity")
        self.assertEqual(self.orgs["SYN0000000502"]["organization_class"], "nonprofit")


class NegativeTest(Workspace):
    def assert_rejected(self, inputs: list[SourceInput], code: str) -> ImportRejected:
        with self.assertRaises(ImportRejected) as caught:
            build(RELEASE, inputs)
        self.assertEqual(caught.exception.code, code)
        return caught.exception

    def test_natural_person_is_rejected_before_any_other_column(self) -> None:
        for klass, reason in (("pna", Reason.NATURAL_PERSON), ("ZZZ", Reason.UNKNOWN_CLASS)):
            row = RecordingRow({column: "SYN" for column in TAX_CONTRACT.admitted})
            row.update({"clase_contribuyente": klass, "id_SYN": "SYN0000000901"})
            rejection = map_tax(row)
            assert isinstance(rejection, Rejection)
            self.assertEqual(rejection, Rejection(reason))
            # The class is read first; only the identifier is read afterwards, to exclude it.
            self.assertEqual(row.read, ["clase_contribuyente", "id_SYN"])
            self.assertEqual(rejection.excluded_id, "SYN0000000901")
            self.assertNotIn("SYN0000000901", repr(rejection))

    def test_non_synthetic_licence_is_refused_without_acquiring_ac28_01(self) -> None:
        for status in (LicenseStatus.PERMITTED, LicenseStatus.UNVERIFIED, LicenseStatus.REVOKED):
            provider = Untouchable(replace(tax_provider().describe(), license_status=status))
            self.assert_rejected(
                [SourceInput(provider, FileRequest(TAX, "v", ON))], "descriptor_license"
            )

    def test_p2_p3_and_incomplete_descriptors_stay_disabled_ac28_31(self) -> None:
        base = tax_provider().describe()
        cases = {
            "descriptor_mode_not_enabled": replace(
                base, mode=Mode.DISTRIBUTION, origin="https://x.invalid"
            ),
            "descriptor_terms": replace(base, terms_reference=" "),
            "descriptor_identity": replace(base, institution=" "),
            "descriptor_contract": replace(base, source_code="SYN-OTHER"),
            "descriptor_origin": replace(base, origin="https://x.invalid"),
            "descriptor_source_code": replace(base, source_code="REAL-TAX"),
        }
        for code, descriptor in cases.items():
            provider = Untouchable(descriptor)
            self.assert_rejected([SourceInput(provider, FileRequest(TAX, "v", ON))], code)
        service = replace(base, mode=Mode.SERVICE, origin="https://x.invalid")
        self.assertIn("mode_not_enabled", service.violations())
        self.assertIn("identity", replace(base, dataset="").violations())
        # A real licence also needs a minimised contract.
        self.assertIn(
            "not_minimized", replace(base, license_status=LicenseStatus.PERMITTED).violations()
        )

    def test_invalid_source_code_is_never_echoed_o5(self) -> None:
        provider = Untouchable(replace(tax_provider().describe(), source_code="REAL-TAX"))
        error = self.assert_rejected(
            [SourceInput(provider, FileRequest(TAX, "v", ON))], "descriptor_source_code"
        )
        self.assertIsNone(error.source_code)
        self.assertNotIn("REAL", str(error))

    def test_unknown_column_rejects_the_whole_file_ac28_03_ac28_35(self) -> None:
        header, *rows = TAX.read_text("utf-8").splitlines()
        path = self.csv(
            "tax.csv", "\n".join([header + ",cedula_SINTETICA", *(r + ",X" for r in rows)])
        )
        self.assert_rejected([tax(path), soc()], "header")

    def test_contract_violations(self) -> None:
        header = ",".join(TAX_CONTRACT.required)
        invalid_utf8 = self.tmp / "a.csv"
        invalid_utf8.write_bytes(header.encode() + b"\n\xff\xfe\n")
        cases = {
            "encoding": invalid_utf8,
            "empty": self.csv("b.csv", ""),
            "header": self.csv("c.csv", "id_SYN,id_SYN\n"),
        }
        for code, path in cases.items():
            self.assert_rejected([tax(path)], code)
        self.assert_rejected(
            [tax(self.csv("d.csv", header + "\nSYN\x000000000101,X,SOC,ACT\n"))], "encoding"
        )
        self.assert_rejected([tax(self.csv("e.csv", "razon_social,estado\n"))], "header")
        small = replace(tax_provider().describe(), contract=replace(TAX_CONTRACT, max_rows=2))
        self.assert_rejected(
            [SourceInput(FileProvider(small, map_tax), FileRequest(TAX, "v", ON))], "too_many_rows"
        )
        tiny = replace(tax_provider().describe(), contract=replace(TAX_CONTRACT, max_bytes=10))
        self.assert_rejected(
            [SourceInput(FileProvider(tiny, map_tax), FileRequest(TAX, "v", ON))], "too_large"
        )
        self.assert_rejected([tax(self.csv("f.csv", header + '\n"SYN,"x\n'))], "csv_syntax")

    def test_a_source_without_admitted_rows_is_rejected(self) -> None:
        header = ",".join(TAX_CONTRACT.required)
        self.assert_rejected(
            [tax(self.csv("g.csv", header + "\nSYN0000000101,X,PNA,ACT\n"))], "no_admitted_rows"
        )

    def test_release_level_refusals(self) -> None:
        with self.assertRaises(ImportRejected) as caught:
            build("UED-1", [tax()])
        self.assertEqual(caught.exception.code, "release_code")
        self.assert_rejected([tax(), tax()], "duplicate_source")
        self.assert_rejected([], "no_sources")
        self.assert_rejected(
            [SourceInput(tax_provider(), FileRequest(TAX, "bad version!", ON))],
            "provider_published_version",
        )

    def test_failure_midway_leaves_nothing_ac28_34(self) -> None:
        target = self.tmp / "release"
        for provider in (FailingProvider(after=3), FailingProvider(after=0, during_acquire=True)):
            with self.assertRaises(ImportRejected) as caught:
                write(
                    build(RELEASE, [tax(), SourceInput(provider, FileRequest(SOC, "v", ON))]),
                    target,
                )
            self.assertNotIn("SECRETO", str(caught.exception))
            # The original exception, which carries values, is not even kept as context (O-5).
            self.assertIsNone(caught.exception.__context__)
            self.assertIsNone(caught.exception.__cause__)
        self.assertEqual(sorted(path.name for path in self.tmp.iterdir()), [])

    def test_write_refuses_an_existing_target(self) -> None:
        release = build(RELEASE, [tax(), soc()])
        target = self.tmp / "release"
        digest = write(release, target)
        self.assertEqual(digest, sha256((target / "manifest.json").read_bytes()).hexdigest())
        self.assertEqual(verify(target), digest)
        with self.assertRaises(ReleaseWriteError) as caught:
            write(release, target)
        self.assertEqual(caught.exception.code, "target_exists")
        self.assertEqual([path.name for path in self.tmp.iterdir()], ["release"])

    def test_failure_during_write_leaves_nothing_ac28_34(self) -> None:
        release = build(RELEASE, [tax(), soc()])
        target = self.tmp / "release"
        with (
            mock.patch("themis.hermes.ued.release.os.fsync", FailAfter(2)),
            self.assertRaises(ReleaseWriteError) as caught,
        ):
            write(release, target)
        self.assertEqual(caught.exception.code, "write_failed")
        self.assertIsNone(caught.exception.__context__)
        self.assertEqual(list(self.tmp.iterdir()), [])

    def test_missing_parent_is_a_closed_code_without_path_o2(self) -> None:
        release = build(RELEASE, [tax(), soc()])
        with self.assertRaises(ReleaseWriteError) as caught:
            write(release, self.tmp / "no" / "such" / "release")
        self.assertEqual(caught.exception.code, "write_failed")
        self.assertNotIn(str(self.tmp), str(caught.exception))

    def test_publish_keeps_the_previous_version_on_failure(self) -> None:
        root = self.tmp / "catalogue"
        first = build(RELEASE, [tax(), soc()])
        digest = publish(first, root)
        self.assertEqual(current(root), (RELEASE, digest))
        second = build("SYN-UED-1.0.1", [tax()])
        # Fails on the CURRENT pointer: after the four release files, or when replacing it.
        for failing, calls in (("fsync", 4), ("replace", 0)):
            with (
                mock.patch(f"themis.hermes.ued.release.os.{failing}", FailAfter(calls)),
                self.assertRaises(ReleaseWriteError),
            ):
                publish(second, root)
            # Previous version current and intact; no trace of the failed one.
            self.assertEqual(current(root), (RELEASE, digest))
            self.assertEqual(sorted(p.name for p in (root / "releases").iterdir()), [RELEASE])
            self.assertEqual(sorted(p.name for p in root.iterdir()), ["CURRENT", "releases"])
        with self.assertRaises(ReleaseWriteError) as caught:
            publish(first, root)
        self.assertEqual(caught.exception.code, "target_exists")
        newer = publish(second, root)
        self.assertEqual(current(root), ("SYN-UED-1.0.1", newer))
        self.assertEqual(verify(root / "releases" / RELEASE), digest)
        # A tampered version is detected.
        (root / "releases" / "SYN-UED-1.0.1" / "claims.jsonl").write_bytes(b"")
        with self.assertRaises(ReleaseWriteError) as caught:
            current(root)
        self.assertEqual(caught.exception.code, "invalid_release")

    def test_only_regular_files_are_read_o4(self) -> None:
        self.assert_rejected([tax(self.tmp)], "provider_not_regular_file")
        self.assert_rejected([tax(self.tmp / "missing.csv")], "provider_unreadable")
        if hasattr(os, "mkfifo"):
            fifo = self.tmp / "fifo"
            os.mkfifo(fifo)
            self.assert_rejected([tax(fifo)], "provider_not_regular_file")

    def test_company_registry_rejects_an_establishment_suffix_o7(self) -> None:
        header = "id_SYN,razon_social,tipo_compania,situacion_legal\n"
        path = self.csv(
            "soc.csv",
            header + "SYN0000000101001,EMPRESA SINTÉTICA S.A.,SA,ACTIVA\n"
            "SYN0000000102,EMPRESA SINTÉTICA DOS S.A.,SA,ACTIVA\n",
        )
        # The company registry needs the classifier in the same release (L-H9-1).
        sources = manifest(render(build(RELEASE, [tax(), soc(path)])))["sources"]
        self.assertEqual(sources[0]["source_code"], "SYN-SOC")
        self.assertEqual(sources[0]["rejections"], {"invalid_value": 1})

    def test_exclusion_needs_no_other_row_of_the_same_source(self) -> None:
        header = "id_SYN,razon_social,clase_contribuyente,estado\n"
        path = self.csv(
            "tax.csv",
            header + "SYN0000000106,PERSONA SINTÉTICA,PNA,ACT\n"
            "SYN0000000101,EMPRESA SINTÉTICA S.A.,SOC,ACT\n",
        )
        orgs = by_id(render(build(RELEASE, [tax(path), soc()])))
        # SYN0000000106 is a company only in SYN-SOC, but SYN-TAX declares a natural person.
        self.assertNotIn("SYN0000000106", orgs)
        self.assertIn("SYN0000000101", orgs)

    def test_a_source_left_empty_by_exclusion_is_rejected(self) -> None:
        header = "id_SYN,razon_social,clase_contribuyente,estado\n"
        path = self.csv("tax.csv", header + "SYN0000000106,PERSONA SINTÉTICA,PNA,ACT\n")
        soc_only = self.csv(
            "soc.csv",
            "id_SYN,razon_social,tipo_compania,situacion_legal\n"
            "SYN0000000106,EMPRESA SINTÉTICA S.A.S.,SAS,ACTIVA\n",
        )
        error = self.assert_rejected([tax(path), soc(soc_only)], "no_admitted_rows")
        self.assertEqual(error.source_code, "SYN-SOC")

    def test_delivery_repr_hides_content(self) -> None:
        delivery = tax_provider().acquire(FileRequest(TAX, "v", ON))
        self.assertNotIn("SINTÉTICA", repr(delivery))
        self.assertEqual(delivery.origin, "operator_file")


class MinimizedSourceTest(Workspace):
    """Pre-minimised sources (D28-04; verification of HER-08 §5), with synthetic data only."""

    HEADER = "id_SYN,razon_social,clase_contribuyente,estado\n"

    def minimized(self, text: str) -> SourceInput:
        contract = replace(TAX_CONTRACT, discarded=(), minimized=True)
        descriptor = replace(tax_provider().describe(), contract=contract)
        path = self.csv("min.csv", self.HEADER + text)
        return SourceInput(FileProvider(descriptor, map_tax), FileRequest(path, "v", ON))

    def test_minimized_contract_declares_no_discarded_column(self) -> None:
        with self.assertRaises(ValueError):
            replace(TAX_CONTRACT, minimized=True)

    def test_clean_minimized_source_is_admitted(self) -> None:
        release = build(RELEASE, [self.minimized("SYN0000000101,EMPRESA SINTÉTICA S.A.,SOC,ACT\n")])
        self.assertTrue(manifest(render(release))["sources"][0]["contract"]["minimized"])

    def test_natural_person_or_unknown_class_rejects_the_delivery(self) -> None:
        good = "SYN0000000101,EMPRESA SINTÉTICA S.A.,SOC,ACT\n"
        for row, code in (
            ("SYN0000000102,PERSONA SINTÉTICA,PNA,ACT\n", "natural_person_present"),
            ("SYN0000000102,EMPRESA SINTÉTICA,ZZZ,ACT\n", "unknown_class_present"),
        ):
            with self.assertRaises(ImportRejected) as caught:
                build(RELEASE, [self.minimized(good + row)])
            self.assertEqual(caught.exception.code, code)

    def test_a_personal_column_fails_the_header(self) -> None:
        contract = replace(TAX_CONTRACT, discarded=(), minimized=True)
        descriptor = replace(tax_provider().describe(), contract=contract)
        path = self.csv(
            "min.csv",
            "id_SYN,razon_social,clase_contribuyente,estado,telefono_SINTETICO\n"
            "SYN0000000101,EMPRESA SINTÉTICA S.A.,SOC,ACT,TELÉFONO SINTÉTICO QX\n",
        )
        with self.assertRaises(ImportRejected) as caught:
            build(
                RELEASE,
                [SourceInput(FileProvider(descriptor, map_tax), FileRequest(path, "v", ON))],
            )
        self.assertEqual(caught.exception.code, "header")


class LogTest(Workspace):
    def test_logs_carry_only_codes_and_counts(self) -> None:
        with self.assertLogs("themis.hermes.ued", level=logging.INFO) as logs:
            build(RELEASE, [tax(), soc()])
            with self.assertRaises(ImportRejected):
                build(RELEASE, [tax(self.csv("bad.csv", "id_SYN\n"))])
        text = "\n".join(logs.output)
        self.assertIn("organizations=", text)
        self.assertIn("reason=header", text)
        for forbidden in (*FORBIDDEN, "SINTÉTICA", "SYN0000", str(self.tmp)):
            self.assertNotIn(forbidden, text)

    def test_cli_prints_only_codes_counts_and_fingerprint(self) -> None:
        out, err = io.StringIO(), io.StringIO()
        target = self.tmp / "release"
        args = [
            "build",
            "--release",
            RELEASE,
            "--input",
            "SYN-TAX",
            str(TAX),
            "SYN-TAX-1",
            "2026-12-23",
            "--input",
            "SYN-SOC",
            str(SOC),
            "SYN-SOC-1",
            "2026-12-23",
            "--out",
            str(target),
        ]
        unknown = [
            "build",
            "--release",
            RELEASE,
            "--input",
            "SYN-REAL",
            str(TAX),
            "v",
            "2026-12-23",
            "--out",
            str(self.tmp / "other"),
        ]
        bad_date = [*args[:7], "23-12-2026", *args[8:-1], str(self.tmp / "other")]
        no_parent = [*args[:-1], str(self.tmp / "no" / "such" / "release")]
        rooted = [*args[:-2], "--root", str(self.tmp / "catalogue")]
        with redirect_stdout(out), redirect_stderr(err):
            self.assertEqual(cli.main(args), 0)
            self.assertEqual(cli.main(args), 3)
            self.assertEqual(cli.main(unknown), 2)
            self.assertEqual(cli.main(bad_date), 2)
            self.assertEqual(cli.main(no_parent), 3)
        self.assertIn("refused: write_failed", err.getvalue())
        self.assertNotIn(str(self.tmp), out.getvalue() + err.getvalue())
        self.assertEqual(sorted(path.name for path in self.tmp.iterdir()), ["release"])
        with redirect_stdout(io.StringIO()) as rooted_out:
            self.assertEqual(cli.main(rooted), 0)
        self.assertEqual(json.loads(rooted_out.getvalue())["fingerprint"], PINNED_FINGERPRINT)
        summary = json.loads(out.getvalue())
        self.assertEqual(summary["fingerprint"], PINNED_FINGERPRINT)
        for forbidden in (*FORBIDDEN, "SINTÉTICA", "SYN0000", str(FIXTURES)):
            self.assertNotIn(forbidden, out.getvalue() + err.getvalue())


class RecordingRow(dict[str, str]):
    """A row that records which columns were read, in order."""

    def __init__(self, values: dict[str, str]) -> None:
        super().__init__(values)
        self.read: list[str] = []

    def __getitem__(self, key: str) -> str:
        self.read.append(key)
        return super().__getitem__(key)

    def get(self, key: str, default: Any = None) -> Any:
        self.read.append(key)
        return super().get(key, default)


class FailAfter:
    """Replacement for a file-system call that fails after ``calls`` successful calls."""

    def __init__(self, calls: int) -> None:
        self.calls = calls
        self.real: dict[str, Any] = {"fsync": os.fsync, "replace": os.replace}

    def __call__(self, *args: Any) -> None:
        if self.calls == 0:
            raise OSError("SECRETO /ruta/personal")
        self.calls -= 1
        (self.real["fsync"] if len(args) == 1 else self.real["replace"])(*args)


class Untouchable:
    """A provider whose data must never be read."""

    def __init__(self, descriptor: Descriptor) -> None:
        self.descriptor = descriptor

    def describe(self) -> Descriptor:
        return self.descriptor

    def acquire(self, request: AcquireRequest) -> Delivery:
        raise AssertionError("acquired a disabled source")

    def map(self, delivery: Delivery) -> Iterator[Mapped]:
        raise AssertionError("mapped a disabled source")


class FailingProvider:
    """SYN-SOC that fails after ``after`` rows, with a value-bearing message."""

    def __init__(self, after: int, during_acquire: bool = False) -> None:
        self.inner = soc_provider()
        self.after = after
        self.during_acquire = during_acquire

    def describe(self) -> Descriptor:
        return self.inner.describe()

    def acquire(self, request: AcquireRequest) -> Delivery:
        if self.during_acquire:
            raise OSError("SECRETO SYN0000000101")
        return self.inner.acquire(request)

    def map(self, delivery: Delivery) -> Iterator[Mapped]:
        for index, item in enumerate(self.inner.map(delivery)):
            if index == self.after:
                raise RuntimeError("SECRETO COMERCIAL SINTÉTICA")
            yield item


def _imports(path: Path, source: str | None = None) -> Iterator[str]:
    """Absolute names of every import, relative ones resolved (O-12)."""
    tree = ast.parse(source if source is not None else path.read_text(encoding="utf-8"))
    # Package of the module: for both ``x/y.py`` and ``x/__init__.py`` it is ``x``.
    package = list(path.relative_to(SRC).with_suffix("").parts)[:-1]
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            yield from (alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            base = package[: len(package) - node.level + 1] if node.level else []
            module = ".".join([*base, *([node.module] if node.module else [])])
            yield module
            if not node.module:
                yield from (f"{module}.{alias.name}" for alias in node.names)


def _calls(path: Path) -> Iterator[tuple[str, ast.Call]]:
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Call):
            func = node.func
            name = func.attr if isinstance(func, ast.Attribute) else getattr(func, "id", "")
            yield name, node


class ArchitectureTest(unittest.TestCase):
    def test_ued_uses_only_the_standard_library_and_itself(self) -> None:
        for path in UED.rglob("*.py"):
            for name in _imports(path):
                self.assertTrue(
                    name.partition(".")[0] in sys.stdlib_module_names
                    or name == "__future__"
                    or name.startswith("themis.hermes.ued"),
                    f"{path.name}: {name}",
                )

    def test_adapters_never_write_ac28_30(self) -> None:
        for name in (
            "provider.py",
            "contract.py",
            "file_provider.py",
            "sources.py",
            "canonical.py",
            "normalize.py",
            "simulated.py",
            "sri_ruc.py",
            "h11.py",
        ):
            path = UED / name
            imported = set(_imports(path))
            self.assertFalse(
                imported & {"themis.hermes.ued.pipeline", "themis.hermes.ued.release"}, name
            )
            writers = {
                "write_bytes",
                "write_text",
                "write",
                "writelines",
                "truncate",
                "mkdir",
                "makedirs",
                "mkdtemp",
                "mkstemp",
                "rename",
                "replace",
                "rmtree",
                "rmdir",
                "remove",
                "unlink",
                "touch",
                "copy",
                "copy2",
                "copyfile",
                "copytree",
                "move",
                "symlink_to",
                "hardlink_to",
                "fdopen",
            }
            for call, node in _calls(path):
                self.assertNotIn(call, writers, f"{name}: {call}")
                if call == "open":
                    # Reading only: a literal "rb" mode and nothing else.
                    modes = [arg.value for arg in node.args if isinstance(arg, ast.Constant)]
                    self.assertEqual((modes, node.keywords), (["rb"], []), name)

    def test_nothing_outside_the_package_uses_it(self) -> None:
        # No HTTP route, no research consumer, no wiring in core (HER-08 scope).
        for path in (SRC / "themis").rglob("*.py"):
            # The disposable-profile store (HER-09) is its only consumer, itself unused.
            if path.is_relative_to(UED) or path == SRC / "themis" / "hermes" / "ued_store.py":
                continue
            for name in _imports(path):
                self.assertFalse(name.startswith("themis.hermes.ued"), str(path.relative_to(SRC)))

    def test_no_network_or_database_module(self) -> None:
        banned = {
            "socket",
            "http",
            "urllib",
            "ssl",
            "ftplib",
            "smtplib",
            "sqlite3",
            "subprocess",
            "asyncio",
            "multiprocessing",
            "importlib",
            "ctypes",
            "selectors",
            "xmlrpc",
        }
        dynamic = {"__import__", "eval", "exec", "system", "popen", "fork", "spawnv", "execv"}
        for path in UED.rglob("*.py"):
            for name in _imports(path):
                # HER-09 exception: only the loopback simulators, only through http.client.
                if path.name == "simulated.py" and name == "http.client":
                    continue
                self.assertNotIn(name.partition(".")[0], banned, f"{path.name}: {name}")
            for call, _ in _calls(path):
                self.assertNotIn(call, dynamic, f"{path.name}: {call}")

    def test_import_resolution_sees_relative_imports(self) -> None:
        # Guard for the guard: relative imports resolve to their absolute names.
        source = "from . import pipeline\nfrom ..ued import release\nfrom .. import dike\n"
        names = set(_imports(SRC / "themis" / "hermes" / "x.py", source))
        self.assertTrue({"themis.hermes.pipeline", "themis.ued", "themis.dike"} <= names, names)


# Fingerprint of the fixture release (manifest SHA-256), UED-RELEASE v2 with Unicode 15.1.0.
# HER-08 block 0 (before: ea150fad... in 93d3705). Review any change before updating it.
# HER-10a (O-15): UED-NORM-3 only changes the version recorded in the manifest; with the old
# label the same data give 51447a48…7354 (V-01 of HER-09, closure of HER-08). Earlier
# references: f903fea5…ed7f (1f697f3, 65c1009) and ea150fad…a535 (93d3705).
PINNED_FINGERPRINT = "fee84cc68e0b6b5511de24b5feba1b102138a5478a08cde7f66b1cf00db2c95c"


if __name__ == "__main__":
    unittest.main()
