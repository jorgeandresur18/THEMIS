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
from .questions import DICTIONARY, QUESTIONS, activity_label
from .results import Distribution, distribution, indicators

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
    # 056 (r0012): variable -> JSON shape -> count (V13: responses holding a set of codes).
    shapes: Mapping[str, Mapping[str, int]] = field(default_factory=dict)
    # 056 (r0012): configuration (CD-3, CD-4, CD-5) -> class -> count.
    classes: Mapping[str, Mapping[str, int]] = field(default_factory=dict)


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


def distributions(
    snapshot: Snapshot,
    names: Mapping[str, str],
    occupations: Mapping[str, str] | None = None,
) -> dict[str, Distribution]:
    """056: the marginal of every closed question of S1 with the denominators of §13.2."""
    out: dict[str, Distribution] = {}
    for q in QUESTIONS:
        labels: Mapping[str, str] = {}
        if q.variable == "V02":
            labels = {
                c: names.get(c) or TERRITORIAL.get(c) or c
                for c in snapshot.marginals.get("V02", {})
            }
        elif q.variable == "V21":
            groups = occupations or {}
            labels = {
                c: groups.get(c) or f"Subgrupo CIUO 08 {c.removeprefix('ciuo_')}"
                for c in snapshot.marginals.get("V21", {})
            }
        elif q.variable in ("V03", "V20"):
            labels = {c: activity_label(c) for c in q.labels}
        shape = snapshot.shapes.get(q.variable, {})
        out[q.variable] = distribution(
            q,
            snapshot.marginals.get(q.variable, {}),
            snapshot.stored,
            labels=labels,
            answered_sets=int(shape.get("array", 0)) if q.multi else None,
            provenance=snapshot.marginals.get(q.provenance) if q.provenance else None,
        )
    return out


def campaign_instruments(snapshot: Snapshot) -> tuple[str, ...]:
    return tuple(sorted({v for c in snapshot.campaigns for v in c.instruments}))


def open_campaign(snapshot: Snapshot) -> bool:
    return any(c.status in ("open", "paused") for c in snapshot.campaigns)


def export_csv(
    snapshot: Snapshot,
    names: Mapping[str, str],
    day: date,
    occupations: Mapping[str, str] | None = None,
) -> bytes:
    """Controlled scientific export: aggregates only, every small cell suppressed.

    Never a response, a code of a person, an organisation reference or a time finer than the
    campaign. The bytes are reproducible for the same snapshot and day, so the audit keeps their
    SHA-256 as the identity of what left the server. 056: every closed question of S1 (each table
    sums to N with all its states, suppressed as one table), the provenance of V06a, V18 and V20,
    and the class counts of E1 to E4 and CD-3 to CD-5; shares are not exported.
    """
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(["THEMIS", "exportación agregada del panel privado", day.isoformat()])
    writer.writerow(["perfil", snapshot.profile])
    writer.writerow(["instrumento", ", ".join(campaign_instruments(snapshot)) or "sin campaña"])
    writer.writerow(["diccionario", DICTIONARY])
    writer.writerow(
        [
            "estado",
            "provisional: campaña en curso" if open_campaign(snapshot) else "campaña sin recopilar",
        ]
    )
    writer.writerow(["umbral de supresión", THRESHOLD])
    writer.writerow([])
    writer.writerow(["tabla", "categoría", "respuestas"])
    total = progress(snapshot)
    for name, value in suppress([("Recibidas", total.received), ("Válidas", total.valid)]):
        writer.writerow(["totales", name, value])
    for variable, dist in distributions(snapshot, names).items():
        title = f"{dist.question.item} {dist.question.title}"
        if variable in ("V02", "V03", "V18", "V20"):
            title = dict(MARGINALS)[variable]  # the titles of 053, unchanged
        rows = [(r.label, r.n) for r in (*dist.values, *dist.missing, *dist.applicability)]
        for name, value in suppress(rows):
            writer.writerow([title, name, value])
        if dist.provenance:
            for name, value in suppress([(r.label, r.n) for r in dist.provenance]):
                writer.writerow([f"{title}: procedencia", name, value])
    for indicator in indicators(snapshot.marginals, snapshot.classes, snapshot.stored):
        d = indicator.definition
        rows = [
            ("V (la proposición se cumple según lo declarado)", indicator.v),
            ("F (no se cumple según lo declarado)", indicator.f),
            ("I por no sé o prefiero no responder", indicator.unknown),
            ("I con alguna omisión", indicator.omitted),
            ("NAp (no aplica)", indicator.nap),
        ]
        for name, value in suppress(rows):
            writer.writerow([f"{d.code} {d.title}", name, value])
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


# --- 056: public follow-up of R1 ---------------------------------------------------------
PUBLIC_FORMAT = "THEMIS-R1-PROGRESS v1"
PUBLIC_FILE = "r1-progress.json"
PUBLIC_PROFILES = frozenset({"real/production", "real/verification"})


def public_progress(snapshot: Snapshot, day: date) -> dict[str, object] | None:
    """The only figures of the study that leave the panel for the public site (056).

    The valid responses rounded down to a multiple of THRESHOLD, once per business day: under
    the threshold it says «Menos de 10», never the exact figure, and a day's value hides the
    moment of each response. Only the real campaign (THM-INSTR-) of a real profile, never a
    synthetic pilot. It carries no result: results are published only through the disclosure
    control of MNE-09/10 with their own authorisation, never because a count is reached.
    """
    if snapshot.profile not in PUBLIC_PROFILES:
        return None
    real = [c for c in snapshot.campaigns if any(v.startswith("THM-") for v in c.instruments)]
    if not real:
        return None
    campaign = max(real, key=lambda c: (c.opens_on, c.code))
    valid = progress(snapshot).valid
    floor = valid // THRESHOLD * THRESHOLD
    return {
        "format": PUBLIC_FORMAT,
        "study": "Estudio sobre condiciones de trabajo en Ecuador (R1)",
        "source": "Cuestionario voluntario de THEMIS",
        "status": campaign.status,
        "opens_on": campaign.opens_on.isoformat(),
        "deadline": campaign.deadline.isoformat(),
        "goal": GOAL,
        "participation": {"below_threshold": floor == 0, "at_least": floor},
        "threshold": THRESHOLD,
        "updated_on": day.isoformat(),
        "results": {"status": "not_published"},
    }


class PublicProgress:
    """Writes ``r1-progress.json`` in the public folder once per business day (056)."""

    def __init__(self, folder: Path | None) -> None:
        self._path = folder / PUBLIC_FILE if folder is not None else None

    def _written(self) -> tuple[object, object] | None:
        if self._path is None:
            return None
        try:
            raw = json.loads(self._path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return None
        return (raw.get("updated_on"), raw.get("status")) if isinstance(raw, dict) else None

    def record(self, snapshot: Snapshot, day: date) -> bool:
        """True when the file was written: a new business day, or a change of campaign status
        (for example, the close), which reveals nothing about a response."""
        if self._path is None:
            return False
        payload = public_progress(snapshot, day)
        if payload is None or self._written() == (payload["updated_on"], payload["status"]):
            return False
        self._path.parent.mkdir(parents=True, exist_ok=True)
        temporary = self._path.with_suffix(".tmp")
        temporary.write_text(json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")
        # The public web reads it with another user: readable by all, whatever the umask.
        os.chmod(temporary, 0o644)
        os.replace(temporary, self._path)
        return True
