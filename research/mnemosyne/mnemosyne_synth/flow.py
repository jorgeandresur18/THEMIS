"""Recorrido del instrumento S0 (cuestionario §6): consentimiento, filtros, saltos,
invalidaciones al volver atrás, envío explícito (PP-11) y asignación OM/AB/SE.

Es un modelo en memoria para validar reglas con datos sintéticos; no es un formulario.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from .catalog import Catalog
from .instrument import (
    AB,
    CATALOG_VERSION,
    CONSENT_VERSION,
    INSTRUMENT_VERSION,
    ITEM_BY_ID,
    ITEM_ORDER,
    MULTI_PROVINCE,
    OM,
    PNR,
    SE,
)
from .rules import presentation_condition

Answer = str | tuple[str, ...]


class FlowError(RuntimeError):
    pass


@dataclass(frozen=True)
class Outcome:
    """Resultado de una sesión. ``record`` solo existe para un envío explícito admitido."""

    kind: str  # declined_c1 | exited_c1 | ended_f1 | exited_f1 | ended_f2 | exited_f2 |
    #            abandoned | submitted | rejected_rl01
    record: dict[str, object] | None = None


@dataclass
class Session:
    catalog: Catalog
    consent_version: str = CONSENT_VERSION
    instrument_version: str = INSTRUMENT_VERSION
    consent: bool | None = None
    f1: str | None = None
    f2: str | None = None
    answers: dict[str, Answer] = field(default_factory=dict)
    presented: set[str] = field(default_factory=set)
    _ended: str | None = None

    def __post_init__(self) -> None:
        if self.catalog.catalog_version != CATALOG_VERSION:
            raise FlowError("catálogo distinto del vinculado al instrumento")

    # ---- entrada ----
    def accept_consent(self, version: str, current: frozenset[str]) -> None:
        if version not in current:
            raise FlowError("RL-01: hoja de información no vigente")
        self.consent_version = version
        self.consent = True

    def decline_consent(self) -> Outcome:
        self._ended = "declined_c1"
        return Outcome("declined_c1")

    def answer_f1(self, value: str | None) -> Outcome | None:
        self._require(self.consent is True, "F1 requiere C1 aceptado")
        if value is None:
            return Outcome("exited_f1")
        self.f1 = value
        if value != "yes":
            self._ended = "ended_f1"
            return Outcome("ended_f1")
        return None

    def answer_f2(self, value: str | None) -> Outcome | None:
        self._require(self.f1 == "yes", "F2 requiere F1 = Sí")
        if value is None:
            return Outcome("exited_f2")
        self.f2 = value
        if value != "yes":
            self._ended = "ended_f2"
            return Outcome("ended_f2")
        return None

    # ---- bloque sustantivo ----
    def _require(self, cond: bool, msg: str) -> None:
        if not cond or self._ended:
            raise FlowError(msg)

    def _snapshot(self) -> dict[str, object]:
        return {ITEM_BY_ID[i].variable: v for i, v in self.answers.items()}

    def is_enabled(self, item_id: str) -> bool:
        """Condición de presentación con las respuestas actuales (no presentadas = AB)."""
        snap = self._snapshot()
        for prev in ITEM_ORDER:
            if prev == item_id:
                break
            var = ITEM_BY_ID[prev].variable
            if var not in snap:
                snap[var] = OM if prev in self.presented else AB
        return presentation_condition(ITEM_BY_ID[item_id].variable, snap, self.catalog)

    def present(self, item_id: str) -> None:
        self._require(self.f2 == "yes", "el bloque sustantivo requiere F2 = Sí")
        if item_id not in ITEM_BY_ID:
            raise FlowError(f"ítem desconocido {item_id}")
        if not self.is_enabled(item_id):
            raise FlowError(f"{item_id} no está habilitado")
        self.presented.add(item_id)

    def answer(self, item_id: str, value: Answer | None) -> None:
        """Presenta y responde. ``None`` deja el ítem en blanco (OM al enviar)."""
        self.present(item_id)
        old = self.answers.get(item_id)
        if value is None:
            self.answers.pop(item_id, None)
        else:
            self.answers[item_id] = value
        if old != value:
            self._invalidate(item_id)

    def _forget(self, item_id: str) -> None:
        self.answers.pop(item_id, None)
        self.presented.discard(item_id)

    def _invalidate(self, changed: str) -> None:
        """Invalidaciones del cuestionario §6 al cambiar respuestas anteriores."""
        if changed == "Q2":
            self._forget("Q3")
        if changed == "Q1":
            q2 = self.answers.get("Q2")
            if self.answers.get("Q1") == PNR:
                self._forget("Q2")
            elif q2 == MULTI_PROVINCE and self.answers.get("Q1") not in (
                "itinerant",
                "no_fixed_site",
            ):
                self.answers.pop("Q2", None)
            if not self.is_enabled("Q3"):
                self._forget("Q3")
        if changed == "Q11a" and self.answers.get("Q11a") != "yes":
            self._forget("Q11b")
            self._forget("Q11c")

    # ---- cierre ----
    def abandon(self) -> Outcome:
        """Salir sin enviar: no se crea fila ni estados (PP-11)."""
        self._ended = "abandoned"
        return Outcome("abandoned")

    def submit(self, *, k01: str, k02: str, current_consent: frozenset[str]) -> Outcome:
        """Envío explícito confirmado; clasifica cada ítem con la rama vigente."""
        self._require(self.f2 == "yes", "solo se envía tras los filtros")
        if self.consent_version not in current_consent:
            self._ended = "rejected_rl01"
            return Outcome("rejected_rl01")
        rec: dict[str, object] = {
            "K01": k01,
            "K02": k02,
            "M01a": self.instrument_version,
            "M01b": self.consent_version,
        }
        for item_id in ITEM_ORDER:
            var = ITEM_BY_ID[item_id].variable
            if not presentation_condition(var, rec, self.catalog):
                rec[var] = SE
            elif item_id in self.answers:
                rec[var] = self.answers[item_id]
            elif item_id in self.presented:
                rec[var] = OM
            else:
                rec[var] = AB
        self._ended = "submitted"
        return Outcome("submitted", rec)


def new_session(catalog: Catalog, current_consent: frozenset[str]) -> Session:
    """Sesión con C1, F1 y F2 afirmativos (atajo para casos sintéticos)."""
    s = Session(catalog)
    s.accept_consent(CONSENT_VERSION, current_consent)
    s.answer_f1("yes")
    s.answer_f2("yes")
    return s
