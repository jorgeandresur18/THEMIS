"""Especificación ejecutable del instrumento S0 v0.2 (solo sintética, R0/S0; no congelado).

Fuentes: MNEMOSYNE-QUESTIONNAIRE-S0-v0.1.md (§§3, 6), MNEMOSYNE-DATA-DICTIONARY-v0.1.md
(§§2.1, 3, 4.2) y el complemento MNEMOSYNE-S0-v0.2-HARMONIZATION-ADDENDUM.md (HARM-01 y
HARM-02, autorizados en 024-B.6.1). No contiene etiquetas visibles: solo códigos estables.
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from types import MappingProxyType

# --- Estados reservados (diccionario §1 y §4) ---
NS = "NS"
PNR = "PNR"
OM = "OM"
AB = "AB"
NA = "NA"
SE = "SE"
STATE_CODES: frozenset[str] = frozenset({NS, PNR, OM, AB, NA, SE})
NONSUBSTANTIVE_APPLICABLE: frozenset[str] = frozenset({NS, PNR, OM, AB})

# --- Versiones sintéticas (M01a, M01b) ---
INSTRUMENT_VERSION = "SYN-INSTR-S0-v0.2"
DICTIONARY_VERSION = "SYN-DICT-v0.2"  # diccionario v0.1 + complemento HARM-01/HARM-02
FROZEN_FOR_R1 = False  # el instrumento no está congelado (protocolo §20, paso 6)
CONSENT_VERSION = "SYN-CONSENT-S0-v0.1"
CATALOG_VERSION = "SYN-CAT-v1"
SBU_REFERENCE_R0 = {"year": 2026, "usd": "482"}  # referencia de diseño (diccionario §11.3)

MULTI_PROVINCE = "multi_province"
SPECIAL_OR_UNDETERMINED = "special_or_undetermined"


@dataclass(frozen=True)
class Item:
    item_id: str
    variable: str
    codes: tuple[str, ...]
    states: frozenset[str]  # estados admitidos (matriz variable × estado, §4.2)
    territorial: bool = False
    multi: bool = False  # V13 (selección múltiple)


def _item(
    item_id: str,
    variable: str,
    codes: tuple[str, ...],
    states: str,
    *,
    territorial: bool = False,
    multi: bool = False,
) -> Item:
    return Item(item_id, variable, codes, frozenset(states.split()), territorial, multi)


# Orden del instrumento (§6). Los códigos territoriales se validan contra el catálogo.
ITEMS: tuple[Item, ...] = (
    _item("Q1", "V17", ("fixed_site", "remote", "itinerant", "no_fixed_site"), "PNR OM AB"),
    _item(
        "Q2",
        "V02",
        (MULTI_PROVINCE, SPECIAL_OR_UNDETERMINED),
        "NS PNR OM AB SE",
        territorial=True,
    ),
    _item("Q3", "V16", (), "NS PNR OM AB SE", territorial=True),
    _item("Q4", "V03", tuple(f"act_g{n:02d}" for n in range(1, 13)), "NS PNR OM AB"),
    _item(
        "Q5",
        "V04",
        ("paid_internship", "dependent_contract", "invoiced_services", "verbal_agreement", "other"),
        "NS PNR OM AB",
    ),
    _item("Q6", "V10", ("yes", "no"), "NS PNR OM AB"),
    _item("Q7", "V11", ("yes", "partial", "no"), "NS PNR OM AB"),
    _item("Q8", "V07", ("b1", "b2", "b3", "b4", "b5"), "NS PNR OM AB"),
    _item("Q9", "V08", ("h_lt20", "h20_39", "h40", "h41_48", "h_gt48", "variable"), "NS PNR OM AB"),
    _item("Q10", "V05", ("yes", "no"), "NS PNR OM AB"),
    _item("Q11a", "V06a", ("yes", "no"), "NS PNR OM AB"),
    _item("Q11b", "V06b", ("from_start", "after_start"), "NS PNR OM AB SE"),
    _item("Q11c", "V06c", ("yes", "no"), "NS PNR OM AB SE"),
    _item("Q12", "V09", ("p1", "p2", "p3", "p4", "p5"), "NS PNR OM AB"),
    _item("Q13", "V12", ("never", "occasional", "frequent", "always"), "NS PNR OM AB NA"),
    _item(
        "Q14",
        "V13",
        ("ss_contribution", "other_explained", "other_unexplained", "none"),
        "NS PNR OM AB",
        multi=True,
    ),
    _item("Q15.01", "V14_01", ("included", "not_included"), "NS PNR OM AB NA"),  # HARM-02
)

ITEM_BY_ID: Mapping[str, Item] = MappingProxyType({i.item_id: i for i in ITEMS})
ITEM_BY_VAR: Mapping[str, Item] = MappingProxyType({i.variable: i for i in ITEMS})
ITEM_ORDER: tuple[str, ...] = tuple(i.item_id for i in ITEMS)
VARIABLES: tuple[str, ...] = tuple(i.variable for i in ITEMS)

V13_NONEXCLUSIVE: tuple[str, ...] = ("ss_contribution", "other_explained", "other_unexplained")
V13_EXCLUSIVE = "none"

# Columnas admitidas de una fila (diccionario §2.1-2.2). K03 vive en el manifiesto.
TECHNICAL_COLUMNS: tuple[str, ...] = ("K01", "K02", "M01a", "M01b")
RECORD_COLUMNS: tuple[str, ...] = TECHNICAL_COLUMNS + VARIABLES

# Tabla V03-G (diccionario §11.2): agrupación propia de THEMIS sobre las secciones CIIU 4.1 V2.
V03_SECTIONS: Mapping[str, tuple[str, ...]] = MappingProxyType(
    {
        "act_g01": ("A",),
        "act_g02": ("B", "C", "D", "E"),
        "act_g03": ("F",),
        "act_g04": ("G",),
        "act_g05": ("H", "J"),
        "act_g06": ("I",),
        "act_g07": ("K", "L", "M", "N"),
        "act_g08": ("O",),
        "act_g09": ("P",),
        "act_g10": ("Q",),
        "act_g11": ("T",),
        "act_g12": ("R", "S", "U"),
    }
)

# --- Variante S1 sintética (HER-10b, 024-F.15; protocolo §10.5, diseño HER-07 §6) ---
# S0 más el ítem de la organización empleadora (Q16), que solo envía cuatro códigos: V18 y V20
# con sus procedencias individuales P18 y PAR (OV-06-14). Nunca un nombre ni un identificador.
# Las categorías de V18 son provisionales (OV-06-12, revisión jurídica pendiente) y V20 usa los
# grupos de V03 (tabla V03-G), no las secciones CIIU. S1 no congela el instrumento de R1.
S1_INSTRUMENT_VERSION = "SYN-INSTR-S1-v0.1"
S1_DICTIONARY_VERSION = "SYN-DICT-S1-v0.1"
DERIVED, DECLARED, UNKNOWN = "derived", "declared", "unknown"
V18_DERIVABLE: tuple[str, ...] = (
    "SYN-V18-PRIV",
    "SYN-V18-PUB",
    "SYN-V18-EPS",
    "SYN-V18-NFL",
    "SYN-V18-OTR",
)
V18_PNAT = "SYN-V18-PNAT"
V18_CODES: tuple[str, ...] = (*V18_DERIVABLE, "SYN-V18-INT", V18_PNAT)
S1_ITEMS: tuple[Item, ...] = (
    *ITEMS,
    _item("Q16.V18", "V18", V18_CODES, "NS PNR OM AB"),
    _item("Q16.P18", "P18", (DERIVED, DECLARED, UNKNOWN), ""),
    _item("Q16.V20", "V20", ITEM_BY_VAR["V03"].codes, "NS PNR OM AB"),
    # The registered activity is never declared nor copied from V03 (protocol §10.5).
    _item("Q16.PAR", "PAR", (DERIVED, UNKNOWN), ""),
)
S1_VARIABLES: frozenset[str] = frozenset({"V18", "P18", "V20", "PAR"})
# SYN-FP-2 of S1 v0.1, anchored in docs/HERMES-RESEARCH-ANCHORS.json (PA-16: a change needs a
# new version).
S1_PINNED_FINGERPRINT = "3897c9138c7af60ad6a1ba4deb6f0677b30d3a7ed0b97923cd215806bdc05a2b"

# --- 029 (ADR-0031, Proposed): S1 v0.2 = S1 v0.1 with the official DPA 2026 catalogue ---
# Same items and dictionary as S1 v0.1; only the catalogue changes (Q2/V02 province and Q3/V16
# canton of the workplace, as defined by the instrument). INEC's reuse conditions are not
# confirmed, so the catalogue is an external file in the custody folder (never in the
# repository), built by scripts/research/build_dpa_catalog.py and pinned here by its SHA-256.
DPA_CATALOG_VERSION = "SYN-CAT-DPA2026"
DPA_CATALOG_FILE = f"{DPA_CATALOG_VERSION}.json"
DPA_CATALOG_SHA256 = "64f4b6af317e7c13c62b4970a19ee739e58748e3a7b69da0e6b433192d358a9c"
DPA_SOURCE_SHA256 = "0d0ae33a0a0023ed44abcaa6b38a1c173fbda423e368a8f12bedda59d65d8f3a"
S1_V02_INSTRUMENT_VERSION = "SYN-INSTR-S1-v0.2"
S1_V02_PINNED_FINGERPRINT = "c3fc5cfc7fcc3496a68bbe7c11637efee1749acca8385a34eb092b25dd5abf73"

# --- 030 (ADR-0032, Proposed): S1 v0.3, the instrument of THEMIS RC1 ---
# S1 v0.2 plus, without changing any earlier item, code or meaning:
# - V21 (Q4b): main occupation, stored only as the CIUO 08 sub-major group (two digits, 43
#   groups) of the official title the person chose; the title is never sent. Kept apart from the
#   activity of the workplace (V03), as the protocol distinguishes them.
# - V06a_P (Q11a.P): provenance of V06a (V-prefixed, as the scientific database requires). When
#   V05 is «yes» (affiliated by that job now or at its
#   end), V06a («ever affiliated by that job») is entailed: it is not asked, stored as «yes» and
#   marked ``derived``; otherwise it is asked and ``declared``. Nothing else is derived.
# - V14_02, V14_03 and V14_04 (Q15.02-Q15.04): thirteenth and fourteenth salaries and profit
#   sharing received in the last 12 months, each with «not due yet» and NA kept apart from «no».
#   They are asked to everybody: no skip from affiliation and no assumption between benefits.
# S1 stays admission only: no analysis, publication or derivation reads these variables.
S1_V03_INSTRUMENT_VERSION = "SYN-INSTR-S1-v0.3"
S1_V03_DICTIONARY_VERSION = "SYN-DICT-S1-v0.3"
CIUO_CATALOG_VERSION = "SYN-CAT-CIUO08"
CIUO_SOURCE_SHA256 = "fbfa1deeb067c336a8747881d8f112289f307d1bd02495bce833f8e6e5b28b00"
# CIUO 08 sub-major groups (level 2 of the official INEC workbook).
CIUO_GROUPS: tuple[str, ...] = (
    *("01", "02", "03"),
    *("11", "12", "13", "14"),
    *("21", "22", "23", "24", "25", "26"),
    *("31", "32", "33", "34", "35"),
    *("41", "42", "43", "44"),
    *("51", "52", "53", "54"),
    *("61", "62", "63"),
    *("71", "72", "73", "74", "75"),
    *("81", "82", "83"),
    *("91", "92", "93", "94", "95", "96"),
)
V21_CODES: tuple[str, ...] = tuple(f"ciuo_{g}" for g in CIUO_GROUPS)
BENEFIT_CODES: tuple[str, ...] = ("received", "not_received", "not_due_yet")
S1_V03_VARIABLES: frozenset[str] = frozenset({"V21", "V06a_P", "V14_02", "V14_03", "V14_04"})


def _s1_v03_items() -> tuple[Item, ...]:
    occupation = _item("Q4b", "V21", V21_CODES, "NS PNR OM AB")
    provenance = _item("Q11a.P", "V06a_P", (DERIVED, DECLARED), "")
    benefits = tuple(
        _item(f"Q15.0{n}", f"V14_0{n}", BENEFIT_CODES, "NS PNR OM AB NA") for n in (2, 3, 4)
    )
    items: list[Item] = []
    for item in S1_ITEMS:
        items.append(item)
        if item.variable == "V03":
            items.append(occupation)
        elif item.variable == "V06a":
            items.append(provenance)
        elif item.variable == "V14_01":
            items.extend(benefits)
    return tuple(items)


S1_V03_ITEMS: tuple[Item, ...] = _s1_v03_items()
# SYN-FP-2, anchored in docs/HERMES-RESEARCH-ANCHORS.json (PA-16).
S1_V03_PINNED_FINGERPRINT = "1e9f0c8c7f8b26c4329f67f19513f036c53e4fb55a8221c579c1aefc8fc93c29"

# --- 035 (ADR-0032 D32-14, Proposed): S1 v0.4 = S1 v0.3 with one more V04 code ---
# ``uninvoiced_services``: services provided without an agreed invoice, or without that being
# defined. It is offered right after ``invoiced_services``, whose meaning (services agreed with an
# invoice) does not change, and before ``verbal_agreement``, which keeps «only a verbal agreement,
# none of the above», so a verbal agreement to provide services is not filed as verbal only because
# it is not written. The declared category is not a legal finding on the employment relationship.
# S1 v0.3 and earlier are not altered. S1 stays admission only (``require_derivable`` refuses it).
S1_V04_INSTRUMENT_VERSION = "SYN-INSTR-S1-v0.4"
S1_V04_DICTIONARY_VERSION = "SYN-DICT-S1-v0.4"
V04_UNINVOICED = "uninvoiced_services"
S1_V04_V04_CODES: tuple[str, ...] = (
    "paid_internship",
    "dependent_contract",
    "invoiced_services",
    V04_UNINVOICED,
    "verbal_agreement",
    "other",
)
S1_V04_ITEMS: tuple[Item, ...] = tuple(
    _item("Q5", "V04", S1_V04_V04_CODES, "NS PNR OM AB") if i.variable == "V04" else i
    for i in S1_V03_ITEMS
)
# SYN-FP-2, anchored in docs/HERMES-RESEARCH-ANCHORS.json (PA-16).
S1_V04_PINNED_FINGERPRINT = "3a7c93b4889336f4294b4567bc1c845bde08a73182a20f60407e52f055138647"

# Versions whose selected route carries the organisation reference (ADR-0031) and whose
# territory is the DPA 2026 catalogue.
REFERENCE_INSTRUMENTS: tuple[str, ...] = (
    S1_V02_INSTRUMENT_VERSION,
    S1_V03_INSTRUMENT_VERSION,
    S1_V04_INSTRUMENT_VERSION,
)
S1_INSTRUMENTS: tuple[str, ...] = (
    S1_INSTRUMENT_VERSION,
    S1_V02_INSTRUMENT_VERSION,
    S1_V03_INSTRUMENT_VERSION,
    S1_V04_INSTRUMENT_VERSION,
)

# Conjuntos de HE-4 (protocolo §6.2).
HE4_LEGAL: tuple[str, ...] = ("V04", "V06a", "V06b", "V06c", "V14_01")
HE4_FACTUAL: tuple[str, ...] = ("V07", "V08")


# --------------------------------------------------------------------------------------
# Huellas del contenido ejecutable (O-01). Cada algoritmo es estable y está versionado:
#   SYN-FP-1 (S0 v0.1): SHA-256 del JSON canónico (claves ordenadas, separadores "," y ":",
#                       UTF-8) de {"version", "catalog", "items"}.
#   SYN-FP-2 (S0 v0.2): SYN-FP-1 + la clave "dictionary" (versión del diccionario).
# "items" es la lista, en orden del instrumento, de
#   [item_id, variable, codes (en orden), estados ordenados, territorial, multi].
# Las huellas históricas se conservan y se reproducen con su algoritmo original.
# --------------------------------------------------------------------------------------

FP_V1 = "SYN-FP-1"
FP_V2 = "SYN-FP-2"
CURRENT_FP_ALGORITHM = FP_V2


def canonical_instrument_payload(
    items: Sequence[Item],
    *,
    version: str,
    catalog: str,
    dictionary: str | None,
    algorithm: str,
) -> bytes:
    payload: dict[str, object] = {
        "version": version,
        "catalog": catalog,
        "items": [
            [i.item_id, i.variable, list(i.codes), sorted(i.states), i.territorial, i.multi]
            for i in items
        ],
    }
    if algorithm == FP_V2:
        if dictionary is None:
            raise ValueError("SYN-FP-2 requiere la versión del diccionario")
        payload["dictionary"] = dictionary
    elif algorithm != FP_V1:
        raise ValueError(f"algoritmo de huella desconocido: {algorithm}")
    return json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")


def fingerprint_of(
    items: Sequence[Item],
    *,
    version: str,
    catalog: str,
    dictionary: str | None,
    algorithm: str,
) -> str:
    payload = canonical_instrument_payload(
        items, version=version, catalog=catalog, dictionary=dictionary, algorithm=algorithm
    )
    return hashlib.sha256(payload).hexdigest()


def spec_fingerprint() -> str:
    """Huella SYN-FP-2 del instrumento vigente (PA-16: versión inmutable)."""
    return fingerprint_of(
        ITEMS,
        version=INSTRUMENT_VERSION,
        catalog=CATALOG_VERSION,
        dictionary=DICTIONARY_VERSION,
        algorithm=CURRENT_FP_ALGORITHM,
    )


# S0 v0.1 difería de v0.2 solo en los códigos de V14_01 (HARM-02).
S0_V01_CODE_OVERRIDES: Mapping[str, tuple[str, ...]] = MappingProxyType(
    {"V14_01": ("receives", "not_receives")}
)


def s0_v01_items() -> tuple[Item, ...]:
    """Reconstrucción documental de los ítems de S0 v0.1 (para reproducir su huella)."""
    return tuple(
        Item(
            i.item_id,
            i.variable,
            S0_V01_CODE_OVERRIDES.get(i.variable, i.codes),
            i.states,
            i.territorial,
            i.multi,
        )
        for i in ITEMS
    )


@dataclass(frozen=True)
class ParsedInstrument:
    version: str
    catalog: str
    dictionary: str | None
    items: tuple[Item, ...]


def instrument_from_payload(payload: bytes, *, algorithm: str) -> ParsedInstrument:
    """Rebuild an instrument from its canonical payload; refuse any non-canonical form.

    The payload must re-encode byte for byte with ``canonical_instrument_payload``, so the
    validated items are exactly the ones whose fingerprint was approved and anchored.
    """
    try:
        data = json.loads(payload.decode("utf-8"))
    except (UnicodeError, ValueError, RecursionError):
        raise ValueError("carga de instrumento ilegible") from None
    expected_keys = {"version", "catalog", "items"} | (
        {"dictionary"} if algorithm == FP_V2 else set()
    )
    if not isinstance(data, dict) or data.keys() != expected_keys:
        raise ValueError("campos de instrumento no admitidos")
    version, catalog, dictionary = data["version"], data["catalog"], data.get("dictionary")
    raw_items = data["items"]
    if (
        not isinstance(version, str)
        or not isinstance(catalog, str)
        or not (dictionary is None or isinstance(dictionary, str))
        or not isinstance(raw_items, list)
        or not raw_items
    ):
        raise ValueError("metadatos de instrumento no admitidos")
    items = []
    for raw in raw_items:
        if not isinstance(raw, list) or len(raw) != 6:
            raise ValueError("ítem de instrumento no admitido")
        item_id, variable, codes, states, territorial, multi = raw
        if (
            not isinstance(item_id, str)
            or not isinstance(variable, str)
            or not isinstance(codes, list)
            or not all(isinstance(c, str) for c in codes)
            or not isinstance(states, list)
            or not all(isinstance(s, str) and s in STATE_CODES for s in states)
            or type(territorial) is not bool
            or type(multi) is not bool
        ):
            raise ValueError("ítem de instrumento no admitido")
        items.append(Item(item_id, variable, tuple(codes), frozenset(states), territorial, multi))
    parsed = ParsedInstrument(version, catalog, dictionary, tuple(items))
    if len({i.variable for i in parsed.items}) != len(parsed.items) or payload != (
        canonical_instrument_payload(
            parsed.items,
            version=version,
            catalog=catalog,
            dictionary=dictionary,
            algorithm=algorithm,
        )
    ):
        raise ValueError("carga de instrumento no canónica")
    return parsed


@dataclass(frozen=True)
class VersionEntry:
    instrument_version: str
    consent_versions: frozenset[str]
    catalog_version: str
    fingerprint: str
    fingerprint_algorithm: str
    retired: bool = False


# Registro sintético de versiones (RL-03). La huella fija el contenido de cada versión.
PINNED_FINGERPRINT = "c8c487dda7aca20478d190583dae2b0e1d1902ce46366870ebd90ff487eda6f8"
# S0 v0.1 (024-B.6), algoritmo SYN-FP-1; retirada y sustituida por v0.2 (HARM-02).
V01_FINGERPRINT = "242b40ed0be312bfe16f8866a15a17634669d41eed5991be8880b13fc2f8377c"

# Códigos retirados: nunca se reutilizan (diccionario §1; HARM-02). Su presencia en una
# fila se rechaza con RL-04 (a) «código retirado» (rules.validate_record).
RETIRED_CODES: Mapping[str, tuple[str, ...]] = S0_V01_CODE_OVERRIDES


class VersionIntegrityError(RuntimeError):
    pass


def check_version_integrity(registry: Mapping[str, VersionEntry]) -> None:
    """PA-16: el contenido vigente coincide con la huella registrada de su versión y
    ningún código retirado vuelve a usarse. Cualquier cambio exige una versión nueva."""
    entry = registry.get(INSTRUMENT_VERSION)
    if entry is None or entry.fingerprint_algorithm != CURRENT_FP_ALGORITHM:
        raise VersionIntegrityError("versión vigente no registrada con el algoritmo actual")
    if entry.fingerprint != spec_fingerprint():
        raise VersionIntegrityError("el instrumento cambió sin una versión nueva")
    current = {c for i in ITEMS for c in i.codes}
    for variable, codes in RETIRED_CODES.items():
        if set(codes) & current:
            raise VersionIntegrityError(f"código retirado reutilizado en {variable}")


def default_registry() -> dict[str, VersionEntry]:
    return {
        INSTRUMENT_VERSION: VersionEntry(
            INSTRUMENT_VERSION,
            frozenset({CONSENT_VERSION}),
            CATALOG_VERSION,
            PINNED_FINGERPRINT,
            FP_V2,
        ),
        "SYN-INSTR-S0-v0.1": VersionEntry(
            "SYN-INSTR-S0-v0.1",
            frozenset({CONSENT_VERSION}),
            CATALOG_VERSION,
            V01_FINGERPRINT,
            FP_V1,
            retired=True,
        ),
        "SYN-INSTR-S0-v0.0": VersionEntry(
            "SYN-INSTR-S0-v0.0",
            frozenset({"SYN-CONSENT-S0-v0.0"}),
            CATALOG_VERSION,
            "0" * 64,
            FP_V1,
            retired=True,
        ),
    }
