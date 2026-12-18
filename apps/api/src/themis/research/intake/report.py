"""Operator report of an import attempt (DA-08): result, rule, row position, column ordinal.

It never contains cell values, non-admitted column names, the declared version, K02,
consent versions, digests, file names or paths, and it is never persisted.
"""

from __future__ import annotations

from dataclasses import dataclass

from .parser import RowError


@dataclass(frozen=True)
class ImportReport:
    result: str
    errors: tuple[RowError, ...] = ()
    admitted_rows: int | None = None
    duplicate_rows: int | None = None
    dry_run: bool = False

    @property
    def accepted(self) -> bool:
        return self.result in ("admitted", "already_admitted")


def render(report: ImportReport) -> list[str]:
    lines = [f"resultado={report.result}"]
    if report.dry_run:
        lines.append("simulacion=si (sin contadores ni escrituras)")
    if report.admitted_rows is not None:
        lines.append(f"filas_admitidas={report.admitted_rows}")
    if report.duplicate_rows is not None:
        lines.append(f"filas_duplicadas={report.duplicate_rows}")
    for error in report.errors:
        parts = [f"regla={error.rule}"]
        if error.position is not None:
            parts.insert(0, f"fila={error.position}")
        if error.column is not None:
            parts.insert(1 if error.position is not None else 0, f"columna={error.column}")
        lines.append(" ".join(parts))
    return lines
