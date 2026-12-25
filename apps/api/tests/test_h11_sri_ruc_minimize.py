"""HER-11 minimiser of the SRI RUC catastro (025-B; ADR-0029 *Proposed*), synthetic data only.

The raw files imitate only the shape of the official dictionary DD-08-2022-V01: identifiers carry
``SYN``, names «SINTÉTICA» and the type and status labels are invented (ADR-0010). The script is
loaded from ``scripts/h11``; it is not part of the ``themis`` package.
"""

from __future__ import annotations

import ast
import contextlib
import importlib.util
import io
import json
import shutil
import sys
import tempfile
import unittest
import zipfile
from datetime import date
from pathlib import Path
from types import ModuleType

from themis.hermes.ued.pipeline import SourceInput, ingest
from themis.hermes.ued.provider import FileRequest
from themis.hermes.ued.sri_ruc import KEPT_COLUMNS, RAW_COLUMNS, synthetic_provider

REPO = Path(__file__).resolve().parents[3]
SCRIPT = REPO / "scripts" / "h11" / "sri_ruc_minimize.py"
ANTECEDENT = REPO / "scripts" / "h11" / "sri_ruc_vocabulary.json"
SOC = "SOCIEDAD SINTETICA"
PUB = "SECTOR PUBLICO SINTETICO"
PNA = "PERSONA NATURAL SINTETICA"


def _load() -> ModuleType:
    spec = importlib.util.spec_from_file_location("sri_ruc_minimize", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules["sri_ruc_minimize"] = module
    spec.loader.exec_module(module)
    return module


M = _load()


def raw_row(
    number: int, kind: str, status: str = "ACTIVO SINTETICO", ciiu: str = "G4711.01"
) -> str:
    values = {column: f"X_{column[:6]}" for column in RAW_COLUMNS}
    values.update(
        NUMERO_RUC=f"SYN{number:010d}001",
        RAZON_SOCIAL=f"ORGANIZACIÓN {number} SINTÉTICA",
        NOMBRE_FANTASIA_COMERCIAL=f"COMERCIAL {number} SINTÉTICO",
        TIPO_CONTRIBUYENTE=kind,
        ESTADO_CONTRIBUYENTE=status,
        CODIGO_CIIU=ciiu,
        FECHA_INICIO_ACTIVIDADES="2001-01-01 00:00:00",
    )
    return "|".join(values[column] for column in RAW_COLUMNS)


HEADER = "|".join(RAW_COLUMNS)


class MinimizerTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="h11-min-"))

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def raw(self, *lines: str, header: str = HEADER, name: str = "raw.csv") -> Path:
        path = self.tmp / name
        path.write_bytes(("\n".join((header, *lines)) + "\n").encode("utf-8"))
        return path

    def vocabulary(self, **changes: object) -> Path:
        config: dict[str, object] = {
            "format": "H11-SRI-RUC-VOCABULARY v1",
            "enabled": True,
            "reference": "ADR-0010: vocabulario sintético",
            "natural_person_values": [PNA],
            "organization_values": [SOC, PUB],
            "encoding": "utf-8",
            "delimiter": "pipe",
            **changes,
        }
        path = self.tmp / "vocabulary.json"
        path.write_text(json.dumps(config), encoding="utf-8")
        return path

    def run_main(self, *argv: str) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            status = M.main(list(argv))
        return status, out.getvalue(), err.getvalue()

    def assert_no_values(self, text: str) -> None:
        # Column names are not values (025-G: NOMBRE_FANTASIA_COMERCIAL is a kept column).
        text = text.replace("NOMBRE_FANTASIA_COMERCIAL", "")
        for leaked in ("SYN0", "SINTÉTIC", "ORGANIZACIÓN", "COMERCIAL", str(self.tmp), "2001-01"):
            self.assertNotIn(leaked, text)

    # --- consistency with the importer contract -------------------------------------------

    def test_columns_match_the_importer_contract(self) -> None:
        self.assertEqual(M.RAW_COLUMNS, RAW_COLUMNS)
        self.assertEqual(M.KEPT_COLUMNS, KEPT_COLUMNS)

    def test_script_uses_only_the_standard_library_and_no_network(self) -> None:
        tree = ast.parse(SCRIPT.read_text(encoding="utf-8"))
        names = {
            alias.name
            for node in ast.walk(tree)
            if isinstance(node, ast.Import)
            for alias in node.names
        }
        names |= {node.module or "" for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)}
        for name in names:
            self.assertTrue(
                name == "__future__" or name.partition(".")[0] in sys.stdlib_module_names, name
            )
            self.assertNotIn(
                name.partition(".")[0], {"socket", "http", "urllib", "ssl", "themis"}, name
            )

    # --- the antecedent vocabulary is disabled --------------------------------------------

    def test_repository_vocabulary_is_a_disabled_antecedent(self) -> None:
        config = json.loads(ANTECEDENT.read_text(encoding="utf-8"))
        self.assertIs(config["enabled"], False)
        self.assertEqual(config["natural_person_values"], ["PERSONAS NATURALES"])
        self.assertEqual(
            config["organization_values"], ["SOCIEDADES", "SECTOR PRIVADO", "SECTOR PUBLICO"]
        )
        self.assertIsNone(config["encoding"])
        self.assertIsNone(config["delimiter"])
        source = self.raw(raw_row(1, SOC))
        target = self.tmp / "out.csv"
        status, out, err = self.run_main(
            "minimize",
            "--act",
            "H11-TEST",
            "--input",
            str(source),
            "--output",
            str(target),
            "--vocabulary",
            str(ANTECEDENT),
        )
        self.assertEqual((status, out, err.strip()), (2, "", "refused: vocabulary_disabled"))
        self.assertFalse(target.exists())

    def test_incomplete_or_overlapping_vocabularies_are_refused(self) -> None:
        source = self.raw(raw_row(1, SOC))
        for changes, code in (
            ({"organization_values": [SOC, PNA]}, "vocabulary_incomplete"),
            ({"organization_values": []}, "vocabulary_incomplete"),
            ({"delimiter": None}, "vocabulary_incomplete"),
            ({"format": "OTRO"}, "vocabulary_invalid"),
            ({"enabled": "true"}, "vocabulary_disabled"),
        ):
            with self.subTest(code=code):
                with self.assertRaises(M.Refused) as caught:
                    M.minimize(source, self.tmp / "out.csv", self.vocabulary(**changes))
                self.assertEqual(caught.exception.code, code)
                self.assertFalse((self.tmp / "out.csv").exists())

    # --- minimisation ---------------------------------------------------------------------

    def test_minimize_keeps_six_columns_and_drops_natural_persons(self) -> None:
        source = self.raw(raw_row(1, SOC), raw_row(2, PNA), raw_row(3, PUB, "SUSPENDIDO SINTETICO"))
        target = self.tmp / "delivery.csv"
        status, out, err = self.run_main(
            "minimize",
            "--act",
            "H11-TEST",
            "--input",
            str(source),
            "--output",
            str(target),
            "--vocabulary",
            str(self.vocabulary()),
        )
        self.assertEqual((status, err), (0, ""))
        self.assert_no_values(out)
        summary = json.loads(out)
        self.assertEqual(
            (
                summary["rows_read"],
                summary["natural_person_rows_dropped"],
                summary["organisation_rows_written"],
            ),
            (3, 1, 2),
        )
        self.assertEqual(summary["organisation_rows_by_type"], {PUB: 1, SOC: 1})
        lines = target.read_text(encoding="utf-8").splitlines()
        self.assertEqual(lines[0], ",".join(KEPT_COLUMNS))
        self.assertEqual(len(lines), 3)
        text = "\n".join(lines)
        self.assertNotIn("SYN0000000002", text)  # nothing of the natural person
        self.assertNotIn("COMERCIAL 2 ", text)
        self.assertIn("COMERCIAL 1 SINTÉTICO", text)  # trade name kept (025-G)
        self.assertNotIn("2001-01", text)  # discarded columns
        self.assertNotIn("X_", text)
        self.assertFalse(list(self.tmp.glob("*.partial")))

    def test_the_current_sri_header_is_recognised_and_reported(self) -> None:
        # 025-H: column 3 renamed CODIGO_JURISDICCION in the file of 2026-08-07; nothing else.
        current = "|".join(M.HEADERS["SRI-2026-08"])
        source = self.raw(*(raw_row(n, SOC) for n in range(1, 11)), header=current)
        self.assertEqual(M.profile(source, "utf-8")["header"], "SRI-2026-08")
        other = current.replace("CODIGO_JURISDICCION", "OTRA_COLUMNA")
        with self.assertRaises(M.Refused) as caught:
            M.profile(self.raw(raw_row(1, SOC), header=other, name="other.csv"), "utf-8")
        self.assertEqual(caught.exception.code, "header")

    def test_several_provinces_make_one_delivery(self) -> None:
        # 025-G: the same RUC may have establishments in two provincial files.
        one = self.raw(raw_row(1, SOC), raw_row(2, PNA), name="p01.csv")
        two = self.raw(raw_row(1, SOC), raw_row(3, SOC), raw_row(4, PNA), name="p02.csv")
        target = self.tmp / "delivery.csv"
        status, out, err = self.run_main(
            "minimize", "--act", "H11-TEST", "--input", str(one), str(two),
            "--output", str(target), "--vocabulary", str(self.vocabulary()),
        )  # fmt: skip
        self.assertEqual((status, err), (0, ""))
        self.assert_no_values(out)
        summary = json.loads(out)
        self.assertEqual(len(summary["inputs"]), 2)
        self.assertIsNone(summary["input_sha256"])
        self.assertEqual((summary["rows_read"], summary["natural_person_rows_dropped"]), (5, 2))
        lines = target.read_text(encoding="utf-8").splitlines()
        self.assertEqual(lines[0], ",".join(KEPT_COLUMNS))  # one header
        self.assertEqual(len(lines), 4)
        # The importer then consolidates the RUC present in both provinces.
        result = ingest(
            SourceInput(synthetic_provider(), FileRequest(target, "SYN-1", date(2026, 12, 25)))
        )
        self.assertEqual(sorted(result.admitted), ["SYN0000000001", "SYN0000000003"])
        with self.assertRaises(M.Refused) as caught:
            M.minimize([one, one], self.tmp / "other.csv", self.vocabulary())
        self.assertEqual(caught.exception.code, "duplicate_input")

    def test_minimised_output_passes_the_importer_contract(self) -> None:
        source = self.raw(raw_row(1, SOC), raw_row(2, PNA), raw_row(3, SOC, ciiu=""))
        target = self.tmp / "delivery.csv"
        M.minimize(source, target, self.vocabulary(organization_values=[SOC]))
        result = ingest(
            SourceInput(synthetic_provider(), FileRequest(target, "SYN-1", date(2026, 12, 25)))
        )
        self.assertEqual(sorted(result.admitted), ["SYN0000000001", "SYN0000000003"])

    def test_an_unknown_type_aborts_without_output(self) -> None:
        source = self.raw(raw_row(1, SOC), raw_row(2, "TIPO NUEVO"))
        target = self.tmp / "delivery.csv"
        status, out, err = self.run_main(
            "minimize",
            "--act",
            "H11-TEST",
            "--input",
            str(source),
            "--output",
            str(target),
            "--vocabulary",
            str(self.vocabulary()),
        )
        self.assertEqual((status, out, err.strip()), (2, "", "refused: unknown_type"))
        self.assertFalse(target.exists())
        self.assertFalse(list(self.tmp.glob("*.partial")))

    def test_values_are_matched_exactly(self) -> None:
        # No normalisation: a variant spelling is an unknown value, not a guess.
        source = self.raw(raw_row(1, SOC.lower()))
        with self.assertRaises(M.Refused) as caught:
            M.minimize(source, self.tmp / "out.csv", self.vocabulary())
        self.assertEqual(caught.exception.code, "unknown_type")

    def test_header_row_shape_and_delimiter_failures_abort(self) -> None:
        cases: tuple[tuple[Path, dict[str, object], str], ...] = (
            (self.raw(raw_row(1, SOC), header=HEADER + "|EXTRA", name="a.csv"), {}, "header"),
            (self.raw(raw_row(1, SOC), raw_row(2, SOC) + "|X", name="b.csv"), {}, "malformed_row"),
            (self.raw(raw_row(1, SOC), name="c.csv"), {"delimiter": "comma"}, "delimiter"),
            (self.raw(name="d.csv"), {}, "no_organisations"),
        )
        for source, changes, code in cases:
            with self.subTest(code=code):
                with self.assertRaises(M.Refused) as caught:
                    M.minimize(source, self.tmp / "out.csv", self.vocabulary(**changes))
                self.assertEqual(caught.exception.code, code)
                self.assertFalse((self.tmp / "out.csv").exists())

    def test_encoding_is_strict(self) -> None:
        source = self.tmp / "latin.csv"
        source.write_bytes((HEADER + "\n" + raw_row(1, SOC) + "\n").encode("cp1252"))
        with self.assertRaises(M.Refused) as caught:
            M.minimize(source, self.tmp / "out.csv", self.vocabulary())
        self.assertEqual(caught.exception.code, "encoding")
        M.minimize(source, self.tmp / "out.csv", self.vocabulary(encoding="cp1252"))
        self.assertTrue((self.tmp / "out.csv").exists())

    def test_zip_with_one_csv_is_read_without_extracting(self) -> None:
        archive = self.tmp / "provincia.zip"
        with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as zipped:
            zipped.writestr("datos.csv", HEADER + "\n" + raw_row(1, SOC) + "\n")
        summary = M.minimize(archive, self.tmp / "out.csv", self.vocabulary())
        self.assertEqual(summary["organisation_rows_written"], 1)
        self.assertEqual(
            sorted(p.name for p in self.tmp.iterdir()),
            ["out.csv", "provincia.zip", "vocabulary.json"],
        )
        two = self.tmp / "two.zip"
        with zipfile.ZipFile(two, "w") as zipped:
            zipped.writestr("a.csv", HEADER)
            zipped.writestr("b.csv", HEADER)
        with self.assertRaises(M.Refused) as caught:
            M.minimize(two, self.tmp / "out2.csv", self.vocabulary())
        self.assertEqual(caught.exception.code, "zip_members")

    def test_custody_guards(self) -> None:
        source = self.raw(raw_row(1, SOC))
        inside = REPO / "h11-must-not-exist.csv"
        existing = self.tmp / "exists.csv"
        existing.write_text("x", encoding="utf-8")
        for target, code in ((inside, "inside_repository"), (existing, "target_exists")):
            with self.subTest(code=code):
                with self.assertRaises(M.Refused) as caught:
                    M.minimize(source, target, self.vocabulary())
                self.assertEqual(caught.exception.code, code)
        self.assertFalse(inside.exists())
        self.assertEqual(existing.read_text(encoding="utf-8"), "x")
        with self.assertRaises(M.Refused) as caught:
            M.profile(SCRIPT, "utf-8")  # an input inside the repository
        self.assertEqual(caught.exception.code, "inside_repository")
        synced = self.tmp / "OneDrive" / "raw.csv"
        with self.assertRaises(M.Refused) as caught:
            M.profile(synced, "utf-8")
        self.assertEqual(caught.exception.code, "synchronised_folder")

    def test_act_identifier_is_required(self) -> None:
        source = self.raw(raw_row(1, SOC))
        status, out, err = self.run_main("profile", "--act", "x y", "--input", str(source))
        self.assertEqual((status, out, err.strip()), (2, "", "refused: act"))

    # --- aggregated format check ----------------------------------------------------------

    def test_profile_reports_only_aggregates(self) -> None:
        lines = [raw_row(n, SOC) for n in range(1, 13)]  # 12 companies
        lines += [raw_row(100 + n, PNA, ciiu="A0111") for n in range(1, 4)]  # 3 natural persons
        lines.append(raw_row(200, "JUAN SINTÉTICO RARO"))  # rare value: hidden
        lines.append("SYN|ROTA")  # malformed: counted only
        source = self.raw(*lines)
        status, out, err = self.run_main("profile", "--act", "H11-TEST", "--input", str(source))
        self.assertEqual((status, err), (0, ""))
        self.assert_no_values(out)
        self.assertNotIn("JUAN", out)
        summary = json.loads(out)
        self.assertEqual(
            (summary["delimiter"], summary["rows"], summary["malformed_rows"]), ("pipe", 17, 1)
        )
        types = summary["categories"]["TIPO_CONTRIBUYENTE"]
        # Only the value seen at least ten times is shown; the others are hidden totals.
        self.assertEqual(types, {"values": {SOC: 12}, "hidden_distinct": 2, "hidden_rows": 4})
        self.assertEqual(summary["ciiu_masks"]["values"], {"A9999.99": 13})
        self.assertEqual(summary["identifier_lengths"], {"16": 16})
        self.assertEqual(summary["identifier_digits_only"], 0)
        self.assertEqual(summary["names_over_300"], 0)

    def test_profile_detects_each_delimiter_from_the_header_only(self) -> None:
        for name, delimiter in M.DELIMITERS.items():
            with self.subTest(delimiter=name):
                row = raw_row(1, SOC).replace("|", delimiter)
                source = self.raw(row, header=delimiter.join(RAW_COLUMNS), name=f"{name}.csv")
                self.assertEqual(M.profile(source, "utf-8")["delimiter"], name)
        with self.assertRaises(M.Refused) as caught:
            M.profile(self.raw(header="NUMERO_RUC|OTRA", name="bad.csv"), "utf-8")
        self.assertEqual(caught.exception.code, "header")


if __name__ == "__main__":
    unittest.main()
