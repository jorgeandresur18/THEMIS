"""Validación (RL-01, RL-03, RL-04, RL-11) y derivaciones analíticas (E1-E4, CD-1 a CD-5).

Fuentes: diccionario v0.1 §§4-6 y protocolo v0.1 §§6-7 y 12. Las derivaciones nunca
modifican la fila ni imputan estados (PA-16).
"""

from __future__ import annotations

import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from decimal import Decimal

from .catalog import Catalog, derive_region
from .instrument import (
    AB,
    DECLARED,
    DERIVED,
    ITEM_BY_VAR,
    MULTI_PROVINCE,
    NA,
    NONSUBSTANTIVE_APPLICABLE,
    NS,
    OM,
    PNR,
    RECORD_COLUMNS,
    RETIRED_CODES,
    S1_ITEMS,
    S1_V03_ITEMS,
    S1_VARIABLES,
    SE,
    STATE_CODES,
    TECHNICAL_COLUMNS,
    V13_EXCLUSIVE,
    V18_DERIVABLE,
    Item,
    VersionEntry,
)

Record = Mapping[str, object]

# Lógica de cuatro estados (protocolo §7.3)
# Estados lógicos V, F, I y NAp (protocolo §7.3); `IND` es el nombre de la constante de I.
V, F, IND, NAP = "V", "F", "I", "NAp"


class Rejection(ValueError):
    def __init__(self, rule: str, detail: str) -> None:
        super().__init__(f"{rule}: {detail}")
        self.rule = rule
        self.detail = detail


# --------------------------------------------------------------------------------------
# Bandas (el generador conoce importes, horas y duraciones; solo se guarda la banda)
# --------------------------------------------------------------------------------------


def tenure_band(months: int, days: int = 0) -> str:
    """Bandas B1-B5 (protocolo §6.1). La duración es (meses completos, días adicionales)."""
    if months < 0 or days < 0:
        raise ValueError("duración negativa")
    exact = days == 0
    if months < 6:
        return "b1"
    if months < 12 or (months == 12 and exact):
        return "b2"
    if months < 36 or (months == 36 and exact):
        return "b3"
    if months < 60 or (months == 60 and exact):
        return "b4"
    return "b5"


def hours_band(hours: Decimal) -> str:
    """Bandas de V08 con límites que admiten medias horas (cuestionario Q9)."""
    if hours < 20:
        return "h_lt20"
    if hours < 40:
        return "h20_39"
    if hours == 40:
        return "h40"
    if hours <= 48:
        return "h41_48"
    return "h_gt48"


def pay_band(gross_monthly_usd: Decimal, sbu: Decimal = Decimal("482")) -> str:
    """Bandas de V09 por múltiplos exactos del SBU (D-28, diccionario §11.3)."""
    if gross_monthly_usd < 0:
        raise ValueError("importe negativo")
    m = gross_monthly_usd / sbu
    if m < 1:
        return "p1"
    if m < Decimal("1.5"):
        return "p2"
    if m < 2:
        return "p3"
    if m < 3:
        return "p4"
    return "p5"


def delay_frequency(due: int, not_on_time: int) -> str:
    """Q13 (HARM-01): sobre pagos con plazo vencido en la ventana. NA si no venció ninguno."""
    if due < 0 or not_on_time < 0 or not_on_time > due:
        raise ValueError("recuentos incoherentes")
    if due == 0:
        return NA
    if not_on_time == 0:
        return "never"
    if not_on_time == due:
        return "always"
    if 2 * not_on_time < due:
        return "occasional"
    return "frequent"


# --------------------------------------------------------------------------------------
# Validación de una fila (RL-03, RL-04)
# --------------------------------------------------------------------------------------

_DATE = re.compile(r"\d{4}-\d{2}-\d{2}|\d{4}-W\d{2}")


def presentation_condition(variable: str, rec: Record, cat: Catalog) -> bool:
    """Condición de presentación (diccionario §4.1) evaluada con los valores guardados."""
    if variable == "V02":
        return rec.get("V17") != PNR  # exclusión: OM/AB cumplen
    if variable == "V16":
        return rec.get("V17") == "fixed_site" and cat.is_regular_province(rec.get("V02"))
    if variable in ("V06b", "V06c"):
        return rec.get("V06a") == "yes"
    return True


def _check_value(variable: str, value: object, cat: Catalog, item: Item | None = None) -> None:
    item = item if item is not None else ITEM_BY_VAR[variable]
    if item.multi:
        if isinstance(value, str):
            if value in STATE_CODES:
                if value not in item.states:
                    raise Rejection("RL-04 (a)", f"estado {value} no admitido en {variable}")
                return
            raise Rejection("RL-04 (a)", f"{variable} debe ser un conjunto de códigos")
        if not isinstance(value, (tuple, list)) or not value:
            raise Rejection("RL-04 (a)", f"{variable} vacío o con tipo no admitido")
        codes = list(value)
        if any(not isinstance(c, str) for c in codes):
            raise Rejection("RL-04 (a)", f"{variable} con códigos no textuales")
        if len(set(codes)) != len(codes):
            raise Rejection("RL-04 (d)", f"{variable} con códigos repetidos")
        # Codes and exclusivity come from the validated version (R-AC19-01): `none` is
        # exclusive only if that version lists it; states are always exclusive.
        exclusive = [
            c for c in codes if c in STATE_CODES or (c == V13_EXCLUSIVE and c in item.codes)
        ]
        if exclusive and len(codes) > 1:
            raise Rejection("RL-04 (d)", f"{variable} combina opciones excluyentes")
        for c in codes:
            if c not in item.codes:
                raise Rejection("RL-04 (a)", f"código {c!r} no listado en {variable}")
        return
    if not isinstance(value, str):
        raise Rejection("RL-04 (a)", f"{variable} no es texto")
    if value in STATE_CODES:
        if value not in item.states:
            raise Rejection("RL-04 (a)", f"estado {value} no admitido en {variable}")
        return
    if value in RETIRED_CODES.get(variable, ()):
        raise Rejection("RL-04 (a)", f"código retirado en {variable}; no se reutiliza")
    if item.territorial:
        if cat.is_special(value):
            raise Rejection("RL-04 (h)", f"unidad especial en {variable}")
        if variable == "V02":
            if value in item.codes or cat.is_regular_province(value):
                return
            raise Rejection("RL-04 (a)", f"provincia {value!r} no listada")
        return  # V16: se valida con su provincia en validate_record
    if value not in item.codes:
        raise Rejection("RL-04 (a)", f"código {value!r} no listado en {variable}")


# Rules of this validator that a canonical instrument payload cannot express (dictionary
# §4.1 and protocol §6): presentation and skip conditions, territorial semantics and the
# multiple-choice item. A version may change ordinary codes and states, but not these.
_SKIP_TARGETS: frozenset[str] = frozenset({"V02", "V16", "V06b", "V06c"})
_TERRITORIAL: frozenset[str] = frozenset({"V02", "V16"})
_MULTIPLE: frozenset[str] = frozenset({"V13"})
_STRUCTURAL: tuple[str, ...] = ("V17", "V02", "V16", "V06a", "V06b", "V06c", "V13")
_REFERENCED_CODES: Mapping[str, frozenset[str]] = {
    "V17": frozenset({"fixed_site", "itinerant", "no_fixed_site"}),  # V16 and RL-04 (f)
    "V06a": frozenset({"yes"}),  # V06b and V06c
}


_S1_ITEM: Mapping[str, Item] = {i.variable: i for i in S1_ITEMS if i.variable in S1_VARIABLES}
# 030 (S1 v0.3): provenance of V06a, whose only rule is the entailment from V05 = yes.
_V06A_P: Item = next(i for i in S1_V03_ITEMS if i.variable == "V06a_P")
_UNANSWERED = frozenset({OM, AB})


def _check_employer(rec: Record) -> None:
    """RL-04 (i), S1 only: V18, P18, V20 and PAR as one of the routes of the employer item.

    Selected entry: V18 derivable and ``derived``; V20 a group with PAR ``derived``, or NS with
    PAR ``unknown``. Declared type: any V18 category and ``declared``. No type: a state and
    ``unknown``. The registered activity is never declared (protocol §10.5), a blank or
    unreached item leaves the four variables together, and PNR in V20 only with PNR in V18.
    R10B-09 (024-F.17): with the organisation not found or not identified, a declared type
    left blank is an omission (V18 ``OM``) while the route itself was answered (V20 ``NS``,
    not derived); NS in V18 only when the person chose «No sé».
    The server cannot check the derivation itself: it is a claim of the client (OV-05-11).
    """
    v18, p18, v20, par = (rec["V18"], rec["P18"], rec["V20"], rec["PAR"])
    if p18 == DERIVED:
        type_ok = v18 in V18_DERIVABLE
    elif p18 == DECLARED:
        type_ok = v18 not in STATE_CODES
    else:
        type_ok = v18 in STATE_CODES
    if not (
        type_ok
        and (v20 not in STATE_CODES) == (par == DERIVED)
        and (par != DERIVED or p18 == DERIVED)
        and (v20 not in _UNANSWERED or v18 == v20)
        and (v18 not in _UNANSWERED or v20 == v18 or (v18 == OM and v20 == NS))
        and (v20 != PNR or v18 == PNR)
    ):
        raise Rejection("RL-04 (i)", "combinación incoherente del ítem de organización")


def _check_affiliation_provenance(rec: Record) -> None:
    """RL-04 (j), S1 v0.3 only: V06a is derived from V05 = yes, and declared otherwise.

    Affiliated by that job now or at its end entails «affiliated at some moment during that job»,
    so the form does not ask V06a and stores `yes` marked `derived`. Any other value of V05
    (no, a state, blank or unreached) leaves V06a asked and `declared`; nothing is inferred
    from an affiliation by another job, which the item excludes.
    """
    derived = rec["V05"] == "yes"
    if rec["V06a_P"] != (DERIVED if derived else DECLARED) or (derived and rec["V06a"] != "yes"):
        raise Rejection("RL-04 (j)", "procedencia de V06a incoherente con V05")


class UnsupportedInstrument(ValueError):
    """The version needs rules this validator cannot represent; it is never validated."""


def require_supported_items(items: Sequence[Item]) -> None:
    """Refuse a version whose structure differs from the rules this validator implements.

    No fallback: an unsupported version is rejected, never validated with S0 v0.2 rules.
    """
    by_variable = {item.variable: item for item in items}
    if len(by_variable) != len(items):
        raise UnsupportedInstrument("variables repetidas en la versión")
    if any(variable not in by_variable for variable in _STRUCTURAL):
        raise UnsupportedInstrument("faltan variables de presentación o de salto")
    for item in items:
        codes = set(item.codes)
        if item.territorial != (item.variable in _TERRITORIAL):
            raise UnsupportedInstrument(
                f"semántica territorial no representable en {item.variable}"
            )
        if item.multi != (item.variable in _MULTIPLE):
            raise UnsupportedInstrument(f"selección múltiple no representable en {item.variable}")
        if (SE in item.states) != (item.variable in _SKIP_TARGETS):
            raise UnsupportedInstrument(f"regla de salto no representable en {item.variable}")
        if len(codes) != len(item.codes) or codes & STATE_CODES:
            raise UnsupportedInstrument(f"códigos repetidos o reservados en {item.variable}")
        if codes & set(RETIRED_CODES.get(item.variable, ())):
            raise UnsupportedInstrument(f"código retirado reutilizado en {item.variable}")
    for variable in _TERRITORIAL:
        if by_variable[variable].codes != ITEM_BY_VAR[variable].codes:
            raise UnsupportedInstrument(f"semántica territorial no representable en {variable}")
    # S1 (HER-10b): the four employer variables come together, with exactly the codes whose
    # combinations ``_check_employer`` knows; any other set is not representable.
    s1 = S1_VARIABLES & by_variable.keys()
    if s1 and (s1 != S1_VARIABLES or any(by_variable[v] != _S1_ITEM[v] for v in s1)):
        raise UnsupportedInstrument("ítem de organización no representable")
    if "V06a_P" in by_variable and (
        by_variable["V06a_P"] != _V06A_P
        or "yes" not in by_variable["V06a"].codes
        or "V05" not in by_variable
        or "yes" not in by_variable["V05"].codes
    ):
        raise UnsupportedInstrument("procedencia de V06a no representable")
    for variable, referenced in _REFERENCED_CODES.items():
        if not referenced <= set(by_variable[variable].codes):
            raise UnsupportedInstrument(f"condición de presentación no representable en {variable}")


def validate_record(
    rec: Record,
    cat: Catalog,
    registry: Mapping[str, VersionEntry],
    *,
    current_consent: frozenset[str] | None = None,
    items: Mapping[str, Item] | None = None,
) -> None:
    """Rechaza la fila con la primera regla incumplida. No corrige ni copia valores.

    ``items`` son los ítems de la versión aprobada y anclada que se valida (por variable);
    por omisión, los del instrumento S0 v0.2 portado (oráculo histórico de MNE-08). Con
    ``items``, los códigos, estados y la exclusividad de V13 salen de esa versión; su
    estructura de saltos, territorio y selección múltiple debe ser la que este validador
    representa (``require_supported_items``). Si no lo es, la fila se rechaza (RL-03), sin
    recurrir a S0 v0.2.
    """
    if items is not None:
        # O-B (HER-04 closure §7): the mapping must be keyed by each item's own variable.
        if any(key != item.variable for key, item in items.items()):
            raise Rejection("RL-03", "mapeo de variables incoherente con la versión")
        try:
            require_supported_items(tuple(items.values()))
        except UnsupportedInstrument as exc:
            raise Rejection("RL-03", f"versión no representable por el validador: {exc}") from None
    spec = items if items is not None else ITEM_BY_VAR
    columns = RECORD_COLUMNS if items is None else (*TECHNICAL_COLUMNS, *spec)
    extra = [c for c in rec if c not in columns]
    if "M02" in extra:
        raise Rejection("RL-04 (g)", "M02 excluida (marca temporal por respuesta)")
    if extra:
        raise Rejection("RL-04 (b)", "columna no listada o identificativa")
    missing = [c for c in columns if c not in rec]
    if missing:
        raise Rejection("RL-04 (b)", "faltan columnas del diccionario")
    for col, val in rec.items():
        vals = val if isinstance(val, (tuple, list)) else [val]
        if any(isinstance(v, str) and _DATE.search(v) for v in vals):
            raise Rejection("RL-04 (g)", f"marca temporal en {col}")
    entry = registry.get(str(rec["M01a"]))
    if entry is None or entry.retired:
        raise Rejection("RL-03", "versión de instrumento desconocida o retirada")
    if rec["M01b"] not in entry.consent_versions:
        raise Rejection("RL-01", "versión de consentimiento no vinculada al instrumento")
    if current_consent is not None and rec["M01b"] not in current_consent:
        raise Rejection("RL-01", "consentimiento no vigente al admitir")
    if entry.catalog_version != cat.catalog_version:
        raise Rejection("RL-03", "catálogo distinto del vinculado a la versión")
    for col in ("K01", "K02"):
        if not isinstance(rec[col], str) or not str(rec[col]).startswith("SYN"):
            raise Rejection("RL-04 (a)", f"{col} no sintético")
    for variable, item in spec.items():
        _check_value(variable, rec[variable], cat, item)
    if "V18" in spec:  # require_supported_items guarantees the other three
        _check_employer(rec)
    if "V06a_P" in spec:
        _check_affiliation_provenance(rec)
    # Saltos (c), multi_province (f), pertenencia del cantón (e)
    for variable in ("V02", "V16", "V06b", "V06c"):
        if variable not in spec:
            continue
        applies = presentation_condition(variable, rec, cat)
        if applies and rec[variable] == SE:
            raise Rejection("RL-04 (c)", f"{variable} = SE con condición cumplida")
        if not applies and rec[variable] != SE:
            raise Rejection("RL-04 (c)", f"{variable} presente con condición no cumplida")
    if "V02" not in spec or "V17" not in spec:
        return
    if rec["V02"] == MULTI_PROVINCE and rec["V17"] not in ("itinerant", "no_fixed_site"):
        raise Rejection("RL-04 (f)", "multi_province sin lugar itinerante o sin lugar fijo")
    v16 = rec.get("V16") if "V16" in spec else None
    if isinstance(v16, str) and v16 not in STATE_CODES:
        if not cat.is_canton_of(v16, rec["V02"]):
            raise Rejection("RL-04 (e)", "cantón fuera de su provincia o inexistente")


def validate_snapshot_kind(records: Sequence[Record], kind: str) -> None:
    """RL-11: un registro SYN en una instantánea real se rechaza."""
    if kind == "real" and any(str(r.get("K01", "")).startswith("SYN") for r in records):
        raise Rejection("RL-11", "registro SYN en una instantánea real")


# --------------------------------------------------------------------------------------
# Derivaciones (clase R; no se almacenan como respuesta)
# --------------------------------------------------------------------------------------


def _binary(value: object, true_code: str, false_codes: tuple[str, ...]) -> str:
    if value == true_code:
        return V
    if value in false_codes:
        return F
    if value in (NA, SE):
        return NAP
    return IND


def l_or(a: str, b: str) -> str:
    if V in (a, b):
        return V
    if a == F and b == F:
        return F
    if NAP in (a, b):
        return NAP
    return IND


def l_and(a: str, b: str) -> str:
    for s in (F, NAP, IND):  # precedencia F > NAp > I > V
        if s in (a, b):
            return s
    return V


@dataclass(frozen=True)
class Derived:
    V01: str
    E1: str
    E2: str
    E3: str
    E4: str
    CD1: str
    CD2: str
    JV: bool
    CD3: str
    CD4: str
    P: str | None
    CD5: str
    D13: str
    IL1: bool
    G07: str | None
    G12: str | None


# O-A (MNE-09): codes that the derivations below read literally, by variable. A version can be
# analysed only if each of its items keeps exactly these codes (``require_derivable``); the
# complement used by ``_others`` comes from the version's own items, never from S0 v0.2.
DERIVATION_CODES: Mapping[str, frozenset[str]] = {
    "V04": frozenset({"invoiced_services", "dependent_contract"}),
    "V05": frozenset({"yes", "no"}),
    "V06a": frozenset({"yes", "no"}),
    "V06b": frozenset({"after_start", "from_start"}),
    "V06c": frozenset({"yes", "no"}),
    "V07": frozenset({"b1", "b2", "b3", "b4", "b5"}),
    "V08": frozenset({"h_lt20", "h20_39", "h40", "h41_48", "h_gt48", "variable"}),
    "V10": frozenset({"yes", "no"}),
    "V11": frozenset({"yes", "partial", "no"}),
    "V12": frozenset({"never", "occasional", "frequent", "always"}),
    "V13": frozenset({"ss_contribution"}),
}
# Variables whose whole code list must coincide, because the derivation classifies every code.
_EXACT_DERIVATION = frozenset({"V05", "V06a", "V06b", "V06c", "V07", "V08", "V10", "V11", "V12"})


def require_derivable(items: Mapping[str, Item]) -> None:
    """Refuse to derive E1-E4, CD-1 to CD-5, IL-1 and groups for a version whose codes differ.

    There is no fallback to S0 v0.2: a version with new or missing codes in a derivation input
    is not analysed until its derivations are reviewed (O-A, HER-04 closure). The S1 variant is
    admitted but never analysed or published until T-16 and its disclosure control are defined
    (decision 024-F.15): AC28-28 is met by publishing nothing.
    """
    if S1_VARIABLES & items.keys():
        raise UnsupportedInstrument("variante S1: solo admisión, sin análisis ni publicación")
    for variable, codes in DERIVATION_CODES.items():
        item = items.get(variable)
        if item is None:
            raise UnsupportedInstrument(f"falta {variable}, necesaria para las derivaciones")
        present = set(item.codes)
        if not codes <= present or (variable in _EXACT_DERIVATION and present != codes):
            raise UnsupportedInstrument(f"derivación no revisada para los códigos de {variable}")


def derive(rec: Record, cat: Catalog, items: Mapping[str, Item] | None = None) -> Derived:
    """Class R derivations of one record, with the item codes of its own version (O-A)."""
    spec = items if items is not None else ITEM_BY_VAR
    require_derivable(spec)
    e1 = _binary(rec["V05"], "no", ("yes",))
    e2 = _binary(rec["V06a"], "no", ("yes",))
    e3 = _binary(rec["V06b"], "after_start", ("from_start",))
    e4 = _binary(rec["V06c"], "yes", ("no",))
    a = _binary(rec["V04"], "invoiced_services", _others(spec, "V04", "invoiced_services"))
    b = _binary(rec["V10"], "yes", ("no",))
    c = _binary(rec["V11"], "yes", ("partial", "no"))
    cd1 = l_and(l_or(a, b), c)
    v08 = rec["V08"]
    if v08 in ("h40", "h41_48", "h_gt48"):
        j = V
    elif v08 in ("h_lt20", "h20_39"):
        j = F
    elif v08 in (NA, SE):
        j = NAP
    else:
        j = IND
    cd2 = l_and(cd1, j)
    jv = cd1 == V and v08 == "variable"
    dep = _binary(rec["V04"], "dependent_contract", _others(spec, "V04", "dependent_contract"))
    cd3 = l_and(dep, e1)
    # CD-4 con la regla de aplicabilidad de §7.3.2
    v06a = rec["V06a"]
    p: str | None = None
    if v06a == "no":
        cd4 = NAP
    elif v06a in NONSUBSTANTIVE_APPLICABLE:
        cd4 = IND
    else:
        cd4 = l_or(e3, e4)
        if cd4 == V:
            p = {
                (V, F): "P1",
                (F, V): "P2",
                (V, V): "P3",
                (V, IND): "P4",
                (IND, V): "P5",
            }[(e3, e4)]
    v13 = rec["V13"]
    if isinstance(v13, (tuple, list)):
        d13 = V if "ss_contribution" in v13 else F
    else:
        d13 = IND
    cd5 = l_and(d13, e2)
    il1 = rec["V05"] == "yes" and v06a == "no"
    v07 = rec["V07"]
    g07 = "low" if v07 in ("b1", "b2") else "not_low" if v07 in ("b3", "b4", "b5") else None
    v12 = rec["V12"]
    g12 = (
        "high"
        if v12 in ("frequent", "always")
        else "low"
        if v12 in ("never", "occasional")
        else None
    )
    return Derived(
        derive_region(cat, rec["V02"]),
        e1,
        e2,
        e3,
        e4,
        cd1,
        cd2,
        jv,
        cd3,
        cd4,
        p,
        cd5,
        d13,
        il1,
        g07,
        g12,
    )


def _others(items: Mapping[str, Item], variable: str, true_code: str) -> tuple[str, ...]:
    return tuple(c for c in items[variable].codes if c != true_code)


__all__ = [
    "AB",
    "F",
    "IND",
    "NAP",
    "OM",
    "V",
    "NS",
    "PNR",
    "DERIVATION_CODES",
    "Derived",
    "Rejection",
    "UnsupportedInstrument",
    "delay_frequency",
    "derive",
    "hours_band",
    "l_and",
    "l_or",
    "pay_band",
    "presentation_condition",
    "require_derivable",
    "require_supported_items",
    "tenure_band",
    "validate_record",
    "validate_snapshot_kind",
]
