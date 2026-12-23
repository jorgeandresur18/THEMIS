"""Synthetic test sources SYN-TAX and SYN-SOC (HER-08; ADR-0010, ADR-0028 accepted for R0/S0).

``SYN-TAX`` imitates a tax registry that mixes organisations and natural persons, one row per
establishment. ``SYN-SOC`` imitates a company registry that publishes representatives and
contact data. Both exist only to exercise the contracts: no real source, column or code is
reproduced, and their columns are invented and suffixed ``_SYN`` or ``_SINTETICO`` where they
could be mistaken for real ones.
"""

from __future__ import annotations

from themis.hermes.ued.canonical import (
    ACTIVITY_SCHEME,
    CanonicalRecord,
    Establishment,
    EstablishmentKind,
    OrganizationClass,
    Reason,
    RegistryStatus,
    Rejection,
)
from themis.hermes.ued.contract import Contract, Row
from themis.hermes.ued.file_provider import FileProvider
from themis.hermes.ued.normalize import canonical_identifier, clean
from themis.hermes.ued.provider import Descriptor, LicenseStatus, Mode

TAX_CONTRACT = Contract(
    source_code="SYN-TAX",
    version="SYN-TAX-CONTRACT-1",
    admitted=(
        "id_SYN",
        "establecimiento_SYN",
        "razon_social",
        "nombre_comercial",
        "nombres_anteriores",
        "clase_contribuyente",
        "naturaleza_SYN",
        "actividad_ciiu",
        "estado",
        "provincia_registral",
        "tipo_establecimiento",
        "estado_establecimiento",
        "provincia_establecimiento",
        "canton_establecimiento",
    ),
    required=("id_SYN", "razon_social", "clase_contribuyente", "estado"),
    discarded=(
        "domicilio_SINTETICO",
        "telefono_SINTETICO",
        "correo_SINTETICO",
        "representante_legal_SINTETICO",
    ),
)

SOC_CONTRACT = Contract(
    source_code="SYN-SOC",
    version="SYN-SOC-CONTRACT-1",
    admitted=(
        "id_SYN",
        "razon_social",
        "tipo_compania",
        "situacion_legal",
        "actividad_ciiu",
        "provincia",
    ),
    required=("id_SYN", "razon_social", "tipo_compania", "situacion_legal"),
    discarded=(
        "expediente_SYN",
        "representante_legal_SINTETICO",
        "cargo_representante_SINTETICO",
        "telefono_SINTETICO",
        "direccion_SINTETICA",
        "capital_suscrito_SINTETICO",
    ),
)

TAX_NATURAL_PERSON = "PNA"
TAX_CLASSES = {
    "SOC": OrganizationClass.COMPANY,
    "PUB": OrganizationClass.PUBLIC_ENTITY,
    "EPS": OrganizationClass.EPS_ORGANIZATION,
    "SFL": OrganizationClass.NONPROFIT,
    "OTR": OrganizationClass.OTHER_NON_NATURAL,
}
TAX_STATUS = {
    "ACT": RegistryStatus.ACTIVE,
    "SUS": RegistryStatus.SUSPENDED,
    "CAN": RegistryStatus.CLOSED,
}
TAX_ESTABLISHMENT_KINDS = {
    "MAT": EstablishmentKind.MAIN,
    "SUC": EstablishmentKind.BRANCH,
    "OTR": EstablishmentKind.OTHER,
}
TAX_ESTABLISHMENT_STATUS = {"ABI": RegistryStatus.ACTIVE, "CER": RegistryStatus.CLOSED}
SOC_STATUS = {
    "ACTIVA": RegistryStatus.ACTIVE,
    "DISOLUCION": RegistryStatus.SUSPENDED,
    "LIQUIDACION": RegistryStatus.SUSPENDED,
    "CANCELADA": RegistryStatus.CLOSED,
}
SOC_TYPES = frozenset({"SA", "LTDA", "SAS", "EXT"})


def _optional(row: Row, column: str) -> str | None:
    value = clean(row.get(column, ""))
    return value or None


def _code(row: Row, column: str) -> str:
    return clean(row.get(column, "")).upper()


def _activity(row: Row) -> tuple[str | None, str | None]:
    code = _optional(row, "actividad_ciiu")
    return (code.upper(), ACTIVITY_SCHEME) if code else (None, None)


def _excluded(row: Row) -> str | None:
    """Canonical identifier of a rejected natural-person or unknown-class row, or ``None``.

    Read only so that the pipeline excludes that identifier from every source of the release
    (O-3). It stays in memory and is never written, counted by value or logged.
    """
    parsed = canonical_identifier(row.get("id_SYN", ""))
    return parsed[0] if parsed is not None else None


def map_tax(row: Row) -> CanonicalRecord | Rejection:
    # The class is decided first. A natural person or an unknown class is rejected before any
    # other column is processed; only its identifier is read afterwards, to exclude it (O-3).
    klass = _code(row, "clase_contribuyente")
    if klass == TAX_NATURAL_PERSON:
        return Rejection(Reason.NATURAL_PERSON, excluded_id=_excluded(row))
    organization_class = TAX_CLASSES.get(klass)
    if organization_class is None:
        return Rejection(Reason.UNKNOWN_CLASS, excluded_id=_excluded(row))
    raw_id = row["id_SYN"]
    if not raw_id.strip():
        return Rejection(Reason.MISSING_IDENTIFIER)
    parsed = canonical_identifier(raw_id)
    if parsed is None:
        return Rejection(Reason.INVALID_IDENTIFIER)
    identifier, suffix = parsed
    column_code = _optional(row, "establecimiento_SYN")
    if suffix is not None and column_code is not None and suffix != column_code:
        return Rejection(Reason.INVALID_VALUE)
    status = TAX_STATUS.get(_code(row, "estado"))
    if status is None:
        return Rejection(Reason.INVALID_VALUE)
    establishments: tuple[Establishment, ...] = ()
    code = suffix or column_code
    if code is not None:
        kind = TAX_ESTABLISHMENT_KINDS.get(_code(row, "tipo_establecimiento"))
        establishment_status = TAX_ESTABLISHMENT_STATUS.get(_code(row, "estado_establecimiento"))
        if kind is None or establishment_status is None:
            return Rejection(Reason.INVALID_VALUE)
        establishments = (
            Establishment(
                code=code,
                kind=kind,
                status=establishment_status,
                province=_optional(row, "provincia_establecimiento"),
                canton=_optional(row, "canton_establecimiento"),
            ),
        )
    former = tuple(
        clean(name) for name in row.get("nombres_anteriores", "").split("|") if clean(name)
    )
    activity_code, activity_scheme = _activity(row)
    nature = _code(row, "naturaleza_SYN") or None
    return CanonicalRecord(
        id=identifier,
        organization_class=organization_class,
        legal_name=clean(row["razon_social"]),
        registry_status=status,
        trade_name=_optional(row, "nombre_comercial"),
        former_names=former,
        source_nature_code=nature,
        activity_code=activity_code,
        activity_scheme=activity_scheme,
        registry_province=_optional(row, "provincia_registral"),
        establishments=establishments,
    )


def map_soc(row: Row) -> CanonicalRecord | Rejection:
    raw_id = row["id_SYN"]
    if not raw_id.strip():
        return Rejection(Reason.MISSING_IDENTIFIER)
    parsed = canonical_identifier(raw_id)
    if parsed is None:
        return Rejection(Reason.INVALID_IDENTIFIER)
    if parsed[1] is not None:
        # The company registry has no establishments: a suffix is not silently dropped (O-7).
        return Rejection(Reason.INVALID_VALUE)
    company_type = _code(row, "tipo_compania")
    status = SOC_STATUS.get(_code(row, "situacion_legal"))
    if company_type not in SOC_TYPES or status is None:
        return Rejection(Reason.INVALID_VALUE)
    activity_code, activity_scheme = _activity(row)
    return CanonicalRecord(
        id=parsed[0],
        # The company registry only holds companies (no natural persons by construction).
        organization_class=OrganizationClass.COMPANY,
        legal_name=clean(row["razon_social"]),
        registry_status=status,
        source_nature_code=company_type,
        activity_code=activity_code,
        activity_scheme=activity_scheme,
        registry_province=_optional(row, "provincia"),
    )


def _descriptor(contract: Contract, institution: str, dataset: str) -> Descriptor:
    return Descriptor(
        source_code=contract.source_code,
        institution=institution,
        dataset=dataset,
        mode=Mode.FILE,
        license_status=LicenseStatus.SYNTHETIC,
        terms_reference="ADR-0010: catálogo sintético controlado, sin fuente real",
        contract=contract,
    )


def tax_provider() -> FileProvider:
    return FileProvider(
        _descriptor(TAX_CONTRACT, "INSTITUCIÓN TRIBUTARIA SINTÉTICA", "Catastro SINTÉTICO"),
        map_tax,
    )


def soc_provider() -> FileProvider:
    return FileProvider(
        _descriptor(SOC_CONTRACT, "REGISTRO SOCIETARIO SINTÉTICO", "Directorio SINTÉTICO"),
        map_soc,
    )


# --- HER-09: further synthetic sources, all delivered already minimised (D28-04) -------------
#
# They declare no discarded column, so any personal column fails the header, and a natural
# person or unknown class rejects the whole delivery. They stand for registries that publish
# only organisations; their columns are invented.


def _minimized(source_code: str, admitted: tuple[str, ...], required: tuple[str, ...]) -> Contract:
    return Contract(
        source_code=source_code,
        version=f"{source_code}-CONTRACT-1",
        admitted=admitted,
        required=required,
        discarded=(),
        minimized=True,
    )


def _registry_record(
    row: Row,
    *,
    name_column: str,
    organization_class: OrganizationClass,
    nature: str,
    status: RegistryStatus,
) -> CanonicalRecord | Rejection:
    raw_id = row["id_SYN"]
    if not raw_id.strip():
        return Rejection(Reason.MISSING_IDENTIFIER)
    parsed = canonical_identifier(raw_id)
    if parsed is None:
        return Rejection(Reason.INVALID_IDENTIFIER)
    if parsed[1] is not None:
        return Rejection(Reason.INVALID_VALUE)
    activity_code, activity_scheme = _activity(row)
    return CanonicalRecord(
        id=parsed[0],
        organization_class=organization_class,
        legal_name=clean(row[name_column]),
        registry_status=status,
        source_nature_code=nature,
        activity_code=activity_code,
        activity_scheme=activity_scheme,
        registry_province=_optional(row, "provincia"),
    )


EPS_CONTRACT = _minimized(
    "SYN-EPS",
    (
        "id_SYN",
        "razon_social",
        "tipo_organizacion_SYN",
        "estado_SYN",
        "actividad_ciiu",
        "provincia",
    ),
    ("id_SYN", "razon_social", "tipo_organizacion_SYN", "estado_SYN"),
)
EPS_TYPES = frozenset({"COAC", "COOP", "ASO", "CMU"})
EPS_STATUS = {
    "ACTIVA": RegistryStatus.ACTIVE,
    "INACTIVA": RegistryStatus.SUSPENDED,
    "LIQUIDADA": RegistryStatus.CLOSED,
}


def map_eps(row: Row) -> CanonicalRecord | Rejection:
    """Popular and solidarity economy registry: every row is an EPS organisation."""
    kind = _code(row, "tipo_organizacion_SYN")
    status = EPS_STATUS.get(_code(row, "estado_SYN"))
    if kind not in EPS_TYPES or status is None:
        return Rejection(Reason.INVALID_VALUE)
    return _registry_record(
        row,
        name_column="razon_social",
        organization_class=OrganizationClass.EPS_ORGANIZATION,
        nature=kind,
        status=status,
    )


NFL_CONTRACT = _minimized(
    "SYN-NFL",
    ("id_SYN", "nombre_organizacion", "figura_SYN", "estado_SYN", "actividad_ciiu", "provincia"),
    ("id_SYN", "nombre_organizacion", "figura_SYN", "estado_SYN"),
)
NFL_TYPES = frozenset({"FUN", "COR", "ASC"})
NFL_STATUS = {"VIGENTE": RegistryStatus.ACTIVE, "DISUELTA": RegistryStatus.CLOSED}


def map_nfl(row: Row) -> CanonicalRecord | Rejection:
    """Non-profit registry: foundations, corporations and civil associations."""
    kind = _code(row, "figura_SYN")
    status = NFL_STATUS.get(_code(row, "estado_SYN"))
    if kind not in NFL_TYPES or status is None:
        return Rejection(Reason.INVALID_VALUE)
    return _registry_record(
        row,
        name_column="nombre_organizacion",
        organization_class=OrganizationClass.NONPROFIT,
        nature=kind,
        status=status,
    )


PUB_CONTRACT = _minimized(
    "SYN-PUB",
    ("id_SYN", "nombre_entidad", "nivel_SYN", "estado_SYN", "actividad_ciiu", "provincia"),
    ("id_SYN", "nombre_entidad", "nivel_SYN", "estado_SYN"),
)
PUB_LEVELS = frozenset({"CEN", "GAD", "EPU", "UNI", "OTR"})
PUB_STATUS = {"VIGENTE": RegistryStatus.ACTIVE, "SUPRIMIDA": RegistryStatus.CLOSED}


def map_pub(row: Row) -> CanonicalRecord | Rejection:
    """Public sector catalogue: every row is a public entity, including public companies."""
    level = _code(row, "nivel_SYN")
    status = PUB_STATUS.get(_code(row, "estado_SYN"))
    if level not in PUB_LEVELS or status is None:
        return Rejection(Reason.INVALID_VALUE)
    return _registry_record(
        row,
        name_column="nombre_entidad",
        organization_class=OrganizationClass.PUBLIC_ENTITY,
        nature=level,
        status=status,
    )


HEALTH_CONTRACT = _minimized(
    "SYN-HEALTH",
    (
        "id_titular_SYN",
        "establecimiento_SYN",
        "razon_social_titular",
        "clase_titular_SYN",
        "estado_titular_SYN",
        "tipo_unidad",
        "estado_unidad",
        "provincia",
        "canton",
    ),
    (
        "id_titular_SYN",
        "establecimiento_SYN",
        "razon_social_titular",
        "clase_titular_SYN",
        "estado_titular_SYN",
        "tipo_unidad",
        "estado_unidad",
    ),
)
HEALTH_CLASSES = {
    "PRI": OrganizationClass.COMPANY,
    "PUB": OrganizationClass.PUBLIC_ENTITY,
    "SFL": OrganizationClass.NONPROFIT,
}
HEALTH_NATURAL_PERSON = "PNA"


def map_health(row: Row) -> CanonicalRecord | Rejection:
    """Health establishment registry: one row per unit, owner identifier often missing.

    The owner class is read first. A unit without the owner's identifier is never linked to any
    organisation, not even by name (AC28-10): it is only counted.
    """
    klass = _code(row, "clase_titular_SYN")
    if klass == HEALTH_NATURAL_PERSON:
        return Rejection(Reason.NATURAL_PERSON, excluded_id=_owner(row))
    organization_class = HEALTH_CLASSES.get(klass)
    if organization_class is None:
        return Rejection(Reason.UNKNOWN_CLASS, excluded_id=_owner(row))
    raw_id = row["id_titular_SYN"]
    if not raw_id.strip():
        return Rejection(Reason.UNLINKED_ESTABLISHMENT)
    parsed = canonical_identifier(raw_id)
    code = _optional(row, "establecimiento_SYN")
    if parsed is None:
        return Rejection(Reason.INVALID_IDENTIFIER)
    if code is None or (parsed[1] is not None and parsed[1] != code):
        return Rejection(Reason.INVALID_VALUE)
    owner_status = TAX_STATUS.get(_code(row, "estado_titular_SYN"))
    kind = TAX_ESTABLISHMENT_KINDS.get(_code(row, "tipo_unidad"))
    unit_status = TAX_ESTABLISHMENT_STATUS.get(_code(row, "estado_unidad"))
    if owner_status is None or kind is None or unit_status is None:
        return Rejection(Reason.INVALID_VALUE)
    return CanonicalRecord(
        id=parsed[0],
        organization_class=organization_class,
        legal_name=clean(row["razon_social_titular"]),
        registry_status=owner_status,
        source_nature_code=klass,
        establishments=(
            Establishment(
                code=code,
                kind=kind,
                status=unit_status,
                province=_optional(row, "provincia"),
                canton=_optional(row, "canton"),
            ),
        ),
    )


def _owner(row: Row) -> str | None:
    parsed = canonical_identifier(row.get("id_titular_SYN", ""))
    return parsed[0] if parsed is not None else None


# --- Provider transition (design §14): a second tax provider with its own vocabulary --------

TAX2_CONTRACT = _minimized(
    "SYN-TAX2",
    (
        "ruc_sintetico",
        "estab",
        "nombre_legal",
        "nombre_fantasia",
        "nombres_previos",
        "tipo_persona_SYN",
        "ciiu",
        "situacion",
        "prov",
        "estab_tipo",
        "estab_estado",
        "estab_prov",
        "estab_canton",
    ),
    ("ruc_sintetico", "nombre_legal", "tipo_persona_SYN", "situacion"),
)
TAX2_NATURAL_PERSON = "N"
TAX2_CLASSES = {
    "J": OrganizationClass.COMPANY,
    "P": OrganizationClass.PUBLIC_ENTITY,
    "E": OrganizationClass.EPS_ORGANIZATION,
    "F": OrganizationClass.NONPROFIT,
    "O": OrganizationClass.OTHER_NON_NATURAL,
}
TAX2_STATUS = {
    "A": RegistryStatus.ACTIVE,
    "S": RegistryStatus.SUSPENDED,
    "C": RegistryStatus.CLOSED,
}
TAX2_KINDS = {
    "M": EstablishmentKind.MAIN,
    "S": EstablishmentKind.BRANCH,
    "O": EstablishmentKind.OTHER,
}
TAX2_SITE_STATUS = {"A": RegistryStatus.ACTIVE, "C": RegistryStatus.CLOSED}


def map_tax2(row: Row) -> CanonicalRecord | Rejection:
    """Same canonical meaning as SYN-TAX through a different contract and vocabulary.

    Only HERMES (this contract and mapper) changes when a provider is replaced: the canonical
    model, the V18/V20 groups and MNEMOSYNE do not (AC28-37).
    """
    klass = _code(row, "tipo_persona_SYN")
    if klass == TAX2_NATURAL_PERSON:
        return Rejection(Reason.NATURAL_PERSON, excluded_id=_tax2_id(row))
    organization_class = TAX2_CLASSES.get(klass)
    if organization_class is None:
        return Rejection(Reason.UNKNOWN_CLASS, excluded_id=_tax2_id(row))
    raw_id = row["ruc_sintetico"]
    if not raw_id.strip():
        return Rejection(Reason.MISSING_IDENTIFIER)
    parsed = canonical_identifier(raw_id)
    if parsed is None:
        return Rejection(Reason.INVALID_IDENTIFIER)
    identifier, suffix = parsed
    column_code = _optional(row, "estab")
    if suffix is not None and column_code is not None and suffix != column_code:
        return Rejection(Reason.INVALID_VALUE)
    status = TAX2_STATUS.get(_code(row, "situacion"))
    if status is None:
        return Rejection(Reason.INVALID_VALUE)
    establishments: tuple[Establishment, ...] = ()
    code = suffix or column_code
    if code is not None:
        kind = TAX2_KINDS.get(_code(row, "estab_tipo"))
        site_status = TAX2_SITE_STATUS.get(_code(row, "estab_estado"))
        if kind is None or site_status is None:
            return Rejection(Reason.INVALID_VALUE)
        establishments = (
            Establishment(
                code=code,
                kind=kind,
                status=site_status,
                province=_optional(row, "estab_prov"),
                canton=_optional(row, "estab_canton"),
            ),
        )
    former = tuple(clean(name) for name in row.get("nombres_previos", "").split("|") if clean(name))
    code_ciiu = _optional(row, "ciiu")
    return CanonicalRecord(
        id=identifier,
        organization_class=organization_class,
        legal_name=clean(row["nombre_legal"]),
        registry_status=status,
        trade_name=_optional(row, "nombre_fantasia"),
        former_names=former,
        source_nature_code=f"T2_{klass}",
        activity_code=code_ciiu.upper() if code_ciiu else None,
        activity_scheme=ACTIVITY_SCHEME if code_ciiu else None,
        registry_province=_optional(row, "prov"),
        establishments=establishments,
    )


def _tax2_id(row: Row) -> str | None:
    parsed = canonical_identifier(row.get("ruc_sintetico", ""))
    return parsed[0] if parsed is not None else None


def eps_provider() -> FileProvider:
    return FileProvider(
        _descriptor(EPS_CONTRACT, "SUPERINTENDENCIA EPS SINTÉTICA", "Catastro EPS SINTÉTICO"),
        map_eps,
    )


def nfl_provider() -> FileProvider:
    return FileProvider(
        _descriptor(NFL_CONTRACT, "REGISTRO SINTÉTICO SIN FINES DE LUCRO", "Registro SINTÉTICO"),
        map_nfl,
    )


def pub_provider() -> FileProvider:
    return FileProvider(
        _descriptor(PUB_CONTRACT, "CATÁLOGO PÚBLICO SINTÉTICO", "Entidades SINTÉTICAS"),
        map_pub,
    )


def health_provider() -> FileProvider:
    return FileProvider(
        _descriptor(HEALTH_CONTRACT, "REGISTRO SANITARIO SINTÉTICO", "Unidades SINTÉTICAS"),
        map_health,
    )


# SYN-SOC2: the company registry delivered already minimised by its provider: the same admitted
# columns as SYN-SOC, no personal column and, by the provider's pre-minimisation, no natural
# person published as a company. It is what makes an all-minimised transition possible (L-H9-1).
SOC2_CONTRACT = _minimized("SYN-SOC2", SOC_CONTRACT.admitted, SOC_CONTRACT.required)

# Contracts whose class vocabulary states natural persons row by row, so that their rows can
# exclude an identifier from every source of a release (O-3). Bound to the meaning of the
# contract (code, version, columns, minimisation), not to its size limits: a contract with
# another version or other columns stops being a classifier (L-H9-1).
NATURAL_PERSON_CLASSIFIERS: frozenset[tuple[object, ...]] = frozenset({TAX_CONTRACT.meaning()})


def soc2_provider() -> FileProvider:
    return FileProvider(
        _descriptor(SOC2_CONTRACT, "REGISTRO SOCIETARIO SINTÉTICO 2", "Directorio SINTÉTICO 2"),
        map_soc,
    )


def tax2_provider() -> FileProvider:
    return FileProvider(
        _descriptor(TAX2_CONTRACT, "PROVEEDOR TRIBUTARIO SINTÉTICO 2", "Catastro SINTÉTICO 2"),
        map_tax2,
    )


PROVIDERS = {
    "SYN-TAX": tax_provider,
    "SYN-SOC": soc_provider,
    "SYN-EPS": eps_provider,
    "SYN-NFL": nfl_provider,
    "SYN-PUB": pub_provider,
    "SYN-HEALTH": health_provider,
    "SYN-TAX2": tax2_provider,
    "SYN-SOC2": soc2_provider,
}
MAPPERS = {
    "SYN-TAX": map_tax,
    "SYN-SOC": map_soc,
    "SYN-EPS": map_eps,
    "SYN-NFL": map_nfl,
    "SYN-PUB": map_pub,
    "SYN-HEALTH": map_health,
    "SYN-TAX2": map_tax2,
    "SYN-SOC2": map_soc,
}
