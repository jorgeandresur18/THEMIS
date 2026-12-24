"""HER-10a: selector snapshot ``SYN-UED-SEL`` (ADR-0028 D28-07 and D28-10 in part, R0/S0).

Synthetic data only, no database and no network. The package boundaries that also cover the
snapshot (standard library only, no network, no consumer outside the package: AC28-26, AC28-36)
are tested in test_hermes_ued.py and test_hermes_ued_her09.py.
"""

from __future__ import annotations

import contextlib
import io
import json
import os
import re
import shutil
import tempfile
import unittest
from collections.abc import Callable, Mapping, Sequence
from datetime import date
from hashlib import sha256
from pathlib import Path
from typing import Any

from test_hermes_ued_her09 import PINNED_RELEASE

from themis.hermes.ued.__main__ import main
from themis.hermes.ued.generator import generate
from themis.hermes.ued.pipeline import PREC_0_2, CatalogRelease, PreviousRelease, SourceInput, build
from themis.hermes.ued.provider import FileRequest
from themis.hermes.ued.release import dumps, load_previous, verify, write
from themis.hermes.ued.snapshot import (
    ENTRY_KEYS,
    SnapshotError,
    from_release,
    project,
    verify_snapshot,
)
from themis.hermes.ued.sources import PROVIDERS

ON = date(2026, 12, 23)
SIZE = 200
SOURCES = ("SYN-TAX", "SYN-SOC", "SYN-EPS", "SYN-NFL", "SYN-PUB", "SYN-HEALTH")
CODE = "SYN-UED-SEL-1.1.0"
SEED = "0123456789abcdef0123456789abcdef"
ROOT = Path(__file__).resolve().parents[3]


class SnapshotTest(unittest.TestCase):
    tmp: Path
    directory: Path
    release: CatalogRelease
    content: bytes

    @classmethod
    def setUpClass(cls) -> None:
        cls.tmp = Path(tempfile.mkdtemp(prefix="ued-her10a-"))
        first = cls.tmp / "SYN-UED-1.0.0"
        write(cls.build("1.0.0", None), first)
        # 1.1.0 on top of 1.0.0: renamed, closed and carried organisations (inactive, DU-05).
        cls.release = cls.build("1.1.0", load_previous(first))
        cls.directory = cls.tmp / "SYN-UED-1.1.0"
        write(cls.release, cls.directory)
        cls.content = from_release(cls.directory, CODE, SEED)

    @classmethod
    def tearDownClass(cls) -> None:
        shutil.rmtree(cls.tmp, ignore_errors=True)

    @classmethod
    def build(cls, edition: str, previous: PreviousRelease | None) -> CatalogRelease:
        files = generate(SIZE, edition)
        inputs = []
        for code in SOURCES:
            path = cls.tmp / f"{edition}-{code}.csv"
            path.write_bytes(files[code])
            inputs.append(SourceInput(PROVIDERS[code](), FileRequest(path, f"{code}-1", ON)))
        return build(f"SYN-UED-{edition}", inputs, PREC_0_2, previous)

    def test_minimised_projection_of_the_release_ac28_13_ac28_10(self) -> None:
        document = json.loads(self.content)
        by_id = {item["id"]: item for item in self.release.organizations}
        self.assertEqual(sorted(entry["id"] for entry in document["entries"]), sorted(by_id))
        for entry in document["entries"]:
            self.assertEqual(set(entry), ENTRY_KEYS)
            source = by_id[entry["id"]]
            self.assertEqual(
                (entry["name"], [item["name"] for item in entry["former"]], entry["trade"]),
                (source["legal_name"], source["former_names"], source["trade_name"]),
            )
            self.assertEqual(
                (entry["v18"], entry["v20"], entry["province"]),
                (source["v18_group"], source["v20_group"], source["registry_province"]),
            )
            self.assertEqual(entry["status"] == "active", source["registry_status"] == "active")
        self.assertGreater(document["counts"]["inactive"], 0)
        self.assertGreater(document["counts"]["former_names"], 0)
        # Nothing beyond §6.2: no establishments, cantons, sources, claims, conflicts, history,
        # dates, activity codes or natural persons.
        text = self.content.decode()
        for forbidden in (
            "establishment",
            "SYN-CANT-",
            "sources",
            "conflicts",
            "history",
            "last_seen_in",
            "obtained_on",
            "activity",
            "organization_class",
            "PERSONA NATURAL",
        ):
            self.assertNotIn(forbidden, text)

    def test_reproducible_verifiable_and_reordered_by_seed(self) -> None:
        self.assertEqual(from_release(self.directory, CODE, SEED), self.content)
        header = verify_snapshot(self.content, sha256(self.content).hexdigest())
        self.assertEqual(
            header["catalog"], {"fingerprint": verify(self.directory), "release": "SYN-UED-1.1.0"}
        )
        order = [entry["id"] for entry in json.loads(self.content)["entries"]]
        other = [
            entry["id"]
            for entry in json.loads(from_release(self.directory, CODE, "f" * 32))["entries"]
        ]
        self.assertEqual(sorted(order), sorted(other))
        self.assertNotEqual(order, other)
        self.assertNotEqual(order, sorted(order))  # the position is not the identifier order

    def test_projection_refuses_what_it_must_not_publish(self) -> None:
        manifest = json.loads((self.directory / "manifest.json").read_bytes())
        organizations = self.release.organizations
        p3 = json.loads(json.dumps(manifest))
        p3["sources"][0]["descriptor"]["mode"] = "P3_service"
        unsourced = {**manifest, "sources": []}

        def changed(**fields: object) -> tuple[dict[str, Any], ...]:
            return (*organizations[1:], {**organizations[0], **fields})

        def project_with(
            items: Sequence[Mapping[str, Any]], source: Mapping[str, Any] = manifest
        ) -> Callable[[], bytes]:
            return lambda: project("0" * 64, source, items, CODE, SEED)

        def release_with(change: Callable[[Path], object], resum: bool) -> Callable[[], bytes]:
            target = Path(tempfile.mkdtemp(dir=self.tmp)) / "release"
            shutil.copytree(self.directory, target)
            change(target)
            if resum:  # a coherent forgery: the checksums match the altered files (R10-01)
                sums = "".join(
                    f"{sha256((target / name).read_bytes()).hexdigest()}  {name}\n"
                    for name in sorted(os.listdir(target))
                    if name != "SHA256SUMS"
                )
                (target / "SHA256SUMS").write_text(sums, "utf-8")
            return lambda: from_release(target, CODE, SEED)

        def rows(change: Callable[[list[str]], list[str]]) -> Callable[[Path], object]:
            def apply(target: Path) -> None:
                path = target / "organizations.jsonl"
                path.write_text("\n".join(change(path.read_text("utf-8").splitlines())) + "\n")

            return apply

        renamed = rows(
            lambda lines: [lines[0].replace("SINT", "SINTÉTICA OTRA SINT", 1), *lines[1:]]
        )
        cases: list[tuple[str, Callable[[], bytes]]] = [
            # P2 and P3 results may be partial or truncated while V-06 and V-07 are open.
            ("not_p1", project_with(organizations, p3)),
            ("not_p1", project_with(organizations, unsourced)),  # R10-05
            ("not_synthetic", project_with(changed(legal_name="EMPRESA REAL S.A."))),
            ("duplicate_identifier", project_with((*organizations, organizations[0]))),
            ("too_large", lambda: project("0" * 64, manifest, organizations, CODE, SEED, 1024)),
            ("snapshot_code", lambda: project("0" * 64, manifest, organizations, "SEL-1", SEED)),
            ("seed", lambda: project("0" * 64, manifest, organizations, CODE, "seed")),
            # R10-02 and R10-05: only entries the consumer would accept are projected.
            (
                "invalid_release",
                project_with(changed(registry_province={"canton": "SYN-CANT-0001"})),
            ),
            ("invalid_release", project_with(changed(v18_group=None))),
            ("invalid_release", project_with(changed(v20_group="SYN-V20-0"))),
            ("invalid_release", project_with(())),
            ("invalid_release", release_with(rows(lambda lines: [*lines, "{}"]), resum=False)),
            ("invalid_release", release_with(renamed, resum=True)),  # R10-01
            ("invalid_release", release_with(rows(lambda lines: lines[1:]), resum=True)),
            ("invalid_release", release_with(rows(lambda lines: ["[" * 100_000]), resum=True)),
            (
                "invalid_release",
                release_with(lambda t: (t / "manifest.json").write_text("[]"), True),
            ),
        ]
        for code, attempt in cases:
            with self.assertRaises(SnapshotError) as caught:
                attempt()
            self.assertEqual(caught.exception.code, code)
            self.assertIsNone(caught.exception.__cause__)

    def test_consumer_check_fails_closed_ac28_40(self) -> None:
        def mutated(change: Callable[[dict[str, Any]], object]) -> bytes:
            document = json.loads(self.content)
            change(document)
            return dumps(document) + b"\n"

        def entry(change: Callable[[dict[str, Any]], object]) -> bytes:
            return mutated(lambda document: change(document["entries"][0]))

        malformed = (
            entry(lambda item: item.update(canton="SYN-CANT-0001")),
            entry(lambda item: item.update(v18="SYN-V18-PNAT")),
            entry(lambda item: item.update(name_norm="otra sintetica")),
            entry(lambda item: item.update(name="EMPRESA REAL S.A.")),
            mutated(lambda document: document["entries"].reverse()),
            mutated(lambda document: document["counts"].update(entries=0)),
            mutated(lambda document: document["normalization"].update(version="UED-NORM-2")),
            mutated(lambda document: document.update(extra=True)),
            json.dumps(json.loads(self.content), indent=1).encode(),  # not canonical
            b"\xff",
            # R10-03 and R10-04: hostile nesting, loose types, empty catalogue.
            b"[" * 100_000,
            mutated(lambda document: document["entries"][0].update(former=[[[[]]]])),
            entry(lambda item: item.update(province="x")),
            mutated(
                lambda document: document["counts"].update(
                    inactive=1.0 * document["counts"]["inactive"]
                )
            ),
            mutated(lambda document: document["normalization"].update(unicode="x")),
            mutated(
                lambda document: document.update(
                    entries=[], counts=dict.fromkeys(document["counts"], 0)
                )
            ),
        )
        for content in malformed:
            with self.assertRaises(SnapshotError) as caught:
                verify_snapshot(content)
            self.assertEqual(caught.exception.code, "malformed")
        unknown = mutated(lambda document: document.update(format="UED-SEL v2"))
        for content, fingerprint, code in (
            (unknown, None, "unknown_format"),
            (self.content, "0" * 64, "fingerprint_mismatch"),
        ):
            with self.assertRaises(SnapshotError) as caught:
                verify_snapshot(content, fingerprint)
            self.assertEqual(caught.exception.code, code)

    def test_commands_print_no_name_or_identifier(self) -> None:
        target = self.tmp / "snapshot.json"
        arguments = ["--release", str(self.directory), "--code", CODE, "--out", str(target)]
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            self.assertEqual(main(["snapshot", *arguments, "--seed", SEED]), 0)
            self.assertEqual(main(["snapshot", *arguments]), 3)  # never overwrites
            digest = json.loads(out.getvalue().splitlines()[0])["fingerprint"]
            self.assertEqual(
                main(["verify-snapshot", "--file", str(target), "--fingerprint", digest]), 0
            )
            self.assertEqual(
                main(["verify-snapshot", "--file", str(target), "--fingerprint", "0" * 64]), 2
            )
        self.assertEqual(target.read_bytes(), self.content)
        self.assertEqual(digest, sha256(self.content).hexdigest())
        printed = out.getvalue() + err.getvalue()
        self.assertIsNone(re.search(r"SYN[0-9]{10}|SINT", printed))
        self.assertIn("target_exists", err.getvalue())

    def test_published_selector_snapshot_is_reproducible(self) -> None:
        """HER-10b publishes SYN-UED-SEL-1.0.0 for the browser: release 1.0.0 with its seed."""
        published = (ROOT / "apps/web/public/research-selector/SYN-UED-SEL-1.0.0.json").read_bytes()
        header = verify_snapshot(published)
        self.assertEqual(header["catalog"]["fingerprint"], PINNED_RELEASE)
        seed = json.loads(published)["seed"]
        rebuilt = from_release(self.tmp / "SYN-UED-1.0.0", "SYN-UED-SEL-1.0.0", seed)
        self.assertEqual(rebuilt, published)

    def test_no_public_route_ac28_42(self) -> None:
        contract = json.loads((ROOT / "packages/contracts/openapi.json").read_text("utf-8"))
        added = [
            path
            for path in contract["paths"]
            if any(word in path.lower() for word in ("ued", "snapshot", "employer", "selector"))
        ]
        self.assertEqual(added, [])


if __name__ == "__main__":
    unittest.main()
