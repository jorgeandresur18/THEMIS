"""Line coverage of themis/* with the standard library only (sys.monitoring, Python 3.12+).

Enable with ``pytest -p _coverage`` (tests/ on PYTHONPATH). No third-party dependency is added.
SQL function bodies executed inside PostgreSQL are not measured; coverage is a complement to,
not a substitute for, requirement-based verification.
"""

import sys
from pathlib import Path
from types import CodeType

import pytest

ROOT = Path(__file__).resolve().parents[1] / "src" / "themis"
TOOL = sys.monitoring.COVERAGE_ID
executed: dict[str, set[int]] = {}


def _line(code: CodeType, line: int) -> object:
    if code.co_filename.startswith(str(ROOT)):
        executed.setdefault(code.co_filename, set()).add(line)
    return sys.monitoring.DISABLE


def pytest_configure(config: pytest.Config) -> None:
    sys.monitoring.use_tool_id(TOOL, "themis-coverage")
    sys.monitoring.register_callback(TOOL, sys.monitoring.events.LINE, _line)
    sys.monitoring.set_events(TOOL, sys.monitoring.events.LINE)


def statements(path: Path) -> set[int]:
    lines: set[int] = set()
    pending = [compile(path.read_text(encoding="utf-8"), str(path), "exec")]
    while pending:
        code = pending.pop()
        lines.update(line for _, _, line in code.co_lines() if line is not None)
        pending.extend(const for const in code.co_consts if isinstance(const, CodeType))
    return lines


def pytest_terminal_summary(terminalreporter: pytest.TerminalReporter) -> None:
    sys.monitoring.set_events(TOOL, 0)
    rows, total_hit, total = [], 0, 0
    for path in sorted(ROOT.rglob("*.py")):
        lines = statements(path)
        if not lines:
            continue
        hit = len(lines & executed.get(str(path), set()))
        total_hit, total = total_hit + hit, total + len(lines)
        rows.append((str(path.relative_to(ROOT.parent)), hit, len(lines)))
    terminalreporter.section("themis line coverage (stdlib sys.monitoring)")
    for name, hit, size in rows:
        terminalreporter.write_line(f"{name:58} {hit:5}/{size:<5} {100 * hit / size:6.1f}%")
    terminalreporter.write_line(
        f"{'TOTAL':58} {total_hit:5}/{total:<5} {100 * total_hit / total:6.1f}%"
    )
