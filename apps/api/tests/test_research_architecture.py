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
        for path in THEMIS.rglob("*.py"):
            if path.is_relative_to(RESEARCH):
                continue
            for imported in imports(path):
                self.assertFalse(
                    imported == "themis.research" or imported.startswith("themis.research."),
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

    def test_domain_a_importer_is_not_reused_by_research(self) -> None:
        for path in RESEARCH.rglob("*.py"):
            for imported in imports(path):
                self.assertFalse(imported.startswith("themis.hermes"), str(path.relative_to(SRC)))

    def test_research_storage_does_not_import_application_domains(self) -> None:
        for path in (RESEARCH / "storage").rglob("*.py"):
            for imported in imports(path):
                self.assertTrue(
                    imported.partition(".")[0] in (sys.stdlib_module_names | {"sqlalchemy"})
                    or imported.startswith("themis.research."),
                    f"{path.relative_to(SRC)}: {imported}",
                )
