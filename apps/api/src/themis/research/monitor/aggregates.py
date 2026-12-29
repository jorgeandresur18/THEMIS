"""Aggregates of the private research panel (053, ADR-0035, Proposed). Standard library only.

The panel shows the researcher in charge how the campaign is going without exposing a response:
- counts of the whole campaign and marginal counts by one variable at a time (province, type and
  activity of the organisation, activity of the job), never a cross of two variables;
- the progress towards the goal of valid responses;
- a cumulative total per business day, sampled by the panel itself (``DailyTotals``): the
  responses carry no timestamp, so no finer time ever exists.

Exports leave the server, so every exported cell under the disclosure threshold is suppressed,
with a complementary suppression when a single cell of a table would be recoverable from its
total. Nothing here is a publication: publishing follows the disclosure control of MNE-09/10.
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import os
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

from ..domain.instrument import V03_SECTIONS

# R-09 (042): the goal and the strict cap of the campaign.
GOAL = 400
CAP = 500
# R-13: provisional disclosure threshold, a minimum and never a guarantee of anonymity.
THRESHOLD = 10
SUPPRESSED = "<10"
# States of an item (instrument): grouped as one row, never shown one by one in a table.
STATES = frozenset({"NS", "PNR", "OM", "AB", "NA", "SE"})
NO_ANSWER = "Sin respuesta, no sabe o no aplica"

# Variables of the marginal tables, in display order, with their Spanish title.
MARGINALS: tuple[tuple[str, str], ...] = (
    ("V02", "Provincia del lugar de trabajo"),
    ("V03", "Actividad del trabajo (grupo CIIU)"),
    ("V18", "Tipo de organización"),
    ("V20", "Actividad registrada de la organización (grupo CIIU)"),
)
V18_LABELS: Mapping[str, str] = {
    "SYN-V18-PRIV": "Empresa o sociedad privada",
    "SYN-V18-PUB": "Entidad del sector público",
    "SYN-V18-EPS": "Economía popular y solidaria",
    "SYN-V18-NFL": "Sin fines de lucro",
    "SYN-V18-INT": "Organismo internacional",
    "SYN-V18-OTR": "Otro tipo",
    "SYN-V18-PNAT": "Persona particular",
}
TERRITORIAL = {"multi_province": "Varias provincias", "special_or_undetermined": "Zona especial"}

# Counters of admission.counters shown by the panel (closed list; CNT-08 and later are internal).
COUNTERS: tuple[tuple[str, str], ...] = (
    ("CNT-01", "Hojas de información abiertas"),
    ("CNT-02", "Consentimientos"),
    ("CNT-03", "Rechazos del consentimiento"),
    ("CNT-04", "Terminadas por la edad (F1)"),
    ("CNT-05", "Terminadas por el requisito de trabajo (F2)"),
    ("CNT-06", "Respuestas recibidas"),
    ("CNT-07", "Duplicados rechazados"),
    ("CNT-09", "Envíos rechazados por validación"),
    ("CNT-10", "Retiros aplicados"),
    ("CNT-11", "Rechazadas tras el límite"),
    ("CNT-12", "Rechazadas tras el plazo"),
)


def label(variable: str, code: str, names: Mapping[str, str]) -> str:
    """Spanish label of a code; the code itself when none is known."""
    if code in STATES:
        return NO_ANSWER
    if variable == "V02":
        return names.get(code) or TERRITORIAL.get(code) or code
    if variable in ("V03", "V20"):
        sections = V03_SECTIONS.get(code)
        return f"Grupo {int(code[-2:])} (CIIU {', '.join(sections)})" if sections else code
    if variable == "V18":
        return V18_LABELS.get(code, code)
    return code


@dataclass(frozen=True)
class Campaign:
    code: str
    status: str
    opens_on: date
    deadline: date
    reason: str | None
    instruments: tuple[str, ...]


@dataclass(frozen=True)
class Snapshot:
    """What the panel reads from the scientific cluster, already aggregated by the database."""

    profile: str
    campaigns: tuple[Campaign, ...]
    counters: Mapping[str, int]
    stored: int
    with_organisation: int
    organisations: int
    withdrawals_pending: int
    # variable -> code -> count; one variable at a time.
    marginals: Mapping[str, Mapping[str, int]] = field(default_factory=dict)


@dataclass(frozen=True)
class Progress:
    received: int
    valid: int
    goal: int
    cap: int

    @property
    def percent(self) -> int:
        return min(100, self.valid * 100 // self.goal) if self.goal else 0


def progress(snapshot: Snapshot) -> Progress:
    """Received: every admitted response (CNT-06). Valid (provisional): the ones still stored,
    after withdrawals; the definitive N_val is computed on the frozen snapshot (RB-17)."""
    return Progress(snapshot.counters.get("CNT-06", 0), snapshot.stored, GOAL, CAP)


def table(
    variable: str, counts: Mapping[str, int], names: Mapping[str, str]
) -> list[tuple[str, int]]:
    """One marginal table: the states of the item grouped in one row, the rest by count."""
    rows: dict[str, int] = {}
    for code, count in counts.items():
        key = label(variable, code, names)
        rows[key] = rows.get(key, 0) + count
    return sorted(rows.items(), key=lambda row: (row[0] == NO_ANSWER, -row[1], row[0]))


def suppress(rows: list[tuple[str, int]]) -> list[tuple[str, str]]:
    """Cells under THRESHOLD shown as «<10», plus one more when only one would be hidden: a single
    hidden cell is the total minus the others (complementary suppression)."""
    hidden = {i for i, (_, n) in enumerate(rows) if 0 < n < THRESHOLD}
    if len(hidden) == 1 and len(rows) > 1:
        visible = [i for i in range(len(rows)) if i not in hidden and rows[i][1] > 0]
        if visible:
            hidden.add(min(visible, key=lambda i: rows[i][1]))
    return [(name, SUPPRESSED if i in hidden else str(n)) for i, (name, n) in enumerate(rows)]


def export_csv(snapshot: Snapshot, names: Mapping[str, str], day: date) -> bytes:
    """Controlled scientific export: aggregates only, every small cell suppressed.

    Never a response, a code of a person, an organisation reference or a time finer than the
    campaign. The bytes are reproducible for the same snapshot and day, so the audit keeps their
    SHA-256 as the identity of what left the server.
    """
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(["THEMIS", "exportación agregada del panel privado", day.isoformat()])
    writer.writerow(["perfil", snapshot.profile])
    writer.writerow(["umbral de supresión", THRESHOLD])
    writer.writerow([])
    writer.writerow(["tabla", "categoría", "respuestas"])
    total = progress(snapshot)
    for name, value in suppress([("Recibidas", total.received), ("Válidas", total.valid)]):
        writer.writerow(["totales", name, value])
    for variable, title in MARGINALS:
        rows = table(variable, snapshot.marginals.get(variable, {}), names)
        for name, value in suppress(rows):
            writer.writerow([title, name, value])
    return out.getvalue().encode("utf-8")


def digest(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


class DailyTotals:
    """Cumulative totals per business day, sampled by the panel (state file of the panel only).

    Each sample keeps, for its day, the largest cumulative count seen. The difference between
    consecutive days is the number received that day (approximate when the panel was stopped).
    """

    def __init__(self, path: Path) -> None:
        self._path = path

    def read(self) -> dict[str, dict[str, int]]:
        try:
            raw = json.loads(self._path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return {}
        if not isinstance(raw, dict):
            return {}
        return {
            day: {k: int(v) for k, v in row.items() if k in ("received", "valid")}
            for day, row in raw.items()
            if isinstance(day, str) and isinstance(row, dict)
        }

    def record(self, day: date, current: Progress) -> None:
        data = self.read()
        row = data.get(day.isoformat(), {})
        data[day.isoformat()] = {
            "received": max(row.get("received", 0), current.received),
            "valid": current.valid,
        }
        self._path.parent.mkdir(parents=True, exist_ok=True)
        temporary = self._path.with_suffix(".tmp")
        temporary.write_text(json.dumps(dict(sorted(data.items())), indent=1), encoding="utf-8")
        os.replace(temporary, self._path)

    def daily(self) -> list[tuple[str, int, int]]:
        """(day, received that day, cumulative received), oldest first."""
        rows: list[tuple[str, int, int]] = []
        previous = 0
        for day, row in sorted(self.read().items()):
            cumulative = row.get("received", 0)
            rows.append((day, max(0, cumulative - previous), cumulative))
            previous = cumulative
        return rows


def counter_rows(counters: Mapping[str, int]) -> Iterable[tuple[str, int]]:
    return ((title, counters.get(code, 0)) for code, title in COUNTERS)
