"""Minimal contract of the SRI RUC catastro for HER-11 (ADR-0029 *Proposed*; ADR-0028 D28-04).

The column names come from the official data dictionary ``DD-08-2022-V01`` (``SRI_RUC_DD.xlsx``)
and its metadata ``PM-08-2022-V01``; no real value is reproduced here. Two parts:

* ``RAW_COLUMNS``: the 21 columns of the published provincial file, split into the six the trial
  keeps and the fifteen that the minimiser (``scripts/h11/sri_ruc_minimize.py``) drops before any
  other processing.
* ``DELIVERY_CONTRACT``: the minimised delivery THEMIS may read: those six columns, no natural
  person (``minimized``: any other column fails the header, a natural-person or unknown-type row
  rejects the whole delivery).

The dictionary does not list the values of ``TIPO_CONTRIBUYENTE`` or ``ESTADO_CONTRIBUYENTE``,
nor the format of ``CODIGO_CIIU``. No value is inferred from them or from the digits of the RUC:
until they are documented, :data:`OFFICIAL_VOCABULARY` is ``None`` and :func:`mapper` refuses it
(fail closed). The tests use :data:`SYN_VOCABULARY`, whose values are invented.

Nothing here is registered in ``PROVIDERS``: the ordinary synthetic environment is unchanged.
The real descriptor exists only in :mod:`themis.hermes.ued.h11`, usable after activation.
"""

from __future__ import annotations

import re
from collections.abc import Mapping
from dataclasses import dataclass

from themis.hermes.ued.canonical import (
    ACTIVITY_SCHEME,
    H11_ID,
    CanonicalRecord,
    OrganizationClass,
    Reason,
    RegistryStatus,
    Rejection,
)
from themis.hermes.ued.contract import Contract, Row
from themis.hermes.ued.file_provider import FileProvider, Mapper
from themis.hermes.ued.normalize import canonical_identifier, clean
from themis.hermes.ued.provider import Descriptor, LicenseStatus, Mode

DICTIONARY = "SRI DD-08-2022-V01; PM-08-2022-V01 (CC-BY-4.0)"

# The 21 columns in the order of the dictionary.
RAW_COLUMNS: tuple[str, ...] = (
    "NUMERO_RUC",
    "RAZON_SOCIAL",
    "PROVINCIA_JURISDICCION",
    "ESTADO_CONTRIBUYENTE",
    "CLASE_CONTRIBUYENTE",
    "FECHA_INICIO_ACTIVIDADES",
    "FECHA_ACTUALIZACION",
    "FECHA_SUSPENSION_DEFINITIVA",
    "FECHA_REINICIO_ACTIVIDADES",
    "OBLIGADO",
    "TIPO_CONTRIBUYENTE",
    "NUMERO_ESTABLECIMIENTO",
    "NOMBRE_FANTASIA_COMERCIAL",
    "ESTADO_ESTABLECIMIENTO",
    "DESCRIPCION_PROVINCIA_EST",
    "DESCRIPCION_CANTON_EST",
    "DESCRIPCION_PARROQUIA_EST",
    "CODIGO_CIIU",
    "ACTIVIDAD_ECONOMICA",
    "AGENTE_RETENCION",
    "ESPECIAL",
)
# Only what the search and the V18/V20 derivation need. 025-G: the trade name, which is per
# establishment, is kept for the search; in H11 mode the RUC consolidation keeps it only when the
# establishments agree (ADR-0029 D29-11). It is admitted but not required.
KEPT_COLUMNS: tuple[str, ...] = (
    "NUMERO_RUC",
    "RAZON_SOCIAL",
    "TIPO_CONTRIBUYENTE",
    "ESTADO_CONTRIBUYENTE",
    "CODIGO_CIIU",
    "NOMBRE_FANTASIA_COMERCIAL",
)
DISCARDED_COLUMNS: tuple[str, ...] = tuple(c for c in RAW_COLUMNS if c not in KEPT_COLUMNS)

DELIVERY_CONTRACT = Contract(
    source_code="SRI-RUC",
    version="SRI-RUC-CONTRACT-2",
    admitted=KEPT_COLUMNS,
    required=KEPT_COLUMNS[:4],
    discarded=(),
    # 025-G: sized for the whole country in one minimised delivery (measured, see the runbook).
    max_bytes=256 * 1024 * 1024,
    max_rows=3_000_000,
    minimized=True,
)
# Same meaning under a synthetic code, so that the ordinary checks accept it in the tests.
SYN_DELIVERY_CONTRACT = Contract(
    source_code="SYN-SRIRUC",
    version="SYN-SRIRUC-CONTRACT-2",
    admitted=DELIVERY_CONTRACT.admitted,
    required=DELIVERY_CONTRACT.required,
    discarded=(),
    minimized=True,
)

# CIIU code as the canonical model accepts it; any other form leaves V20 underived.
_CIIU = re.compile(r"[A-U][0-9]{4}(?:\.[0-9]{2})?")
# 025-H: the file published on 2026-08-07 writes the code without the dot (mask A999999).
_CIIU_COMPACT = re.compile(r"([A-U][0-9]{4})([0-9]{2})")


@dataclass(frozen=True)
class Vocabulary:
    """Values of the type and status columns, each tied to its documentary reference."""

    organization: Mapping[str, OrganizationClass]
    natural_person: frozenset[str]
    status: Mapping[str, RegistryStatus]
    reference: str

    def __post_init__(self) -> None:
        if (
            not self.organization
            or not self.natural_person
            or not self.status
            or set(self.organization) & self.natural_person
            or not self.reference.strip()
        ):
            raise ValueError("incomplete vocabulary")


# Pending documentary verification (acta H11-0, C-02): never filled in by inference.
OFFICIAL_VOCABULARY: Vocabulary | None = None

SYN_VOCABULARY = Vocabulary(
    organization={"SOCIEDAD SINTETICA": OrganizationClass.OTHER_NON_NATURAL},
    natural_person=frozenset({"PERSONA NATURAL SINTETICA"}),
    status={
        "ACTIVO SINTETICO": RegistryStatus.ACTIVE,
        "SUSPENDIDO SINTETICO": RegistryStatus.SUSPENDED,
        "CERRADO SINTETICO": RegistryStatus.CLOSED,
    },
    reference="ADR-0010: vocabulario sintético, sin fuente real",
)


def _code(row: Row, column: str) -> str:
    return clean(row.get(column, "")).upper()


def _synthetic_id(raw: str) -> str | None:
    """``SYN`` + 10 digits + the 3 final digits the dictionary requires (13 in all)."""
    parsed = canonical_identifier(raw)
    return parsed[0] if parsed is not None and parsed[1] is not None else None


def _h11_id(raw: str) -> str | None:
    """H11 mode (ADR-0029 D29-07): the whole value, opaque, digits never interpreted."""
    value = raw.strip()
    return value if H11_ID.fullmatch(value) else None


IDENTIFIERS = {"synthetic": _synthetic_id, "h11_ruc": _h11_id}


def mapper(vocabulary: Vocabulary | None, id_kind: str = "synthetic") -> Mapper:
    """Row mapper for one verified vocabulary; refuses an unverified one (fail closed)."""
    if vocabulary is None:
        raise ValueError("unverified vocabulary")
    identify = IDENTIFIERS[id_kind]

    def _excluded(row: Row) -> str | None:
        return identify(row.get("NUMERO_RUC", ""))

    def map_row(row: Row) -> CanonicalRecord | Rejection:
        # The type is decided first; a natural person or an unknown type is rejected before any
        # other column is read, except its identifier (O-3). In a minimised delivery either one
        # rejects the whole delivery.
        kind = _code(row, "TIPO_CONTRIBUYENTE")
        if kind in vocabulary.natural_person:
            return Rejection(Reason.NATURAL_PERSON, excluded_id=_excluded(row))
        organization_class = vocabulary.organization.get(kind)
        if organization_class is None:
            return Rejection(Reason.UNKNOWN_CLASS, excluded_id=_excluded(row))
        raw_id = row["NUMERO_RUC"]
        if not raw_id.strip():
            return Rejection(Reason.MISSING_IDENTIFIER)
        identifier = identify(raw_id)
        # The dictionary fixes 13 characters: the short form is not accepted.
        if identifier is None:
            return Rejection(Reason.INVALID_IDENTIFIER)
        status = vocabulary.status.get(_code(row, "ESTADO_CONTRIBUYENTE"))
        if status is None:
            return Rejection(Reason.INVALID_VALUE)
        activity = _code(row, "CODIGO_CIIU")
        compact = _CIIU_COMPACT.fullmatch(activity)
        if compact:
            activity = f"{compact[1]}.{compact[2]}"
        known = bool(_CIIU.fullmatch(activity))
        return CanonicalRecord(
            id=identifier,
            id_kind=id_kind,
            organization_class=organization_class,
            legal_name=clean(row["RAZON_SOCIAL"]),
            trade_name=clean(row.get("NOMBRE_FANTASIA_COMERCIAL", "")) or None,
            registry_status=status,
            activity_code=activity if known else None,
            activity_scheme=ACTIVITY_SCHEME if known else None,
        )

    return map_row


def synthetic_provider() -> FileProvider:
    """P1 provider of the synthetic form of the contract, for the tests only."""
    descriptor = Descriptor(
        source_code=SYN_DELIVERY_CONTRACT.source_code,
        institution="INSTITUCIÓN TRIBUTARIA SINTÉTICA",
        dataset="Catastro RUC SINTÉTICO (forma del DD-08-2022-V01)",
        mode=Mode.FILE,
        license_status=LicenseStatus.SYNTHETIC,
        terms_reference="ADR-0010: catálogo sintético controlado, sin fuente real",
        contract=SYN_DELIVERY_CONTRACT,
    )
    return FileProvider(descriptor, mapper(SYN_VOCABULARY))
