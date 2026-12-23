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


PROVIDERS = {"SYN-TAX": tax_provider, "SYN-SOC": soc_provider}
