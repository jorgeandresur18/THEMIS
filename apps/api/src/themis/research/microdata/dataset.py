"""Microdata of the responsable's view and export (057, ADR-0036). Standard library only.

A record is what ``microdata.rows`` serves: a pseudonym, the instrument and consent versions and
the answers. Nothing else ever reaches this module: no response key, submission key, organisation
reference, campaign, time or arrival order (so the CSV cannot be ordered or linked by them).

- ``csv_bytes``: one row per response, one column per variable in the order of the instrument;
  a multiple answer is its codes joined by ``|``; a state (NS, PNR, OM, AB, NA, SE) is kept as its
  code, never turned into an answer.
- ``dictionary_bytes``: every column with its question, type, codes and labels, including the
  states and the provenance variables, so the CSV can be read without THEMIS.
- ``view``: the same record as questions with their answer labels, for the panel page.
"""

from __future__ import annotations

import csv
import io
import re
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field

from ..domain.instrument import S1_V04_ITEMS
from ..monitor.questions import (
    DICTIONARY,
    PROVENANCE,
    PROVENANCE_VARIABLES,
    QUESTION_BY_VAR,
    SECTIONS,
    STATE_LABELS,
    activity_label,
)

FORMAT = "THEMIS-MICRODATA v1"
PSEUDONYM = re.compile(r"[0-9a-f]{16}")
META_COLUMNS = ("seudonimo", "instrumento", "consentimiento")
# Never a column, even if a future payload carried it (the database already strips them).
FORBIDDEN = frozenset({"K01", "K02", "M02", "organisation_ref", "response_id", "campaign"})
# Variables of S1 in the order of the instrument (canton and provenances included).
INSTRUMENT_ORDER: tuple[str, ...] = tuple(item.variable for item in S1_V04_ITEMS)
SEPARATOR = "|"


@dataclass(frozen=True)
class Names:
    """Names of the catalogue codes (DPA 2026 provinces and cantons, CIUO 08 groups), if mounted."""

    provinces: Mapping[str, str] = field(default_factory=dict)
    cantons: Mapping[str, str] = field(default_factory=dict)
    occupations: Mapping[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class Record:
    pseudonym: str
    instrument: str
    consent: str
    answers: Mapping[str, object]


def columns(records: Iterable[Record]) -> tuple[str, ...]:
    """Instrument order first; any other variable of an older version after it, sorted."""
    present = {key for r in records for key in r.answers if key not in FORBIDDEN}
    extra = sorted(present.difference(INSTRUMENT_ORDER))
    return (*META_COLUMNS, *INSTRUMENT_ORDER, *extra)


def cell(value: object) -> str:
    if value is None:
        return ""
    if isinstance(value, (list, tuple)):
        return SEPARATOR.join(str(v) for v in value)
    return str(value)


def csv_bytes(records: Sequence[Record]) -> bytes:
    header = columns(records)
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(header)
    for r in sorted(records, key=lambda rec: rec.pseudonym):
        meta = {"seudonimo": r.pseudonym, "instrumento": r.instrument, "consentimiento": r.consent}
        writer.writerow([meta[c] if c in meta else cell(r.answers.get(c)) for c in header])
    return buffer.getvalue().encode("utf-8")


def _label(variable: str, code: str, names: Names) -> str:
    if code in STATE_LABELS:
        question = QUESTION_BY_VAR.get(variable)
        if code == "NA" and question is not None and question.na_label:
            return question.na_label
        return STATE_LABELS[code]
    if variable in PROVENANCE_VARIABLES:
        return PROVENANCE.get(code, code)
    if variable == "V02":
        return names.provinces.get(code, code)
    if variable == "V16":
        return names.cantons.get(code, code)
    if variable == "V21":
        return names.occupations.get(code, code)
    if variable == "V03":
        return activity_label(code)
    question = QUESTION_BY_VAR.get(variable)
    if question is not None:
        return question.labels.get(code, code)
    return code


def dictionary_bytes(names: Names | None = None) -> bytes:
    names = names or Names()
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(("variable", "item", "pregunta", "tipo", "codigo", "etiqueta"))
    writer.writerow(("#formato", "", FORMAT, "", "", f"Diccionario {DICTIONARY}"))
    for column, text in (
        (
            "seudonimo",
            "Seudónimo de la respuesta (16 hexadecimales). No es el código de retiro "
            "ni permite encontrarlo; cambia si la respuesta se retira y se vuelve a enviar.",
        ),
        ("instrumento", "Versión del instrumento con que se respondió."),
        ("consentimiento", "Versión de la hoja de información aceptada."),
    ):
        writer.writerow((column, "", text, "metadato", "", ""))
    items = {item.variable: item for item in S1_V04_ITEMS}
    for variable in INSTRUMENT_ORDER:
        item = items[variable]
        question = QUESTION_BY_VAR.get(variable)
        prompt = question.prompt if question else _PROMPTS.get(variable, variable)
        number = question.item if question else ""
        kind = "múltiple (códigos separados por |)" if item.multi else "simple"
        codes: tuple[str, ...]
        if variable == "V02":
            codes = tuple(sorted(names.provinces))
        elif variable == "V21":
            codes = tuple(sorted(names.occupations))
        elif variable == "V16":
            codes = tuple(sorted(names.cantons))
        else:
            codes = tuple(item.codes)
        if not codes:
            writer.writerow((variable, number, prompt, kind, "", _CATALOGUE.get(variable, "")))
        for code in codes:
            writer.writerow((variable, number, prompt, kind, code, _label(variable, code, names)))
        for state in sorted(item.states):
            writer.writerow(
                (variable, number, prompt, "estado", state, _label(variable, state, names))
            )
    return buffer.getvalue().encode("utf-8")


_PROMPTS = {
    "V16": "Cantón donde se hace el trabajo (opcional).",
    "V06a_P": "Procedencia de la respuesta sobre la afiliación al IESS (Q6a).",
    "P18": "Procedencia del tipo de organización (V18).",
    "PAR": "Procedencia de la actividad registrada de la organización (V20).",
}
_CATALOGUE = {
    "V02": "Código de provincia del catálogo DPA 2026",
    "V16": "Código de cantón del catálogo DPA 2026",
    "V21": "Grupo de la clasificación CIUO 08",
}


@dataclass(frozen=True)
class Answer:
    item: str
    title: str
    prompt: str
    code: str
    label: str


def view(record: Record, names: Names) -> list[tuple[str, list[Answer]]]:
    """Sections of the questionnaire with each answer and its label (states shown as such)."""
    out: list[tuple[str, list[Answer]]] = []
    for _key, title, variables in SECTIONS:
        answers: list[Answer] = []
        for variable in variables:
            answers.append(_answer(record, variable, names))
            if variable == "V02":
                answers.append(_answer(record, "V16", names))
            question = QUESTION_BY_VAR[variable]
            if question.provenance:
                answers.append(_answer(record, question.provenance, names))
        out.append((title, answers))
    return out


def _answer(record: Record, variable: str, names: Names) -> Answer:
    question = QUESTION_BY_VAR.get(variable)
    value = record.answers.get(variable)
    codes = (
        [str(v) for v in value]
        if isinstance(value, (list, tuple))
        else ([] if value is None else [str(value)])
    )
    label = "; ".join(_label(variable, c, names) for c in codes) or "Sin valor"
    return Answer(
        item=question.item if question else "",
        title=question.title if question else _PROMPTS.get(variable, variable),
        prompt=question.prompt if question else "",
        code=cell(value),
        label=label,
    )
