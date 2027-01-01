from __future__ import annotations

import ast
import importlib.util
import sys
import unittest
from collections.abc import Iterator
from pathlib import Path

SRC = Path(__file__).resolve().parents[1] / "src"
THEMIS = SRC / "themis"
RESEARCH = THEMIS / "research"


def imports(path: Path) -> Iterator[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    package = ".".join(path.parent.relative_to(SRC).parts)
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            yield from (name.name for name in node.names)
        if isinstance(node, ast.ImportFrom):
            module = node.module or ""
            if node.level:
                module = importlib.util.resolve_name("." * node.level + module, package)
            for name in node.names:
                yield f"{module}.{name.name}"


class ResearchArchitectureTest(unittest.TestCase):
    def test_application_domains_do_not_import_research(self) -> None:
        # HER-06: the composition root (core/main.py) may wire the channel A form, and only
        # through its routes and wiring modules. Domain A packages never import research.
        root = THEMIS / "core" / "main.py"
        allowed = {
            "themis.research.admission.routes.REFUSED",
            "themis.research.admission.routes.refused_handler",
            "themis.research.admission.routes.router",
            "themis.research.admission.wiring.build_form",
            # ADR-0027 D27-01 (Proposed): the aggregated counts replace the request log.
            "themis.research.admission.telemetry.Telemetry",
        }
        # 053 (ADR-0035, Proposed): the private panel is a composition root of its own process;
        # it reads only the aggregates of the monitor, the dataset profile and the DPA catalogue.
        panel = THEMIS / "admin"
        panel_allowed = (
            "themis.research.monitor.",
            "themis.research.domain.profile.",
            "themis.research.domain.catalog.",
            # 057 (ADR-0036, Proposed): the responsable's view of each response and its export.
            "themis.research.microdata.",
        )
        for path in THEMIS.rglob("*.py"):
            if path.is_relative_to(RESEARCH):
                continue
            for imported in imports(path):
                if path == root and imported in allowed:
                    continue
                if path.is_relative_to(panel) and imported.startswith(panel_allowed):
                    continue
                self.assertFalse(
                    imported == "themis.research" or imported.startswith("themis.research."),
                    f"{path.relative_to(SRC)}: {imported}",
                )

    def test_research_admission_uses_only_web_framework_core_problems_and_research(self) -> None:
        # HER-06 (ADR-0021 §3): no domain A package, no core data access or authentication.
        for path in (RESEARCH / "admission").rglob("*.py"):
            for imported in imports(path):
                self.assertTrue(
                    imported.partition(".")[0]
                    in (sys.stdlib_module_names | {"fastapi", "pydantic"})
                    or imported.startswith("themis.research.")
                    or imported.startswith("themis.core.problems."),
                    f"{path.relative_to(SRC)}: {imported}",
                )

    def test_research_domain_and_lifecycle_use_only_research_and_standard_library(self) -> None:
        for package in ("domain", "lifecycle"):
            for path in (RESEARCH / package).rglob("*.py"):
                for imported in imports(path):
                    self.assertTrue(
                        imported.partition(".")[0] in sys.stdlib_module_names
                        or imported.startswith(f"themis.research.{package}.")
                        or (
                            package == "lifecycle"
                            and imported.startswith("themis.research.domain.")
                        ),
                        f"{path.relative_to(SRC)}: {imported}",
                    )

    def test_research_intake_uses_only_standard_library_domain_and_intake(self) -> None:
        # HER-05 (ADR-0023 §8): no database driver, no application domain, no storage.
        for path in (RESEARCH / "intake").rglob("*.py"):
            for imported in imports(path):
                self.assertTrue(
                    imported.partition(".")[0] in sys.stdlib_module_names
                    or imported.startswith("themis.research.domain.")
                    or imported.startswith("themis.research.intake."),
                    f"{path.relative_to(SRC)}: {imported}",
                )

    def test_research_analysis_uses_only_standard_library_domain_and_analysis(self) -> None:
        # MNE-09 (ADR-0024): pure computation on a frozen snapshot; no driver, no storage,
        # no admission, no web framework and no application domain.
        for path in (RESEARCH / "analysis").rglob("*.py"):
            for imported in imports(path):
                self.assertTrue(
                    imported.partition(".")[0] in sys.stdlib_module_names
                    or imported.startswith("themis.research.domain.")
                    or imported.startswith("themis.research.analysis."),
                    f"{path.relative_to(SRC)}: {imported}",
                )

    def test_domain_a_importer_is_not_reused_by_research(self) -> None:
        for path in RESEARCH.rglob("*.py"):
            for imported in imports(path):
                self.assertFalse(imported.startswith("themis.hermes"), str(path.relative_to(SRC)))

    def test_research_withdrawal_uses_only_its_journal_storage_and_domain(self) -> None:
        # MNE-11 (ADR-0026): no web framework and no application domain; only the operator
        # adapter reaches the database driver.
        for path in (RESEARCH / "withdrawal").rglob("*.py"):
            for imported in imports(path):
                self.assertTrue(
                    imported.partition(".")[0] in sys.stdlib_module_names
                    or (path.name == "postgres.py" and imported.startswith("sqlalchemy"))
                    or imported.startswith(
                        (
                            "themis.research.domain.",
                            "themis.research.lifecycle.journal",
                            "themis.research.storage.",
                            "themis.research.withdrawal.",
                        )
                    ),
                    f"{path.relative_to(SRC)}: {imported}",
                )

    def test_research_storage_does_not_import_application_domains(self) -> None:
        for path in (RESEARCH / "storage").rglob("*.py"):
            for imported in imports(path):
                self.assertTrue(
                    imported.partition(".")[0] in (sys.stdlib_module_names | {"sqlalchemy"})
                    or imported.startswith("themis.research."),
                    f"{path.relative_to(SRC)}: {imported}",
                )

    def test_research_monitor_reads_only_aggregates_with_the_standard_library(self) -> None:
        # 053 (ADR-0035): pure aggregation; only the read adapter reaches the database driver.
        # No admission, storage, withdrawal or analysis module, and no application domain.
        # 056: the evidence components reuse the approved class derivation of domain.rules
        # (pure standard library) instead of restating it.
        for path in (RESEARCH / "monitor").rglob("*.py"):
            for imported in imports(path):
                self.assertTrue(
                    imported.partition(".")[0] in sys.stdlib_module_names
                    or (path.name == "postgres.py" and imported.startswith("sqlalchemy"))
                    or imported.startswith(
                        (
                            "themis.research.domain.profile.",
                            "themis.research.domain.instrument.",
                            "themis.research.domain.rules.",
                            "themis.research.monitor.",
                        )
                    ),
                    f"{path.relative_to(SRC)}: {imported}",
                )

    def test_research_microdata_uses_only_its_functions_and_the_question_labels(self) -> None:
        # 057 (ADR-0036): only the read adapter reaches the database driver. No admission,
        # storage, withdrawal or analysis module, and no application domain.
        for path in (RESEARCH / "microdata").rglob("*.py"):
            for imported in imports(path):
                self.assertTrue(
                    imported.partition(".")[0] in sys.stdlib_module_names
                    or (path.name == "postgres.py" and imported.startswith("sqlalchemy"))
                    or imported.startswith(
                        (
                            "themis.research.domain.profile.",
                            "themis.research.domain.instrument.",
                            "themis.research.monitor.questions.",
                            "themis.research.microdata.",
                        )
                    ),
                    f"{path.relative_to(SRC)}: {imported}",
                )

    def test_research_never_imports_the_panel(self) -> None:
        for path in RESEARCH.rglob("*.py"):
            for imported in imports(path):
                self.assertFalse(imported.startswith("themis.admin"), str(path.relative_to(SRC)))

    def test_shared_api_never_imports_the_panel(self) -> None:
        # The panel never runs in the shared API process (core/main.py) or its domains.
        for path in THEMIS.rglob("*.py"):
            if path.is_relative_to(THEMIS / "admin"):
                continue
            for imported in imports(path):
                self.assertFalse(imported.startswith("themis.admin"), str(path.relative_to(SRC)))
