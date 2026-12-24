"""HER-09 (ADR-0028, accepted in part for R0/S0): sources, generator, history, transition, P2/P3.

Synthetic data only, no database. P2 and P3 run against a server on 127.0.0.1 started by the
test itself; nothing leaves the machine. Storage is tested in test_hermes_ued_store.py.
"""

from __future__ import annotations

import ast
import gzip
import json
import shutil
import tempfile
import threading
import time
import unittest
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import replace
from datetime import date
from hashlib import sha256
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

from themis.hermes.ued.canonical import OrganizationClass, Reason
from themis.hermes.ued.generator import generate, universe
from themis.hermes.ued.measure import measure
from themis.hermes.ued.normalize import is_synthetic_name
from themis.hermes.ued.pipeline import (
    PREC_0_1,
    PREC_0_2,
    PREC_0_3,
    ImportRejected,
    PrecedenceSet,
    PreviousRelease,
    SourceInput,
    assemble,
    build,
    check_release,
    ingest,
)
from themis.hermes.ued.provider import (
    Descriptor,
    DistributionRequest,
    FileRequest,
    LicenseStatus,
    Mode,
    ServiceBatchRequest,
)
from themis.hermes.ued.release import fingerprint, render
from themis.hermes.ued.simulated import DistributionProvider, ServiceProvider
from themis.hermes.ued.sources import MAPPERS, PROVIDERS
from themis.hermes.ued.transition import compare

ON = date(2026, 12, 23)
SIZE = 200
SOURCES = ("SYN-TAX", "SYN-SOC", "SYN-EPS", "SYN-NFL", "SYN-PUB", "SYN-HEALTH")
MINIMIZED = ("SYN-EPS", "SYN-NFL", "SYN-PUB", "SYN-HEALTH", "SYN-TAX2", "SYN-SOC2")
# All-minimised set of SYN-PREC-0.3: SYN-TAX2 and SYN-SOC2 replace SYN-TAX and SYN-SOC.
SWITCHED = ("SYN-TAX2", "SYN-PUB", "SYN-EPS", "SYN-NFL", "SYN-SOC2", "SYN-HEALTH")
SRC = Path(__file__).resolve().parents[1] / "src"
UED = SRC / "themis" / "hermes" / "ued"
# Generated deliveries and the 1.0.0 release of SIZE organisations (Unicode 15.1.0). The release
# with UED-NORM-3 (HER-10a); with the UED-NORM-2 label the same data give 427dc8ff…fd2f.
PINNED_GENERATOR = "6990e98b8fb7cc7c69db703ae55fbcae232d4c096440e15e08e75ff16e088707"
PINNED_RELEASE = "46855785b70f3b9ed5f7a278c3c096b861148ded6e32980c5ef8bc688483c1f3"


class Workspace(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="ued-her09-"))

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def inputs(self, edition: str, sources: tuple[str, ...] = SOURCES) -> list[SourceInput]:
        files = generate(SIZE, edition)
        result = []
        for code in sources:
            path = self.tmp / f"{edition}-{code}.csv"
            if not path.exists():
                path.write_bytes(files[code])
            result.append(SourceInput(PROVIDERS[code](), FileRequest(path, f"{code}-1", ON)))
        return result

    def csv(self, name: str, text: str) -> Path:
        path = self.tmp / name
        path.write_bytes(text.encode())
        return path


def generated_digest(size: int = SIZE) -> str:
    files = generate(size, "1.0.0")
    return sha256(b"".join(code.encode() + files[code] for code in sorted(files))).hexdigest()


class GeneratorTest(unittest.TestCase):
    def test_deterministic_and_pinned(self) -> None:
        self.assertEqual(generate(SIZE, "1.0.0"), generate(SIZE, "1.0.0"))
        self.assertEqual(generated_digest(), PINNED_GENERATOR)

    def test_only_synthetic_values(self) -> None:
        for org in universe(SIZE, "1.1.0"):
            self.assertRegex(org.identifier, r"^SYN1[0-9]{9}$")
            self.assertTrue(is_synthetic_name(org.name))
            if org.trade_name:
                self.assertTrue(is_synthetic_name(org.trade_name))

    def test_minimised_sources_have_no_natural_person(self) -> None:
        files = generate(SIZE, "1.0.0")
        for code in MINIMIZED:
            self.assertNotIn("PERSONA NATURAL", files[code].decode(), code)
        self.assertIn("PERSONA NATURAL", files["SYN-TAX"].decode())

    def test_editions_differ_by_planned_changes_only(self) -> None:
        old = {org.identifier: org for org in universe(SIZE, "1.0.0")}
        new = {org.identifier: org for org in universe(SIZE, "1.1.0")}
        self.assertTrue(set(new) - set(old))  # new organisations
        self.assertTrue(set(old) - set(new))  # disappeared organisations
        renamed = [key for key in set(old) & set(new) if old[key].name != new[key].name]
        self.assertTrue(renamed)
        self.assertTrue(all(old[key].klass == new[key].klass for key in set(old) & set(new)))

    def test_invalid_parameters(self) -> None:
        for size, edition in ((0, "1.0.0"), (10, "2.0.0")):
            with self.assertRaises(ValueError):
                list(universe(size, edition))


class SourcesTest(Workspace):
    def test_every_class_and_sources_ac28_07(self) -> None:
        release = build("SYN-UED-1.0.0", self.inputs("1.0.0"), PREC_0_2)
        classes = {item["organization_class"] for item in release.organizations}
        self.assertEqual(
            classes,
            {"company", "public_entity", "eps_organization", "nonprofit", "other_non_natural"},
        )
        sources = {source for item in release.organizations for source in item["sources"]}
        self.assertEqual(sources, set(SOURCES))
        self.assertTrue(any(len(item["sources"]) >= 3 for item in release.organizations))
        self.assertEqual(fingerprint(render(release)), PINNED_RELEASE)

    def test_unlinked_establishments_are_only_counted_ac28_10(self) -> None:
        release = build("SYN-UED-1.0.0", self.inputs("1.0.0"), PREC_0_2)
        health = next(s for s in release.sources if s.descriptor.source_code == "SYN-HEALTH")
        self.assertGreater(health.rejections[Reason.UNLINKED_ESTABLISHMENT.value], 0)
        linked = sum(1 for item in release.organizations if "SYN-HEALTH" in item["sources"])
        self.assertEqual(linked, health.organizations)

    def test_minimised_source_rejects_a_natural_person(self) -> None:
        header = ",".join(PROVIDERS["SYN-HEALTH"]().describe().contract.admitted)
        path = self.csv(
            "health.csv",
            header + "\nSYN0000000101,001,CLÍNICA SINTÉTICA S.A.,PRI,ACT,MAT,ABI,,\n"
            "SYN0000000102,001,CONSULTORIO SINTÉTICO,PNA,ACT,MAT,ABI,,\n",
        )
        with self.assertRaises(ImportRejected) as caught:
            build(
                "SYN-UED-1.0.0",
                [SourceInput(PROVIDERS["SYN-HEALTH"](), FileRequest(path, "v", ON))],
                PREC_0_2,
            )
        self.assertEqual(caught.exception.code, "natural_person_present")

    def test_new_sources_need_a_precedence_covering_them(self) -> None:
        with self.assertRaises(ImportRejected) as caught:
            build("SYN-UED-1.0.0", self.inputs("1.0.0", ("SYN-TAX", "SYN-EPS")))
        self.assertEqual(caught.exception.code, "no_precedence")


class HistoryTest(Workspace):
    def releases(self) -> tuple[Any, Any]:
        first = build("SYN-UED-1.0.0", self.inputs("1.0.0"), PREC_0_2)
        files = render(first)
        previous = PreviousRelease(first.code, fingerprint(files), first.organizations)
        second = build("SYN-UED-1.1.0", self.inputs("1.1.0"), PREC_0_2, previous)
        return first, second

    def test_renames_closures_and_absences_ac28_11(self) -> None:
        first, second = self.releases()
        old = {item["id"]: item for item in first.organizations}
        new = {item["id"]: item for item in second.organizations}
        renamed = [item for item in new.values() if "renamed" in item["history"]]
        self.assertTrue(renamed)
        for item in renamed:
            self.assertIn(old[item["id"]]["legal_name"], item["former_names"])
        carried = [new[key] for key in second.carried]
        self.assertTrue(carried)
        for item in carried:
            self.assertEqual((item["registry_status"], item["sources"]), ("closed", []))
            self.assertEqual(item["last_seen_in"], "SYN-UED-1.0.0")
            self.assertTrue(all(site["status"] == "closed" for site in item["establishments"]))
        manifest = json.loads(render(second)["manifest.json"])
        self.assertEqual(manifest["previous"]["release"], "SYN-UED-1.0.0")
        self.assertEqual(manifest["counts"]["history"]["absent_from_sources"], len(carried))

    def test_previous_release_is_not_rewritten(self) -> None:
        first, _ = self.releases()
        self.assertEqual(
            render(first), render(build("SYN-UED-1.0.0", self.inputs("1.0.0"), PREC_0_2))
        )

    def test_excluded_identifiers_are_never_carried(self) -> None:
        first, _ = self.releases()
        person = next(o for o in universe(SIZE, "1.0.0") if o.klass == "PNA").identifier
        fake = {**first.organizations[0], "id": person}
        previous = PreviousRelease("SYN-UED-0.9.0", "c" * 64, (*first.organizations, fake))
        second = build("SYN-UED-1.1.0", self.inputs("1.1.0"), PREC_0_2, previous)
        self.assertNotIn(person, {item["id"] for item in second.organizations})


class ClassificationTest(Workspace):
    """L-H9-1: positive classification and fail-closed rejection before any acquisition."""

    MIXED = PrecedenceSet(
        "SYN-PREC-9.9",
        {attribute: ("SYN-TAX2", "SYN-SOC") for attribute in PREC_0_1.order},
    )

    def missing(self, code: str) -> SourceInput:
        # Never read: a rejection here proves the check ran before any acquisition.
        return SourceInput(PROVIDERS[code](), FileRequest(self.tmp / "absent.csv", "v", ON))

    def assert_no_classifier(self, inputs: list[SourceInput], precedence: PrecedenceSet) -> None:
        with self.assertRaises(ImportRejected) as caught:
            build("SYN-UED-1.0.0", inputs, precedence)
        self.assertEqual(
            (caught.exception.code, caught.exception.source_code), ("no_classifier", None)
        )

    def test_minimised_authority_with_a_source_not_minimised_is_refused(self) -> None:
        self.assert_no_classifier([self.missing("SYN-TAX2"), self.missing("SYN-SOC")], self.MIXED)
        # Also when the deliveries are valid and the incompatible set is assembled directly.
        ingested = [ingest(entry) for entry in self.inputs("1.0.0", ("SYN-TAX2", "SYN-SOC"))]
        with self.assertRaises(ImportRejected) as caught:
            assemble("SYN-UED-1.0.0", ingested, self.MIXED)
        self.assertEqual(caught.exception.code, "no_classifier")

    def test_absence_of_natural_persons_is_not_proof(self) -> None:
        # The company registry alone states no natural person at all: it is not admitted.
        self.assert_no_classifier([self.missing("SYN-SOC")], PREC_0_1)
        # Nor when it heads the class precedence over the classifier.
        soc_first = PrecedenceSet(
            "SYN-PREC-9.8", {attribute: ("SYN-SOC", "SYN-TAX") for attribute in PREC_0_1.order}
        )
        self.assert_no_classifier([self.missing("SYN-TAX"), self.missing("SYN-SOC")], soc_first)
        # A changed classifier contract is no longer a declared classifier.
        changed = replace(PROVIDERS["SYN-TAX"]().describe().contract, version="SYN-TAX-CONTRACT-9")
        provider = PROVIDERS["SYN-TAX"]()
        descriptor = replace(provider.describe(), contract=changed)
        renamed = SourceInput(
            type(provider)(descriptor, MAPPERS["SYN-TAX"]),
            FileRequest(self.tmp / "absent.csv", "v", ON),
        )
        self.assert_no_classifier([renamed, self.missing("SYN-SOC")], PREC_0_1)
        columns = replace(
            PROVIDERS["SYN-TAX"]().describe().contract,
            admitted=PROVIDERS["SYN-TAX"]().describe().contract.admitted[:-1],
        )
        other = SourceInput(
            type(provider)(replace(provider.describe(), contract=columns), MAPPERS["SYN-TAX"]),
            FileRequest(self.tmp / "absent.csv", "v", ON),
        )
        self.assert_no_classifier([other, self.missing("SYN-SOC")], PREC_0_1)

    def test_every_organisation_is_positively_classified(self) -> None:
        for precedence, sources in ((PREC_0_2, SOURCES), (PREC_0_3, SWITCHED)):
            release = build("SYN-UED-1.0.0", self.inputs("1.0.0", sources), precedence)
            claims: dict[str, set[str]] = {}
            for claim in release.claims:
                if claim["attribute"] == "organization_class":
                    claims.setdefault(claim["organization"], set()).add(claim["source"])
            for item in release.organizations:
                # At least one admitted source states an organisation class for it.
                self.assertTrue(claims.get(item["id"]), precedence.version)
                self.assertIn(item["organization_class"], {c.value for c in OrganizationClass})

    def tax_soc(self, tax_rows: str, soc_rows: str) -> list[SourceInput]:
        tax = self.csv("v-tax.csv", "id_SYN,razon_social,clase_contribuyente,estado\n" + tax_rows)
        soc = self.csv(
            "v-soc.csv", "id_SYN,razon_social,tipo_compania,situacion_legal\n" + soc_rows
        )
        return [
            SourceInput(PROVIDERS["SYN-TAX"](), FileRequest(tax, "v1", ON)),
            SourceInput(PROVIDERS["SYN-SOC"](), FileRequest(soc, "v1", ON)),
        ]

    def test_identifier_only_in_a_source_that_is_no_classifier_is_excluded_v01(self) -> None:
        release = build(
            "SYN-UED-1.0.0",
            self.tax_soc(
                "SYN0000000101,EMPRESA SINTÉTICA S.A.,SOC,ACT\n",
                "SYN0000000101,EMPRESA SINTÉTICA S.A.,SA,ACTIVA\n"
                "SYN0000000099,PERSONA NATURAL SINTÉTICA S.A.,SA,ACTIVA\n",
            ),
            PREC_0_1,
        )
        self.assertEqual([item["id"] for item in release.organizations], ["SYN0000000101"])
        soc = next(s for s in release.sources if s.descriptor.source_code == "SYN-SOC")
        self.assertEqual(soc.rejections, {Reason.UNCLASSIFIED_IDENTIFIER.value: 1})
        blob = b"".join(render(release).values()).decode()
        self.assertNotIn("SYN0000000099", blob)
        self.assertNotIn("PERSONA NATURAL", blob)

    def test_unreadable_excluding_identifier_rejects_the_delivery_v02(self) -> None:
        for row in ("SYN-00000000-99X,PERSONA SINTÉTICA,PNA,ACT\n", ",PERSONA SINTÉTICA,ZZZ,ACT\n"):
            with self.assertRaises(ImportRejected) as caught:
                build(
                    "SYN-UED-1.0.0",
                    self.tax_soc(
                        "SYN0000000101,EMPRESA SINTÉTICA S.A.,SOC,ACT\n" + row,
                        "SYN0000000101,EMPRESA SINTÉTICA S.A.,SA,ACTIVA\n",
                    ),
                    PREC_0_1,
                )
            self.assertEqual(
                (caught.exception.source_code, caught.exception.code),
                ("SYN-TAX", "unidentified_exclusion"),
            )

    def test_check_release_reapplies_the_rules_v03(self) -> None:
        release = build("SYN-UED-1.0.0", self.inputs("1.0.0"), PREC_0_2)
        check_release(release)  # a release of the pipeline passes
        soc = dict(release.records["SYN-SOC"])
        base = next(iter(soc.values()))
        forged_id = "SYN0000000099"
        soc[forged_id] = replace(base, id=forged_id)
        forged = replace(release, records={**release.records, "SYN-SOC": soc})
        cases = {
            "unclassified_identifier": forged,
            "release_inconsistent": replace(release, organizations=release.organizations[1:]),
            "no_precedence": replace(release, precedence=PREC_0_1),
        }
        mixed = PrecedenceSet(
            "SYN-PREC-9.9", {a: ("SYN-TAX2", *SOURCES[1:]) for a in PREC_0_1.order}
        )
        switched = build("SYN-UED-1.0.0", self.inputs("1.0.0", SWITCHED), PREC_0_3)
        tax2 = next(s for s in switched.sources if s.descriptor.source_code == "SYN-TAX2")
        soc_summary = next(s for s in release.sources if s.descriptor.source_code == "SYN-SOC")
        cases["no_classifier"] = replace(
            switched,
            precedence=mixed,
            sources=(tax2, soc_summary),
            records={"SYN-TAX2": switched.records["SYN-TAX2"], "SYN-SOC": soc},
        )
        for code, candidate in cases.items():
            with self.assertRaises(ImportRejected) as caught:
                check_release(candidate)
            self.assertEqual(caught.exception.code, code)

    def test_check_release_compares_source_counts_with_records_v03b(self) -> None:
        release = build("SYN-UED-1.0.0", self.inputs("1.0.0"), PREC_0_2)
        soc = next(s for s in release.sources if s.descriptor.source_code == "SYN-SOC")
        for forged in (
            replace(soc, organizations=soc.organizations + 1),
            replace(soc, rows_admitted=soc.rows_admitted - 1),
            replace(soc, rejections={**soc.rejections, "natural_person": 3}),
        ):
            candidate = replace(
                release, sources=tuple(forged if s is soc else s for s in release.sources)
            )
            with self.assertRaises(ImportRejected) as caught:
                check_release(candidate)
            self.assertEqual(caught.exception.code, "release_inconsistent")

    def test_unclassified_organisation_is_not_carried_as_closed_v17(self) -> None:
        a, b, c = "SYN0000000101", "SYN0000000102", "SYN0000000103"

        def tax(i: str) -> str:
            return f"{i},EMPRESA SINTÉTICA {i[-3:]} S.A.,SOC,ACT\n"

        def soc(i: str) -> str:
            return f"{i},EMPRESA SINTÉTICA {i[-3:]} S.A.,SA,ACTIVA\n"

        first = build(
            "SYN-UED-1.0.0", self.tax_soc(tax(a) + tax(b) + tax(c), soc(a) + soc(b)), PREC_0_1
        )
        published = {item["id"]: item for item in first.organizations}
        self.assertEqual(sorted(published), [a, b, c])
        previous = PreviousRelease(first.code, fingerprint(render(first)), first.organizations)
        # b leaves the classifier but SYN-SOC still states it; c leaves every source.
        second = build("SYN-UED-1.1.0", self.tax_soc(tax(a), soc(a) + soc(b)), PREC_0_1, previous)
        orgs = {item["id"]: item for item in second.organizations}
        self.assertNotIn(b, orgs)  # left out of the new release, never closed
        self.assertEqual(second.carried, (c,))  # only what no source states is closed
        self.assertEqual(orgs[c]["history"], ["absent_from_sources"])
        soc_summary = next(s for s in second.sources if s.descriptor.source_code == "SYN-SOC")
        self.assertEqual(soc_summary.rejections, {Reason.UNCLASSIFIED_IDENTIFIER.value: 1})
        check_release(second)
        # The previous release is untouched.
        self.assertEqual(previous.organizations, first.organizations)
        self.assertEqual(published[b]["registry_status"], "active")

    def test_real_imports_still_require_pre_minimised_sources(self) -> None:
        base = PROVIDERS["SYN-TAX"]().describe()
        real = replace(base, license_status=LicenseStatus.PERMITTED)
        self.assertIn("not_minimized", real.violations())

    def test_no_trace_of_excluded_identifiers_between_releases(self) -> None:
        first = build("SYN-UED-1.0.0", self.inputs("1.0.0"), PREC_0_2)
        previous = PreviousRelease(first.code, fingerprint(render(first)), first.organizations)
        second = build("SYN-UED-1.1.0", self.inputs("1.1.0", SWITCHED), PREC_0_3, previous)
        persons = {org.identifier for org in universe(SIZE, "1.1.0") if org.klass == "PNA"}
        digests = {sha256(item.encode()).hexdigest() for item in persons}
        for release in (first, second):
            blob = b"".join(render(release).values()).decode()
            self.assertFalse([item for item in persons if item in blob])
            self.assertFalse([item for item in digests if item in blob])
            self.assertNotIn("PERSONA NATURAL", blob)


class TransitionTest(Workspace):
    def test_switch_changes_only_hermes_and_rollback_reproduces_ac28_37_ac28_39(self) -> None:
        current = build("SYN-UED-1.0.0", self.inputs("1.0.0"), PREC_0_2)
        switched = build("SYN-UED-1.1.0", self.inputs("1.0.0", SWITCHED), PREC_0_3)
        self.assertTrue(all(source.descriptor.contract.minimized for source in switched.sources))
        groups = {
            item["id"]: (item["v18_group"], item["v20_group"]) for item in current.organizations
        }
        moved = {
            item["id"]: (item["v18_group"], item["v20_group"]) for item in switched.organizations
        }
        # Exactly the same organisations and V18/V20 groups: MNEMOSYNE sees no change (AC28-37),
        # and no identifier the classifying source declared a natural person reappears (L-H9-1).
        self.assertEqual(moved, groups)
        persons = {org.identifier for org in universe(SIZE, "1.0.0") if org.klass == "PNA"}
        self.assertFalse(persons & set(moved))
        rollback = build("SYN-UED-1.2.0", self.inputs("1.0.0"), PREC_0_2)
        for name in ("organizations.jsonl", "claims.jsonl"):
            self.assertEqual(render(rollback)[name], render(current)[name])

    def test_shadow_comparison_is_aggregate_only_ac28_38(self) -> None:
        tax, tax2 = (ingest(entry) for entry in self.inputs("1.0.0", ("SYN-TAX", "SYN-TAX2")))
        report = compare(tax, tax2)
        self.assertEqual(report["coverage"]["only_current"], 0)
        self.assertEqual(report["coverage"]["only_shadow"], 0)
        self.assertEqual(report["group_changes"], {"v18": 0, "v20": 0})
        text = json.dumps(report, ensure_ascii=False)
        self.assertNotRegex(text, r"SYN[0-9]{10}")
        self.assertNotIn("SINTÉTIC", text)

        def leaves(value: Any) -> Iterator[Any]:
            if isinstance(value, dict):
                for item in value.values():
                    yield from leaves(item)
            else:
                yield value

        report.pop("version"), report.pop("current"), report.pop("shadow")
        self.assertTrue(all(isinstance(value, int) for value in leaves(report)))
        # A shadow import changes no release: assembling the current one again is identical.
        self.assertEqual(
            render(assemble("SYN-UED-1.0.0", [tax], replace(PREC_0_2))),
            render(assemble("SYN-UED-1.0.0", [tax], PREC_0_2)),
        )


Route = Callable[[BaseHTTPRequestHandler, bytes], tuple[int, dict[str, str], bytes]]


@contextmanager
def loopback(routes: dict[str, Route]) -> Iterator[int]:
    """A throwaway HTTP server bound to 127.0.0.1 only."""

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args: Any) -> None:
            pass

        def handle_any(self) -> None:
            body = self.rfile.read(int(self.headers.get("Content-Length") or 0))
            route = routes.get(self.path)
            status, headers, content = route(self, body) if route else (404, {}, b"")
            self.send_response(status)
            for key, value in headers.items():
                self.send_header(key, value)
            if "Content-Length" not in headers:
                self.send_header("Content-Length", str(len(content)))
            self.end_headers()
            self.wfile.write(content)

        do_GET = do_POST = handle_any

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield server.server_address[1]
    finally:
        server.shutdown()
        server.server_close()


def descriptor(code: str, mode: Mode, port: int, path: str = "/dist.csv") -> Descriptor:
    return replace(PROVIDERS[code]().describe(), mode=mode, origin=f"http://127.0.0.1:{port}{path}")


def csv_route(content: bytes, kind: str = "text/csv") -> Route:
    return lambda handler, body: (200, {"Content-Type": kind}, content)


class DistributionTest(Workspace):
    def files(self) -> dict[str, bytes]:
        return generate(SIZE, "1.0.0")

    def p2(self, port: int, **options: Any) -> SourceInput:
        provider = DistributionProvider(
            descriptor("SYN-EPS", Mode.DISTRIBUTION, port), MAPPERS["SYN-EPS"], **options
        )
        return SourceInput(provider, DistributionRequest("SYN-EPS-1", ON))

    def rejected(self, routes: dict[str, Route], code: str, **options: Any) -> None:
        with loopback(routes) as port, self.assertRaises(ImportRejected) as caught:
            build("SYN-UED-1.0.0", [self.p2(port, **options)], PREC_0_2)
        self.assertEqual(caught.exception.code, f"provider_{code}")

    def test_same_content_as_p1_ac28_29(self) -> None:
        content = self.files()["SYN-EPS"]
        p1 = self.csv("eps.csv", content.decode())
        by_file = build(
            "SYN-UED-1.0.0",
            [SourceInput(PROVIDERS["SYN-EPS"](), FileRequest(p1, "SYN-EPS-1", ON))],
            PREC_0_2,
        )
        digest = sha256(content).hexdigest().encode()
        for kind, body in (("text/csv", content), ("application/gzip", gzip.compress(content))):
            routes = {
                "/dist.csv": csv_route(body, kind),
                "/dist.csv.sha256": csv_route(sha256(body).hexdigest().encode(), "text/plain"),
            }
            with loopback(routes) as port:
                by_p2 = build("SYN-UED-1.0.0", [self.p2(port)], PREC_0_2)
            for name in ("organizations.jsonl", "claims.jsonl"):
                self.assertEqual(render(by_p2)[name], render(by_file)[name])
            self.assertEqual(by_p2.sources[0].rejections, by_file.sources[0].rejections)
        self.assertTrue(digest)

    def test_distribution_controls_ac28_32(self) -> None:
        content = self.files()["SYN-EPS"]
        bomb = gzip.compress(b"x" * 2_000_000)
        self.rejected(
            {"/dist.csv": lambda h, b: (302, {"Location": "http://example.invalid/"}, b"")},
            "redirect",
        )
        self.rejected({"/dist.csv": csv_route(content, "text/html")}, "content_type")
        self.rejected(
            {"/dist.csv": csv_route(bomb, "application/gzip")},
            "expansion_limit",
            expansion_limit=1_000_000,
        )
        self.rejected(
            {"/dist.csv": csv_route(content), "/dist.csv.sha256": csv_route(b"0" * 64)},
            "published_hash",
        )
        self.rejected(
            {
                "/dist.csv": lambda h, b: (
                    200,
                    {"Content-Type": "text/csv", "Content-Length": "999999"},
                    content[:100],
                )
            },
            "incomplete",
        )
        self.rejected({"/dist.csv": lambda h, b: (500, {}, b"")}, "status")

        def slow(handler: BaseHTTPRequestHandler, body: bytes) -> tuple[int, dict[str, str], bytes]:
            time.sleep(1.0)
            return 200, {"Content-Type": "text/csv"}, content

        self.rejected({"/dist.csv": slow}, "timeout", timeout=0.2)

    def test_only_loopback_origins_are_enabled(self) -> None:
        base = PROVIDERS["SYN-EPS"]().describe()
        for origin in (
            "https://datos.example.invalid/eps.csv",
            "http://10.0.0.1:8080/x",
            "http://localhost:8080/x",
            "http://127.0.0.1.example.invalid:8080/x",
        ):
            found = replace(base, mode=Mode.DISTRIBUTION, origin=origin).violations()
            self.assertIn("mode_not_enabled", found, origin)
        real = replace(
            base,
            mode=Mode.SERVICE,
            origin="http://127.0.0.1:8080/svc",
            license_status=LicenseStatus.PERMITTED,
        )
        self.assertIn("license", real.violations())


class ServiceTest(Workspace):
    def test_batches_identifiers_only_with_frequency_limit_ac28_33(self) -> None:
        content = generate(SIZE, "1.0.0")["SYN-EPS"].decode().splitlines()
        header, rows = content[0], content[1:]
        received: list[list[str]] = []

        def service(
            handler: BaseHTTPRequestHandler, body: bytes
        ) -> tuple[int, dict[str, str], bytes]:
            ids = json.loads(body)["ids"]
            received.append(ids)
            chosen = [row for row in rows if row.split(",")[0] in ids]
            return 200, {"Content-Type": "text/csv"}, ("\n".join([header, *chosen]) + "\n").encode()

        identifiers = tuple(sorted(row.split(",")[0] for row in rows))
        slept: list[float] = []
        moments = iter(range(0, 1000))
        with loopback({"/svc": service}) as port:
            provider = ServiceProvider(
                descriptor("SYN-EPS", Mode.SERVICE, port, "/svc"),
                MAPPERS["SYN-EPS"],
                id_column="id_SYN",
                batch_size=10,
                min_interval=5.0,
                clock=lambda: float(next(moments)),
                sleep=slept.append,
            )
            release = build(
                "SYN-UED-1.0.0",
                [SourceInput(provider, ServiceBatchRequest(identifiers, "SYN-EPS-1", ON))],
                PREC_0_2,
            )
        self.assertEqual(len(received), -(-len(identifiers) // 10))
        self.assertTrue(all(len(batch) <= 10 for batch in received))
        self.assertTrue(all(all(item.startswith("SYN") for item in batch) for batch in received))
        self.assertEqual(len(slept), len(received) - 1)
        self.assertEqual({item["id"] for item in release.organizations}, set(identifiers))
        # Same organisations and claims as the same content delivered as a file (AC28-29).
        p1 = self.csv("eps.csv", "\n".join(content) + "\n")
        by_file = build(
            "SYN-UED-1.0.0",
            [SourceInput(PROVIDERS["SYN-EPS"](), FileRequest(p1, "SYN-EPS-1", ON))],
            PREC_0_2,
        )
        for name in ("organizations.jsonl", "claims.jsonl"):
            self.assertEqual(render(release)[name], render(by_file)[name])

    def test_service_refusals(self) -> None:
        def extra(
            handler: BaseHTTPRequestHandler, body: bytes
        ) -> tuple[int, dict[str, str], bytes]:
            text = "id_SYN,razon_social,tipo_organizacion_SYN,estado_SYN\n"
            return (
                200,
                {"Content-Type": "text/csv"},
                (text + "SYN0000000999,COOPERATIVA SINTÉTICA,COAC,ACTIVA\n").encode(),
            )

        with loopback({"/svc": extra}) as port:
            provider = ServiceProvider(
                descriptor("SYN-EPS", Mode.SERVICE, port, "/svc"),
                MAPPERS["SYN-EPS"],
                id_column="id_SYN",
                min_interval=0,
            )
            for identifiers, code in (
                (("SYN0000000101",), "provider_unrequested_row"),
                (("COOPERATIVA SINTÉTICA",), "provider_identifiers"),
                (("SYN0000000101", "SYN0000000101"), "provider_identifiers"),
                ((), "provider_identifiers"),
            ):
                with self.assertRaises(ImportRejected) as caught:
                    build(
                        "SYN-UED-1.0.0",
                        [SourceInput(provider, ServiceBatchRequest(identifiers, "v", ON))],
                        PREC_0_2,
                    )
                self.assertEqual(caught.exception.code, code)
            self.assertEqual(provider.batches_sent, 1)  # free text never reached the service


class MeasureTest(unittest.TestCase):
    def test_measurement_reports_counts_and_sizes_only(self) -> None:
        report = measure(SIZE)
        estimate = report["snapshot_estimate"]
        assert isinstance(estimate, dict)
        self.assertGreater(estimate["bytes"], estimate["gzip_bytes"])
        text = json.dumps(report, ensure_ascii=False)
        self.assertNotRegex(text, r"SYN[0-9]{10}")
        self.assertNotIn("SINTÉTIC", text)


class ArchitectureTest(unittest.TestCase):
    def test_network_only_in_the_simulator_and_only_loopback(self) -> None:
        for path in UED.rglob("*.py"):
            tree = ast.parse(path.read_text(encoding="utf-8"))
            names = {
                alias.name
                for node in ast.walk(tree)
                if isinstance(node, ast.Import)
                for alias in node.names
            } | {node.module or "" for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)}
            networked = {
                name for name in names if name.split(".")[0] in {"http", "socket", "urllib"}
            }
            expected = {"http.client"} if path.name == "simulated.py" else set()
            self.assertEqual(networked, expected, path.name)
        source = (UED / "simulated.py").read_text(encoding="utf-8")
        self.assertIn('LOOPBACK = "127.0.0.1"', source)
        self.assertEqual(source.count("HTTPConnection("), 1)
        self.assertIn("HTTPConnection(LOOPBACK,", source)

    def test_store_is_used_by_nothing(self) -> None:
        for path in (SRC / "themis").rglob("*.py"):
            text = path.read_text(encoding="utf-8")
            if path.name != "ued_store.py":
                self.assertNotIn("ued_store", text, str(path.relative_to(SRC)))
